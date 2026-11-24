// Package final integrates the complete OrderStream event-driven architecture:
// Hexagonal Order domain + Idempotent REST API + RFC 9457 Problem Details +
// Transactional Outbox -> Partitioned Commit Log -> Inbox Consumer -> CQRS Read Model +
// Server-Sent Events (SSE) + Durable Saga Orchestrator.
package final

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log/slog"
	"net/http"
	"slices"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"github.com/UnrealTemplier/go-textbook-v2-vol3/project/step01"
	"github.com/UnrealTemplier/go-textbook-v2-vol3/project/step02"
	"github.com/UnrealTemplier/go-textbook-v2-vol3/project/step03"
	"github.com/UnrealTemplier/go-textbook-v2-vol3/project/step05"
	"github.com/UnrealTemplier/go-textbook-v2-vol3/project/step07"
	"github.com/UnrealTemplier/go-textbook-v2-vol3/project/step08"
)

// OrderReadView is the CQRS read-model entry queried by GET /orders/{id}.
type OrderReadView struct {
	ID         string `json:"id"`
	CustomerID string `json:"customer_id"`
	Currency   string `json:"currency"`
	TotalMinor int64  `json:"total_minor"`
	Status     string `json:"status"`
	Version    int    `json:"version"`
}

// CreateOrderPayload defines the JSON contract for POST /v1/orders.
type CreateOrderPayload struct {
	CustomerID string             `json:"customer_id"`
	Currency   string             `json:"currency"`
	Items      []step01.OrderItem `json:"items"`
}

// OrderStreamApp wires all architectural layers cleanly without global state.
type OrderStreamApp struct {
	logger   *slog.Logger
	idem     *step02.IdempotencyStore
	limiter  *step02.TokenBucketLimiter
	log      *step07.PartitionedLog
	rpc      *step03.RPCEngine
	workflow *step08.WorkflowEngine

	mu        sync.RWMutex
	writeAggs map[string]*step05.OrderAggregate
	outbox    []step08.OutboxRecord
	inboxSeen map[string]bool
	readView  map[string]OrderReadView

	seq      atomic.Uint64
	eventSeq atomic.Uint64
	ready    atomic.Bool
}

// NewOrderStreamApp constructs a ready-to-serve OrderStream application.
func NewOrderStreamApp(logger *slog.Logger) *OrderStreamApp {
	if logger == nil {
		logger = slog.New(slog.NewJSONHandler(io.Discard, nil))
	}
	app := &OrderStreamApp{
		logger:    logger,
		idem:      step02.NewIdempotencyStore(10*time.Minute, time.Now),
		limiter:   step02.NewTokenBucketLimiter(100, 200, time.Now),
		log:       step07.NewPartitionedLog(4),
		rpc:       step03.NewRPCEngine(),
		workflow:  step08.NewWorkflowEngine(),
		writeAggs: make(map[string]*step05.OrderAggregate),
		inboxSeen: make(map[string]bool),
		readView:  make(map[string]OrderReadView),
	}
	app.ready.Store(true)
	return app
}

// SetReady switches readiness probe state during shutdown drain.
func (a *OrderStreamApp) SetReady(ready bool) {
	a.ready.Store(ready)
}

// Handler returns the complete HTTP router for REST, SSE, and probes.
func (a *OrderStreamApp) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"status":"alive"}`))
	})
	mux.HandleFunc("GET /readyz", func(w http.ResponseWriter, r *http.Request) {
		if !a.ready.Load() {
			step01.WriteProblem(w, r, http.StatusServiceUnavailable, "Service Unavailable", "draining")
			return
		}
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"status":"ready"}`))
	})
	mux.HandleFunc("POST /v1/orders", a.handleCreateOrder)
	mux.HandleFunc("GET /v1/orders/{id}", a.handleGetOrder)
	mux.HandleFunc("GET /v1/orders/{id}/events", step03.SSEHandler(a.rpc))
	return mux
}

func (a *OrderStreamApp) handleCreateOrder(w http.ResponseWriter, r *http.Request) {
	key := strings.TrimSpace(r.Header.Get("Idempotency-Key"))
	if len(key) < 8 {
		step01.WriteProblem(w, r, http.StatusBadRequest, "Missing Idempotency-Key", "Idempotency-Key header (min 8 chars) is required")
		return
	}
	raw, err := io.ReadAll(io.LimitReader(r.Body, 1<<20))
	if err != nil {
		step01.WriteProblem(w, r, http.StatusBadRequest, "Read Error", err.Error())
		return
	}

	var req CreateOrderPayload
	if err := json.Unmarshal(raw, &req); err != nil {
		step01.WriteProblem(w, r, http.StatusBadRequest, "Invalid JSON", err.Error())
		return
	}
	lines := make([]step05.OrderLine, 0, len(req.Items))
	for _, it := range req.Items {
		lines = append(lines, step05.OrderLine{
			SKU:      it.SKU,
			Quantity: it.Quantity,
			Unit:     step05.Money{Minor: it.PriceMinor, Currency: req.Currency},
		})
	}
	if _, err := step05.NewOrderAggregate("probe", req.CustomerID, lines, time.Now()); err != nil {
		step01.WriteProblem(w, r, http.StatusUnprocessableEntity, "Validation Error", err.Error())
		return
	}

	status, body, replayed, err := a.idem.CheckOrStore(key, raw, func() (int, []byte) {
		id := fmt.Sprintf("ord-%06d", a.seq.Add(1))
		agg, _ := step05.NewOrderAggregate(id, req.CustomerID, lines, time.Now().UTC())

		// Run Durable Saga synchronously for demo completeness; any step failure compensates cleanly.
		sagaErr := a.workflow.RunOrderSaga(r.Context(), "wf-"+id, id, step08.SagaActivities{
			ReserveInventory: func(context.Context, string) (string, error) {
				return "reserved", agg.MarkReserved(time.Now().UTC())
			},
			ReleaseInventory: func(context.Context, string) error {
				return agg.Cancel(time.Now().UTC())
			},
			ChargePayment: func(context.Context, string) (string, error) {
				return "paid", agg.MarkPaid(time.Now().UTC())
			},
			RefundPayment: func(context.Context, string) error { return nil },
			DispatchShipment: func(context.Context, string) (string, error) {
				return "dispatched", nil
			},
		})
		if sagaErr != nil {
			b, _ := json.Marshal(map[string]string{"error": sagaErr.Error()})
			return http.StatusInternalServerError, b
		}

		view := OrderReadView{
			ID:         agg.ID(),
			CustomerID: req.CustomerID,
			Currency:   agg.Total().Currency,
			TotalMinor: agg.Total().Minor,
			Status:     string(agg.Status()),
			Version:    agg.Version(),
		}
		payloadBytes, _ := json.Marshal(view)
		evID := fmt.Sprintf("ev-%06d", a.eventSeq.Add(1))

		a.mu.Lock()
		a.writeAggs[id] = agg
		a.outbox = append(a.outbox, step08.OutboxRecord{
			EventID:   evID,
			Topic:     "orders.lifecycle",
			Key:       id,
			Payload:   string(payloadBytes),
			CreatedAt: time.Now().UTC(),
		})
		a.mu.Unlock()

		// Relay outbox -> Commit Log -> Inbox -> CQRS Read Model + SSE stream.
		a.RelayAndProject(r.Context())

		return http.StatusCreated, payloadBytes
	})
	if errors.Is(err, step02.ErrIdempotencyConflict) {
		step01.WriteProblem(w, r, http.StatusConflict, "Idempotency Conflict", err.Error())
		return
	}
	if replayed && status == http.StatusCreated {
		status = http.StatusOK
		w.Header().Set("Idempotency-Replayed", "true")
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_, _ = w.Write(body)
}

// RelayAndProject drains pending outbox entries into the partitioned log and projects them via Inbox.
func (a *OrderStreamApp) RelayAndProject(_ context.Context) {
	a.mu.Lock()
	pending := make([]int, 0)
	for i, rec := range a.outbox {
		if !rec.Published {
			pending = append(pending, i)
		}
	}
	a.mu.Unlock()

	for _, idx := range pending {
		a.mu.Lock()
		rec := a.outbox[idx]
		if rec.Published {
			a.mu.Unlock()
			continue
		}
		seq := int64(idx + 1)
		a.outbox[idx].Published = true
		a.mu.Unlock()

		part, off, _, err := a.log.AppendIdempotent("outbox-relay", seq, rec.Key, []byte(rec.Payload))
		if err != nil {
			continue
		}
		recs := a.log.ReadFrom(part, off, 1)
		if len(recs) == 0 {
			continue
		}
		var view OrderReadView
		if err := json.Unmarshal(recs[0].Value, &view); err != nil {
			continue
		}

		a.mu.Lock()
		if !a.inboxSeen[rec.EventID] {
			a.inboxSeen[rec.EventID] = true
			a.readView[view.ID] = view
		}
		a.mu.Unlock()

		a.log.CommitOffset("cqrs-projector", part, off+1)
		a.rpc.PublishEvent(step03.OrderEvent{
			EventID: rec.EventID,
			OrderID: view.ID,
			Status:  view.Status,
		})
	}
}

func (a *OrderStreamApp) handleGetOrder(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	a.mu.RLock()
	view, ok := a.readView[id]
	a.mu.RUnlock()
	if !ok {
		step01.WriteProblem(w, r, http.StatusNotFound, "Order Not Found", fmt.Sprintf("order %q not found", id))
		return
	}
	sum := sha256.Sum256([]byte(fmt.Sprintf("%s:v%d:%s", view.ID, view.Version, view.Status)))
	etag := `"` + hex.EncodeToString(sum[:8]) + `"`
	w.Header().Set("ETag", etag)
	if r.Header.Get("If-None-Match") == etag {
		w.WriteHeader(http.StatusNotModified)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(view)
}

// SnapshotOrders returns sorted read-model views for diagnostics and tests.
func (a *OrderStreamApp) SnapshotOrders() []OrderReadView {
	a.mu.RLock()
	defer a.mu.RUnlock()
	out := make([]OrderReadView, 0, len(a.readView))
	for _, v := range a.readView {
		out = append(out, v)
	}
	slices.SortFunc(out, func(x, y OrderReadView) int {
		return strings.Compare(x.ID, y.ID)
	})
	return out
}
