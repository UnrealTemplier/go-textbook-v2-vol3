// Package step08 implements event-driven reliability patterns for OrderStream:
// Transactional Outbox + Relay (eliminating dual-write), Inbox idempotent deduplication,
// Event Sourcing + CQRS Read Model projection, and a deterministic replayable Saga orchestrator
// inspired by Temporal (ReserveInventory -> ChargePayment -> DispatchShipment with compensations).
package step08

import (
	"context"
	"errors"
	"fmt"
	"slices"
	"sync"
	"time"
)

// OutboxRecord represents an event stored atomically with domain state.
type OutboxRecord struct {
	EventID   string
	Topic     string
	Key       string
	Payload   string
	Published bool
	CreatedAt time.Time
}

// OrderWriteModel stores both the current state and uncommitted outbox rows in one atomic lock/tx.
type OrderWriteModel struct {
	mu     sync.Mutex
	orders map[string]string
	outbox []OutboxRecord
	events []string // Event Sourcing log
}

func NewOrderWriteModel() *OrderWriteModel {
	return &OrderWriteModel{orders: make(map[string]string)}
}

// SaveOrderWithOutbox writes order status, event-sourcing entry, and outbox row atomically.
func (m *OrderWriteModel) SaveOrderWithOutbox(orderID, status, eventID, payload string, now time.Time) {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.orders[orderID] = status
	m.events = append(m.events, fmt.Sprintf("%s:%s", orderID, status))
	m.outbox = append(m.outbox, OutboxRecord{
		EventID:   eventID,
		Topic:     "orders.lifecycle",
		Key:       orderID,
		Payload:   payload,
		CreatedAt: now,
	})
}

// RelayPending publishes unpublished outbox rows and marks them published.
func (m *OrderWriteModel) RelayPending(publish func(OutboxRecord) error) (int, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	sent := 0
	for i := range m.outbox {
		if m.outbox[i].Published {
			continue
		}
		if err := publish(m.outbox[i]); err != nil {
			return sent, err
		}
		m.outbox[i].Published = true
		sent++
	}
	return sent, nil
}

// InboxConsumer guarantees at-most-once side effect on top of at-least-once delivery.
type InboxConsumer struct {
	mu        sync.Mutex
	processed map[string]bool
	readModel map[string]string
}

func NewInboxConsumer() *InboxConsumer {
	return &InboxConsumer{
		processed: make(map[string]bool),
		readModel: make(map[string]string),
	}
}

// Handle deduplicates by eventID and updates the CQRS read projection.
func (c *InboxConsumer) Handle(rec OutboxRecord) (duplicate bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.processed[rec.EventID] {
		return true
	}
	c.processed[rec.EventID] = true
	c.readModel[rec.Key] = rec.Payload
	return false
}

// ReadProjection returns the CQRS view for orderID.
func (c *InboxConsumer) ReadProjection(orderID string) (string, bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	v, ok := c.readModel[orderID]
	return v, ok
}

// HistoryEvent models Temporal-style deterministic workflow history entries for replay.
type HistoryEvent struct {
	Step   string
	Result string
}

// SagaActivities defines side-effecting steps and compensations for an order workflow.
type SagaActivities struct {
	ReserveInventory func(ctx context.Context, orderID string) (string, error)
	ReleaseInventory func(ctx context.Context, orderID string) error
	ChargePayment    func(ctx context.Context, orderID string) (string, error)
	RefundPayment    func(ctx context.Context, orderID string) error
	DispatchShipment func(ctx context.Context, orderID string) (string, error)
}

// WorkflowEngine executes a Saga with durable history replay (Temporal model).
type WorkflowEngine struct {
	mu      sync.Mutex
	history map[string][]HistoryEvent
}

func NewWorkflowEngine() *WorkflowEngine {
	return &WorkflowEngine{history: make(map[string][]HistoryEvent)}
}

func (w *WorkflowEngine) runStep(ctx context.Context, wfID, step string, fn func(context.Context) (string, error)) (string, error) {
	w.mu.Lock()
	hist := w.history[wfID]
	for _, ev := range hist {
		if ev.Step == step {
			w.mu.Unlock()
			return ev.Result, nil // Deterministic replay from durable history!
		}
	}
	w.mu.Unlock()

	res, err := fn(ctx)
	if err != nil {
		return "", err
	}
	w.mu.Lock()
	w.history[wfID] = append(w.history[wfID], HistoryEvent{Step: step, Result: res})
	w.mu.Unlock()
	return res, nil
}

// RunOrderSaga executes Reserve -> Charge -> Dispatch, running compensations in reverse order on failure.
func (w *WorkflowEngine) RunOrderSaga(ctx context.Context, wfID, orderID string, act SagaActivities) error {
	var compensations []func(context.Context) error

	if _, err := w.runStep(ctx, wfID, "ReserveInventory", func(c context.Context) (string, error) {
		return act.ReserveInventory(c, orderID)
	}); err != nil {
		return err
	}
	if act.ReleaseInventory != nil {
		compensations = append(compensations, func(c context.Context) error {
			return act.ReleaseInventory(c, orderID)
		})
	}

	if _, err := w.runStep(ctx, wfID, "ChargePayment", func(c context.Context) (string, error) {
		return act.ChargePayment(c, orderID)
	}); err != nil {
		return runCompensations(ctx, compensations, err)
	}
	if act.RefundPayment != nil {
		compensations = append(compensations, func(c context.Context) error {
			return act.RefundPayment(c, orderID)
		})
	}

	if _, err := w.runStep(ctx, wfID, "DispatchShipment", func(c context.Context) (string, error) {
		return act.DispatchShipment(c, orderID)
	}); err != nil {
		return runCompensations(ctx, compensations, err)
	}
	return nil
}

func runCompensations(ctx context.Context, comps []func(context.Context) error, cause error) error {
	var errs []error
	errs = append(errs, cause)
	for i := len(comps) - 1; i >= 0; i-- {
		if compErr := comps[i](ctx); compErr != nil {
			errs = append(errs, compErr)
		}
	}
	return errors.Join(errs...)
}

func (w *WorkflowEngine) History(wfID string) []HistoryEvent {
	w.mu.Lock()
	defer w.mu.Unlock()
	return slices.Clone(w.history[wfID])
}
