package step01

import (
	"bytes"
	"context"
	"encoding/json"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestLoadConfigFromEnvValidation(t *testing.T) {
	env := map[string]string{
		"ORDERSTREAM_ADDR":    ":9090",
		"ORDERSTREAM_TIMEOUT": "500ms",
		"ORDERSTREAM_WORKERS": "8",
	}
	cfg, err := LoadConfigFromEnv(func(k string) string { return env[k] })
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if cfg.Addr != ":9090" || cfg.RequestTimeout != 500*time.Millisecond || cfg.WorkerCount != 8 {
		t.Fatalf("unexpected config: %+v", cfg)
	}

	env["ORDERSTREAM_WORKERS"] = "0"
	if _, err := LoadConfigFromEnv(func(k string) string { return env[k] }); err == nil {
		t.Fatal("expected validation error for workers=0")
	}
}

func TestServiceCreateGetAndProblemDetails(t *testing.T) {
	cfg := DefaultConfig()
	cfg.MaxBodyBytes = 512
	pool := NewWorkerPool(2, 16)
	defer pool.Close()

	var logBuf bytes.Buffer
	logger := slog.New(slog.NewJSONHandler(&logBuf, nil))
	svc, err := NewService(cfg, NewMemoryStore(), pool, logger)
	if err != nil {
		t.Fatalf("NewService: %v", err)
	}
	h := svc.Handler()

	// 1. Unknown JSON field -> 400 RFC 9457 Problem Details
	req := httptest.NewRequest(http.MethodPost, "/orders", strings.NewReader(`{"customer_id":"c1","currency":"RUB","items":[{"sku":"book-go","quantity":1,"price_minor":1000}],"extra":1}`))
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	if rec.Code != http.StatusBadRequest {
		t.Fatalf("expected 400, got %d (%s)", rec.Code, rec.Body.String())
	}
	if ct := rec.Header().Get("Content-Type"); !strings.Contains(ct, "application/problem+json") {
		t.Fatalf("expected problem+json, got %q", ct)
	}

	// 2. Valid create -> 201
	body := `{"customer_id":"cust-42","currency":"RUB","items":[{"sku":"sku-1","quantity":2,"price_minor":1500}]}`
	req = httptest.NewRequest(http.MethodPost, "/orders", strings.NewReader(body))
	req.Header.Set("X-Request-Id", "req-test-1")
	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	if rec.Code != http.StatusCreated {
		t.Fatalf("expected 201, got %d (%s)", rec.Code, rec.Body.String())
	}
	if got := rec.Header().Get("X-Request-Id"); got != "req-test-1" {
		t.Fatalf("expected X-Request-Id req-test-1, got %q", got)
	}

	var created Order
	if err := json.Unmarshal(rec.Body.Bytes(), &created); err != nil {
		t.Fatalf("unmarshal order: %v", err)
	}
	if created.TotalMinor != 3000 {
		t.Fatalf("expected total 3000, got %d", created.TotalMinor)
	}

	// 3. GET /orders/{id} -> 200
	getReq := httptest.NewRequest(http.MethodGet, "/orders/"+created.ID, nil)
	getRec := httptest.NewRecorder()
	h.ServeHTTP(getRec, getReq)
	if getRec.Code != http.StatusOK {
		t.Fatalf("expected 200, got %d", getRec.Code)
	}

	// 4. Panic recovery -> 500 Problem Details
	panicReq := httptest.NewRequest(http.MethodGet, "/panic", nil)
	panicRec := httptest.NewRecorder()
	h.ServeHTTP(panicRec, panicReq)
	if panicRec.Code != http.StatusInternalServerError {
		t.Fatalf("expected 500 on panic, got %d", panicRec.Code)
	}

	// 5. Readiness toggle
	svc.SetReady(false)
	readyReq := httptest.NewRequest(http.MethodGet, "/readyz", nil)
	readyRec := httptest.NewRecorder()
	h.ServeHTTP(readyRec, readyReq)
	if readyRec.Code != http.StatusServiceUnavailable {
		t.Fatalf("expected 503 when unready, got %d", readyRec.Code)
	}

	// 6. Body limit enforcement
	oversize := `{"customer_id":"` + strings.Repeat("a", 600) + `"}`
	bigReq := httptest.NewRequest(http.MethodPost, "/orders", strings.NewReader(oversize))
	bigRec := httptest.NewRecorder()
	h.ServeHTTP(bigRec, bigReq)
	if bigRec.Code != http.StatusBadRequest {
		t.Fatalf("expected 400 on oversize body, got %d", bigRec.Code)
	}

	// Ensure logs captured structured JSON
	if !strings.Contains(logBuf.String(), `"request_id":"req-test-1"`) {
		t.Fatalf("expected request_id in logs, got %s", logBuf.String())
	}
}

func TestGracefulShutdownDrainsWorkerPool(t *testing.T) {
	cfg := DefaultConfig()
	pool := NewWorkerPool(2, 8)
	svc, err := NewService(cfg, NewMemoryStore(), pool, slog.New(slog.NewJSONHandler(io.Discard, nil)))
	if err != nil {
		t.Fatalf("NewService: %v", err)
	}
	srv := &http.Server{Handler: svc.Handler()}

	done := make(chan struct{})
	pool.Submit(func(context.Context) {
		time.Sleep(20 * time.Millisecond)
		close(done)
	})

	ctx, cancel := context.WithTimeout(context.Background(), time.Second)
	defer cancel()
	if err := GracefulShutdown(ctx, srv, svc); err != nil {
		t.Fatalf("GracefulShutdown: %v", err)
	}
	select {
	case <-done:
	default:
		t.Fatal("expected worker pool task to finish before GracefulShutdown returned")
	}
}
