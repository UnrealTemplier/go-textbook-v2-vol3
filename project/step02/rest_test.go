package step02

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestIdempotencyCursorETagAndRateLimit(t *testing.T) {
	now := time.Date(2026, 11, 24, 12, 0, 0, 0, time.UTC)
	clock := func() time.Time { return now }

	idem := NewIdempotencyStore(time.Minute, clock)
	limiter := NewTokenBucketLimiter(2, 10, clock)
	api := NewAPI(idem, limiter, clock)
	h := api.Handler()

	// 1. Create order with Idempotency-Key
	payload := `{"customer_id":"c-1","currency":"RUB","total_minor":5000}`
	req1 := httptest.NewRequest(http.MethodPost, "/v1/orders", strings.NewReader(payload))
	req1.Header.Set("Idempotency-Key", "idem-key-0001")
	req1.Header.Set("X-Client-Id", "client-a")
	rec1 := httptest.NewRecorder()
	h.ServeHTTP(rec1, req1)
	if rec1.Code != http.StatusCreated {
		t.Fatalf("expected 201, got %d (%s)", rec1.Code, rec1.Body.String())
	}

	var first OrderResource
	if err := json.Unmarshal(rec1.Body.Bytes(), &first); err != nil {
		t.Fatalf("unmarshal: %v", err)
	}

	// 2. Replay same key + same payload -> 200 with same ID
	req2 := httptest.NewRequest(http.MethodPost, "/v1/orders", strings.NewReader(payload))
	req2.Header.Set("Idempotency-Key", "idem-key-0001")
	req2.Header.Set("X-Client-Id", "client-a")
	rec2 := httptest.NewRecorder()
	h.ServeHTTP(rec2, req2)
	if rec2.Code != http.StatusOK || rec2.Header().Get("Idempotency-Replayed") != "true" {
		t.Fatalf("expected 200 replayed, got %d", rec2.Code)
	}
	var replayed OrderResource
	_ = json.Unmarshal(rec2.Body.Bytes(), &replayed)
	if replayed.ID != first.ID {
		t.Fatalf("expected same order ID %q, got %q", first.ID, replayed.ID)
	}

	// 3. Same key + different payload -> 409 Conflict
	req3 := httptest.NewRequest(http.MethodPost, "/v1/orders", strings.NewReader(`{"customer_id":"c-1","currency":"RUB","total_minor":9999}`))
	req3.Header.Set("Idempotency-Key", "idem-key-0001")
	req3.Header.Set("X-Client-Id", "client-a")
	rec3 := httptest.NewRecorder()
	h.ServeHTTP(rec3, req3)
	if rec3.Code != http.StatusConflict {
		t.Fatalf("expected 409 conflict, got %d", rec3.Code)
	}

	// 4. Conditional GET with ETag -> 304 Not Modified
	get1 := httptest.NewRequest(http.MethodGet, "/v1/orders/"+first.ID, nil)
	get1.Header.Set("X-Client-Id", "client-a")
	gRec1 := httptest.NewRecorder()
	h.ServeHTTP(gRec1, get1)
	etag := gRec1.Header().Get("ETag")
	if gRec1.Code != http.StatusOK || etag == "" {
		t.Fatalf("expected 200 with ETag, got %d %q", gRec1.Code, etag)
	}

	get2 := httptest.NewRequest(http.MethodGet, "/v1/orders/"+first.ID, nil)
	get2.Header.Set("If-None-Match", etag)
	get2.Header.Set("X-Client-Id", "client-a")
	gRec2 := httptest.NewRecorder()
	h.ServeHTTP(gRec2, get2)
	if gRec2.Code != http.StatusNotModified {
		t.Fatalf("expected 304, got %d", gRec2.Code)
	}

	// 5. Optimistic concurrency check on cancel with stale ETag -> 412
	badPatch := httptest.NewRequest(http.MethodPatch, "/v1/orders/"+first.ID+"/cancel", nil)
	badPatch.Header.Set("If-Match", `"stale-etag"`)
	badPatch.Header.Set("X-Client-Id", "client-a")
	pRec := httptest.NewRecorder()
	h.ServeHTTP(pRec, badPatch)
	if pRec.Code != http.StatusPreconditionFailed {
		t.Fatalf("expected 412, got %d", pRec.Code)
	}
}

func TestCursorPaginationAndRateLimiter(t *testing.T) {
	orders := []OrderResource{
		{ID: "ord-000001"},
		{ID: "ord-000002"},
		{ID: "ord-000003"},
		{ID: "ord-000004"},
		{ID: "ord-000005"},
	}
	p1, err := PaginateOrders(orders, "", 2)
	if err != nil || len(p1.Items) != 2 || p1.NextCursor == "" {
		t.Fatalf("unexpected page 1: %+v err=%v", p1, err)
	}
	p2, err := PaginateOrders(orders, p1.NextCursor, 2)
	if err != nil || len(p2.Items) != 2 || p2.Items[0].ID != "ord-000003" {
		t.Fatalf("unexpected page 2: %+v err=%v", p2, err)
	}
	p3, err := PaginateOrders(orders, p2.NextCursor, 2)
	if err != nil || len(p3.Items) != 1 || p3.NextCursor != "" {
		t.Fatalf("unexpected page 3: %+v err=%v", p3, err)
	}

	now := time.Unix(1000, 0)
	lim := NewTokenBucketLimiter(1, 2, func() time.Time { return now })
	if ok, _, _ := lim.Allow("k"); !ok {
		t.Fatal("1st token must succeed")
	}
	if ok, _, _ := lim.Allow("k"); !ok {
		t.Fatal("2nd token must succeed")
	}
	if ok, _, wait := lim.Allow("k"); ok || wait < time.Second {
		t.Fatalf("3rd token must fail with retry-after, got ok=%v wait=%v", ok, wait)
	}
	now = now.Add(time.Second)
	if ok, _, _ := lim.Allow("k"); !ok {
		t.Fatal("refilled token must succeed")
	}
}
