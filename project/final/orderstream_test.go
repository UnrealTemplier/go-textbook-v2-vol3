package final

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
)

func TestOrderStreamEndToEndFlowAndConcurrency(t *testing.T) {
	app := NewOrderStreamApp(nil)
	h := app.Handler()

	// 1. Create order idempotently -> Outbox -> Commit Log -> Inbox -> CQRS Read View + SSE
	payload := `{"customer_id":"cust-e2e","currency":"RUB","items":[{"sku":"book-vol3","quantity":2,"price_minor":2400}]}`
	req := httptest.NewRequest(http.MethodPost, "/v1/orders", strings.NewReader(payload))
	req.Header.Set("Idempotency-Key", "e2e-order-0001")
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	if rec.Code != http.StatusCreated {
		t.Fatalf("expected 201, got %d (%s)", rec.Code, rec.Body.String())
	}

	var created OrderReadView
	if err := json.Unmarshal(rec.Body.Bytes(), &created); err != nil {
		t.Fatalf("unmarshal: %v", err)
	}
	if created.TotalMinor != 4800 || created.Status != "PAID" || created.Version != 3 {
		t.Fatalf("unexpected order view: %+v", created)
	}

	// 2. Idempotent retry -> 200 OK
	reqDup := httptest.NewRequest(http.MethodPost, "/v1/orders", strings.NewReader(payload))
	reqDup.Header.Set("Idempotency-Key", "e2e-order-0001")
	recDup := httptest.NewRecorder()
	h.ServeHTTP(recDup, reqDup)
	if recDup.Code != http.StatusOK || recDup.Header().Get("Idempotency-Replayed") != "true" {
		t.Fatalf("expected 200 idempotent replay, got %d", recDup.Code)
	}

	// 3. Read CQRS projection + ETag 304
	getReq := httptest.NewRequest(http.MethodGet, "/v1/orders/"+created.ID, nil)
	getRec := httptest.NewRecorder()
	h.ServeHTTP(getRec, getReq)
	if getRec.Code != http.StatusOK {
		t.Fatalf("expected 200 on read model, got %d", getRec.Code)
	}
	etag := getRec.Header().Get("ETag")
	get304 := httptest.NewRequest(http.MethodGet, "/v1/orders/"+created.ID, nil)
	get304.Header.Set("If-None-Match", etag)
	rec304 := httptest.NewRecorder()
	h.ServeHTTP(rec304, get304)
	if rec304.Code != http.StatusNotModified {
		t.Fatalf("expected 304 Not Modified, got %d", rec304.Code)
	}

	// 4. SSE event stream contains PAID status
	sseReq := httptest.NewRequest(http.MethodGet, "/v1/orders/"+created.ID+"/events", nil)
	sseRec := httptest.NewRecorder()
	h.ServeHTTP(sseRec, sseReq)
	if !strings.Contains(sseRec.Body.String(), `"status":"PAID"`) {
		t.Fatalf("expected PAID event in SSE stream, got %s", sseRec.Body.String())
	}

	// 5. Concurrent order creation under -race
	var wg sync.WaitGroup
	for i := range 12 {
		wg.Add(1)
		go func(idx int) {
			defer wg.Done()
			r := httptest.NewRequest(http.MethodPost, "/v1/orders", strings.NewReader(payload))
			r.Header.Set("Idempotency-Key", fmt.Sprintf("concurrent-key-%04d", idx))
			w := httptest.NewRecorder()
			h.ServeHTTP(w, r)
			if w.Code != http.StatusCreated {
				t.Errorf("concurrent create %d failed with %d", idx, w.Code)
			}
		}(i)
	}
	wg.Wait()

	if got := len(app.SnapshotOrders()); got != 13 {
		t.Fatalf("expected 13 total orders in read model, got %d", got)
	}
}
