// Package step01 implements a production-grade HTTP service core for OrderStream:
// configuration validation, explicit dependency injection, RFC 9457 Problem Details,
// middleware chain (RequestID, Recovery, BodyLimit, Timeout, slog logging),
// health/readiness probes, and bounded worker pool.
package step01

import (
	"bytes"
	"context"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log/slog"
	"net/http"
	"os"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

// Config holds 12-Factor runtime configuration for the HTTP service.
type Config struct {
	Addr           string
	RequestTimeout time.Duration
	MaxBodyBytes   int64
	WorkerCount    int
	QueueSize      int
}

// DefaultConfig returns safe production defaults.
func DefaultConfig() Config {
	return Config{
		Addr:           ":8080",
		RequestTimeout: 2 * time.Second,
		MaxBodyBytes:   1 << 20, // 1 MiB
		WorkerCount:    4,
		QueueSize:      64,
	}
}

// LoadConfigFromEnv loads and validates service configuration from environment lookup.
func LoadConfigFromEnv(getenv func(string) string) (Config, error) {
	cfg := DefaultConfig()
	if v := strings.TrimSpace(getenv("ORDERSTREAM_ADDR")); v != "" {
		cfg.Addr = v
	}
	if v := strings.TrimSpace(getenv("ORDERSTREAM_TIMEOUT")); v != "" {
		d, err := time.ParseDuration(v)
		if err != nil {
			return Config{}, fmt.Errorf("invalid ORDERSTREAM_TIMEOUT: %w", err)
		}
		cfg.RequestTimeout = d
	}
	if v := strings.TrimSpace(getenv("ORDERSTREAM_MAX_BODY_BYTES")); v != "" {
		n, err := strconv.ParseInt(v, 10, 64)
		if err != nil {
			return Config{}, fmt.Errorf("invalid ORDERSTREAM_MAX_BODY_BYTES: %w", err)
		}
		cfg.MaxBodyBytes = n
	}
	if v := strings.TrimSpace(getenv("ORDERSTREAM_WORKERS")); v != "" {
		n, err := strconv.Atoi(v)
		if err != nil {
			return Config{}, fmt.Errorf("invalid ORDERSTREAM_WORKERS: %w", err)
		}
		cfg.WorkerCount = n
	}
	if err := cfg.Validate(); err != nil {
		return Config{}, err
	}
	return cfg, nil
}

// Validate checks invariants before starting listeners or pools.
func (c Config) Validate() error {
	if strings.TrimSpace(c.Addr) == "" {
		return errors.New("addr must not be empty")
	}
	if c.RequestTimeout <= 0 {
		return errors.New("request timeout must be positive")
	}
	if c.MaxBodyBytes <= 0 {
		return errors.New("max body bytes must be positive")
	}
	if c.WorkerCount <= 0 {
		return errors.New("worker count must be positive")
	}
	if c.QueueSize <= 0 {
		return errors.New("queue size must be positive")
	}
	return nil
}

// ProblemDetails follows RFC 9457 for machine-readable HTTP error responses.
type ProblemDetails struct {
	Type     string `json:"type"`
	Title    string `json:"title"`
	Status   int    `json:"status"`
	Detail   string `json:"detail,omitempty"`
	Instance string `json:"instance,omitempty"`
	TraceID  string `json:"trace_id,omitempty"`
}

// WriteProblem writes an RFC 9457 response with application/problem+json content type.
func WriteProblem(w http.ResponseWriter, r *http.Request, status int, title, detail string) {
	p := ProblemDetails{
		Type:     fmt.Sprintf("https://errors.orderstream.local/http/%d", status),
		Title:    title,
		Status:   status,
		Detail:   detail,
		Instance: r.URL.Path,
		TraceID:  RequestIDFromContext(r.Context()),
	}
	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(p)
}

type ctxKeyRequestID struct{}

// RequestIDFromContext extracts the request ID injected by RequestIDMiddleware.
func RequestIDFromContext(ctx context.Context) string {
	if v, ok := ctx.Value(ctxKeyRequestID{}).(string); ok {
		return v
	}
	return ""
}

func newRequestID() string {
	var b [8]byte
	if _, err := rand.Read(b[:]); err != nil {
		return strconv.FormatInt(time.Now().UnixNano(), 16)
	}
	return hex.EncodeToString(b[:])
}

// OrderItem describes one line item in a create-order request.
type OrderItem struct {
	SKU        string `json:"sku"`
	Quantity   int    `json:"quantity"`
	PriceMinor int64  `json:"price_minor"`
}

// CreateOrderInput is the validated HTTP payload.
type CreateOrderInput struct {
	CustomerID string      `json:"customer_id"`
	Currency   string      `json:"currency"`
	Items      []OrderItem `json:"items"`
}

// Validate checks domain constraints on incoming JSON payloads.
func (in CreateOrderInput) Validate() error {
	if strings.TrimSpace(in.CustomerID) == "" {
		return errors.New("customer_id is required")
	}
	switch in.Currency {
	case "RUB", "USD", "EUR":
	default:
		return fmt.Errorf("unsupported currency %q", in.Currency)
	}
	if len(in.Items) == 0 {
		return errors.New("at least one item is required")
	}
	for i, it := range in.Items {
		if strings.TrimSpace(it.SKU) == "" {
			return fmt.Errorf("items[%d].sku is required", i)
		}
		if it.Quantity <= 0 {
			return fmt.Errorf("items[%d].quantity must be positive", i)
		}
		if it.PriceMinor <= 0 {
			return fmt.Errorf("items[%d].price_minor must be positive", i)
		}
	}
	return nil
}

// Order represents a persisted order record.
type Order struct {
	ID         string      `json:"id"`
	CustomerID string      `json:"customer_id"`
	Currency   string      `json:"currency"`
	Items      []OrderItem `json:"items"`
	TotalMinor int64       `json:"total_minor"`
	Status     string      `json:"status"`
	CreatedAt  time.Time   `json:"created_at"`
}

// OrderStore abstracts storage for explicit dependency injection.
type OrderStore interface {
	Save(ctx context.Context, order Order) error
	Get(ctx context.Context, id string) (Order, bool, error)
}

// MemoryStore is a thread-safe in-memory OrderStore.
type MemoryStore struct {
	mu     sync.RWMutex
	orders map[string]Order
}

// NewMemoryStore initializes an empty MemoryStore.
func NewMemoryStore() *MemoryStore {
	return &MemoryStore{orders: make(map[string]Order)}
}

// Save stores or updates an order.
func (s *MemoryStore) Save(ctx context.Context, order Order) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	s.orders[order.ID] = order
	return nil
}

// Get retrieves an order by ID.
func (s *MemoryStore) Get(ctx context.Context, id string) (Order, bool, error) {
	if err := ctx.Err(); err != nil {
		return Order{}, false, err
	}
	s.mu.RLock()
	defer s.mu.RUnlock()
	o, ok := s.orders[id]
	return o, ok, nil
}

// WorkerPool runs bounded background tasks (e.g. async order notifications) with graceful drain.
type WorkerPool struct {
	tasks  chan func(context.Context)
	wg     sync.WaitGroup
	closed atomic.Bool
}

// NewWorkerPool spawns n worker goroutines bound to the given queue capacity.
func NewWorkerPool(n, queueSize int) *WorkerPool {
	p := &WorkerPool{
		tasks: make(chan func(context.Context), queueSize),
	}
	for range n {
		p.wg.Add(1)
		go func() {
			defer p.wg.Done()
			for fn := range p.tasks {
				fn(context.Background())
			}
		}()
	}
	return p
}

// Submit enqueues a task unless the queue is full or shutting down.
func (p *WorkerPool) Submit(fn func(context.Context)) bool {
	if p.closed.Load() {
		return false
	}
	select {
	case p.tasks <- fn:
		return true
	default:
		return false
	}
}

// Close stops accepting new tasks and waits for queued tasks to finish.
func (p *WorkerPool) Close() {
	if p.closed.CompareAndSwap(false, true) {
		close(p.tasks)
	}
	p.wg.Wait()
}

// Service bundles HTTP handlers and lifecycle state for OrderStream step01.
type Service struct {
	cfg     Config
	store   OrderStore
	pool    *WorkerPool
	logger  *slog.Logger
	ready   atomic.Bool
	seq     atomic.Uint64
	AuditMu sync.Mutex
	Audited []string
}

// NewService constructs a Service with explicit dependencies.
func NewService(cfg Config, store OrderStore, pool *WorkerPool, logger *slog.Logger) (*Service, error) {
	if err := cfg.Validate(); err != nil {
		return nil, err
	}
	if store == nil {
		return nil, errors.New("store is required")
	}
	if logger == nil {
		logger = slog.New(slog.NewJSONHandler(io.Discard, nil))
	}
	s := &Service{
		cfg:    cfg,
		store:  store,
		pool:   pool,
		logger: logger,
	}
	s.ready.Store(true)
	return s, nil
}

// SetReady toggles readiness probe status (e.g. false during graceful shutdown drain).
func (s *Service) SetReady(ready bool) {
	s.ready.Store(ready)
}

// Handler builds the Go 1.22+ ServeMux wrapped with production middleware.
func (s *Service) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", s.handleHealth)
	mux.HandleFunc("GET /readyz", s.handleReady)
	mux.HandleFunc("POST /orders", s.handleCreateOrder)
	mux.HandleFunc("GET /orders/{id}", s.handleGetOrder)
	mux.HandleFunc("GET /panic", func(http.ResponseWriter, *http.Request) {
		panic("simulated handler failure")
	})

	var h http.Handler = mux
	h = s.timeoutMiddleware(h)
	h = s.bodyLimitMiddleware(h)
	h = s.loggingMiddleware(h)
	h = s.recoveryMiddleware(h)
	h = s.requestIDMiddleware(h)
	return h
}

func (s *Service) handleHealth(w http.ResponseWriter, _ *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	_, _ = w.Write([]byte(`{"status":"alive"}`))
}

func (s *Service) handleReady(w http.ResponseWriter, r *http.Request) {
	if !s.ready.Load() {
		WriteProblem(w, r, http.StatusServiceUnavailable, "Service Unavailable", "service is draining")
		return
	}
	w.Header().Set("Content-Type", "application/json")
	_, _ = w.Write([]byte(`{"status":"ready"}`))
}

func (s *Service) handleCreateOrder(w http.ResponseWriter, r *http.Request) {
	var in CreateOrderInput
	if err := decodeStrictJSON(r.Body, &in); err != nil {
		WriteProblem(w, r, http.StatusBadRequest, "Invalid JSON", err.Error())
		return
	}
	if err := in.Validate(); err != nil {
		WriteProblem(w, r, http.StatusUnprocessableEntity, "Validation Failed", err.Error())
		return
	}

	var total int64
	for _, it := range in.Items {
		total += int64(it.Quantity) * it.PriceMinor
	}
	id := fmt.Sprintf("ord-%06d", s.seq.Add(1))
	order := Order{
		ID:         id,
		CustomerID: in.CustomerID,
		Currency:   in.Currency,
		Items:      in.Items,
		TotalMinor: total,
		Status:     "PENDING",
		CreatedAt:  time.Now().UTC(),
	}
	if err := s.store.Save(r.Context(), order); err != nil {
		WriteProblem(w, r, http.StatusInternalServerError, "Storage Error", err.Error())
		return
	}

	if s.pool != nil {
		s.pool.Submit(func(context.Context) {
			s.AuditMu.Lock()
			s.Audited = append(s.Audited, order.ID)
			s.AuditMu.Unlock()
		})
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
	_ = json.NewEncoder(w).Encode(order)
}

func (s *Service) handleGetOrder(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	order, ok, err := s.store.Get(r.Context(), id)
	if err != nil {
		WriteProblem(w, r, http.StatusInternalServerError, "Storage Error", err.Error())
		return
	}
	if !ok {
		WriteProblem(w, r, http.StatusNotFound, "Not Found", fmt.Sprintf("order %q not found", id))
		return
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(order)
}

func decodeStrictJSON(r io.Reader, dst any) error {
	raw, err := io.ReadAll(r)
	if err != nil {
		return err
	}
	dec := json.NewDecoder(bytes.NewReader(raw))
	dec.DisallowUnknownFields()
	if err := dec.Decode(dst); err != nil {
		return err
	}
	// Reject trailing garbage after the first JSON value.
	var extra any
	if err := dec.Decode(&extra); err != io.EOF {
		return errors.New("unexpected trailing JSON data")
	}
	return nil
}

func (s *Service) requestIDMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		reqID := strings.TrimSpace(r.Header.Get("X-Request-Id"))
		if reqID == "" {
			reqID = newRequestID()
		}
		w.Header().Set("X-Request-Id", reqID)
		ctx := context.WithValue(r.Context(), ctxKeyRequestID{}, reqID)
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

func (s *Service) recoveryMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if rec := recover(); rec != nil {
				s.logger.Error("http panic recovered",
					"panic", fmt.Sprint(rec),
					"request_id", RequestIDFromContext(r.Context()),
					"path", r.URL.Path,
				)
				WriteProblem(w, r, http.StatusInternalServerError, "Internal Server Error", "unexpected failure")
			}
		}()
		next.ServeHTTP(w, r)
	})
}

func (s *Service) bodyLimitMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Body != nil {
			r.Body = http.MaxBytesReader(w, r.Body, s.cfg.MaxBodyBytes)
		}
		next.ServeHTTP(w, r)
	})
}

func (s *Service) timeoutMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ctx, cancel := context.WithTimeout(r.Context(), s.cfg.RequestTimeout)
		defer cancel()
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

type statusRecorder struct {
	http.ResponseWriter
	status int
}

func (sr *statusRecorder) WriteHeader(code int) {
	sr.status = code
	sr.ResponseWriter.WriteHeader(code)
}

func (s *Service) loggingMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		rec := &statusRecorder{ResponseWriter: w, status: http.StatusOK}
		next.ServeHTTP(rec, r)
		s.logger.Info("http request",
			"method", r.Method,
			"path", r.URL.Path,
			"status", rec.status,
			"duration_ms", time.Since(start).Milliseconds(),
			"request_id", RequestIDFromContext(r.Context()),
		)
	})
}

// GracefulShutdown marks the service unready, drains in-flight HTTP requests, and closes the worker pool.
func GracefulShutdown(ctx context.Context, srv *http.Server, svc *Service) error {
	svc.SetReady(false)
	err := srv.Shutdown(ctx)
	if svc.pool != nil {
		svc.pool.Close()
	}
	return err
}

// DefaultLogger creates a structured JSON slog logger to stdout.
func DefaultLogger() *slog.Logger {
	return slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: slog.LevelInfo}))
}
