// Package step02 implements REST API contract primitives for OrderStream:
// Idempotency-Key deduplication with payload hash verification, cursor pagination,
// strong ETag conditional caching (304 Not Modified / 412 Precondition Failed),
// and Token Bucket rate limiting with RateLimit-* and Retry-After headers.
package step02

import (
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"
)

// OrderResource represents an Order exposed over REST v1.
type OrderResource struct {
	ID         string    `json:"id"`
	CustomerID string    `json:"customer_id"`
	Currency   string    `json:"currency"`
	TotalMinor int64     `json:"total_minor"`
	Status     string    `json:"status"`
	Version    int       `json:"version"`
	CreatedAt  time.Time `json:"created_at"`
}

// ETag computes a strong ETag based on order ID and optimistic version.
func (o OrderResource) ETag() string {
	sum := sha256.Sum256([]byte(fmt.Sprintf("%s:v%d:%s", o.ID, o.Version, o.Status)))
	return `"` + hex.EncodeToString(sum[:8]) + `"`
}

// PageResponse represents a cursor-paginated list of orders.
type PageResponse struct {
	Items      []OrderResource `json:"items"`
	NextCursor string          `json:"next_cursor,omitempty"`
}

// EncodeCursor encodes an opaque cursor from the last seen order ID.
func EncodeCursor(lastID string) string {
	return base64.RawURLEncoding.EncodeToString([]byte(lastID))
}

// DecodeCursor validates and decodes an opaque cursor.
func DecodeCursor(cursor string) (string, error) {
	if cursor == "" {
		return "", nil
	}
	raw, err := base64.RawURLEncoding.DecodeString(cursor)
	if err != nil {
		return "", errors.New("invalid cursor encoding")
	}
	return string(raw), nil
}

// PaginateOrders slices sorted orders using keyset cursor pagination.
func PaginateOrders(all []OrderResource, cursor string, limit int) (PageResponse, error) {
	if limit <= 0 || limit > 100 {
		return PageResponse{}, errors.New("limit must be between 1 and 100")
	}
	afterID, err := DecodeCursor(cursor)
	if err != nil {
		return PageResponse{}, err
	}

	sorted := slices.Clone(all)
	slices.SortFunc(sorted, func(a, b OrderResource) int {
		return strings.Compare(a.ID, b.ID)
	})

	start := 0
	if afterID != "" {
		for i, o := range sorted {
			if o.ID > afterID {
				start = i
				break
			}
			if i == len(sorted)-1 {
				start = len(sorted)
			}
		}
	}

	end := min(start+limit, len(sorted))
	page := PageResponse{
		Items: sorted[start:end],
	}
	if end < len(sorted) && len(page.Items) > 0 {
		page.NextCursor = EncodeCursor(page.Items[len(page.Items)-1].ID)
	}
	return page, nil
}

type idempotencyRecord struct {
	PayloadHash string
	StatusCode  int
	Body        []byte
	CreatedAt   time.Time
}

// IdempotencyStore ensures safe retries for non-idempotent POST requests.
type IdempotencyStore struct {
	mu      sync.Mutex
	records map[string]idempotencyRecord
	ttl     time.Duration
	now     func() time.Time
}

// NewIdempotencyStore creates an in-memory store with TTL.
func NewIdempotencyStore(ttl time.Duration, now func() time.Time) *IdempotencyStore {
	if now == nil {
		now = time.Now
	}
	return &IdempotencyStore{
		records: make(map[string]idempotencyRecord),
		ttl:     ttl,
		now:     now,
	}
}

var ErrIdempotencyConflict = errors.New("idempotency key reused with different payload")

// CheckOrStore checks an existing key or registers a response once computed.
func (s *IdempotencyStore) CheckOrStore(key string, payload []byte, produce func() (int, []byte)) (status int, body []byte, replayed bool, err error) {
	sum := sha256.Sum256(payload)
	hash := hex.EncodeToString(sum[:])

	s.mu.Lock()
	defer s.mu.Unlock()

	now := s.now()
	if rec, ok := s.records[key]; ok {
		if s.ttl > 0 && now.Sub(rec.CreatedAt) > s.ttl {
			delete(s.records, key)
		} else if rec.PayloadHash != hash {
			return 0, nil, false, ErrIdempotencyConflict
		} else {
			return rec.StatusCode, slices.Clone(rec.Body), true, nil
		}
	}

	code, respBody := produce()
	s.records[key] = idempotencyRecord{
		PayloadHash: hash,
		StatusCode:  code,
		Body:        slices.Clone(respBody),
		CreatedAt:   now,
	}
	return code, respBody, false, nil
}

// TokenBucketLimiter implements per-key token bucket rate limiting.
type TokenBucketLimiter struct {
	mu         sync.Mutex
	ratePerSec float64
	burst      float64
	buckets    map[string]*bucket
	now        func() time.Time
}

type bucket struct {
	tokens float64
	last   time.Time
}

// NewTokenBucketLimiter constructs a limiter with steady refill rate and burst capacity.
func NewTokenBucketLimiter(ratePerSec, burst float64, now func() time.Time) *TokenBucketLimiter {
	if now == nil {
		now = time.Now
	}
	return &TokenBucketLimiter{
		ratePerSec: ratePerSec,
		burst:      burst,
		buckets:    make(map[string]*bucket),
		now:        now,
	}
}

// Allow checks whether key has 1 token available, returning remaining tokens and retry-after duration.
func (l *TokenBucketLimiter) Allow(key string) (allowed bool, remaining int, retryAfter time.Duration) {
	l.mu.Lock()
	defer l.mu.Unlock()

	now := l.now()
	b, ok := l.buckets[key]
	if !ok {
		b = &bucket{tokens: l.burst, last: now}
		l.buckets[key] = b
	}

	elapsed := now.Sub(b.last).Seconds()
	if elapsed > 0 {
		b.tokens = min(l.burst, b.tokens+elapsed*l.ratePerSec)
		b.last = now
	}

	if b.tokens >= 1 {
		b.tokens -= 1
		return true, int(b.tokens), 0
	}

	deficit := 1.0 - b.tokens
	wait := time.Duration((deficit / l.ratePerSec) * float64(time.Second))
	if wait < time.Second {
		wait = time.Second
	}
	return false, 0, wait
}

// API exposes REST endpoints for OrderStream step02.
type API struct {
	mu      sync.RWMutex
	orders  map[string]OrderResource
	seq     int
	idem    *IdempotencyStore
	limiter *TokenBucketLimiter
	now     func() time.Time
}

// NewAPI initializes the step02 REST handler.
func NewAPI(idem *IdempotencyStore, limiter *TokenBucketLimiter, now func() time.Time) *API {
	if now == nil {
		now = time.Now
	}
	return &API{
		orders:  make(map[string]OrderResource),
		idem:    idem,
		limiter: limiter,
		now:     now,
	}
}

// Handler returns the HTTP router wrapped with rate limiting and API version headers.
func (a *API) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /v1/orders", a.handleCreateOrder)
	mux.HandleFunc("GET /v1/orders", a.handleListOrders)
	mux.HandleFunc("GET /v1/orders/{id}", a.handleGetOrder)
	mux.HandleFunc("PATCH /v1/orders/{id}/cancel", a.handleCancelOrder)

	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if a.limiter != nil {
			clientKey := r.RemoteAddr
			if k := r.Header.Get("X-Client-Id"); k != "" {
				clientKey = k
			}
			ok, rem, retryAfter := a.limiter.Allow(clientKey)
			w.Header().Set("RateLimit-Remaining", strconv.Itoa(rem))
			if !ok {
				secs := max(1, int(retryAfter.Seconds()))
				w.Header().Set("Retry-After", strconv.Itoa(secs))
				http.Error(w, "rate limit exceeded", http.StatusTooManyRequests)
				return
			}
		}
		mux.ServeHTTP(w, r)
	})
}

type createOrderReq struct {
	CustomerID string `json:"customer_id"`
	Currency   string `json:"currency"`
	TotalMinor int64  `json:"total_minor"`
}

func (a *API) handleCreateOrder(w http.ResponseWriter, r *http.Request) {
	key := strings.TrimSpace(r.Header.Get("Idempotency-Key"))
	if len(key) < 8 {
		http.Error(w, "Idempotency-Key header (min 8 chars) is required", http.StatusBadRequest)
		return
	}
	raw, err := io.ReadAll(r.Body)
	if err != nil {
		http.Error(w, "failed to read body", http.StatusBadRequest)
		return
	}

	var req createOrderReq
	if err := json.Unmarshal(raw, &req); err != nil || req.CustomerID == "" || req.TotalMinor <= 0 {
		http.Error(w, "invalid order payload", http.StatusBadRequest)
		return
	}

	status, body, replayed, err := a.idem.CheckOrStore(key, raw, func() (int, []byte) {
		a.mu.Lock()
		defer a.mu.Unlock()
		a.seq++
		ord := OrderResource{
			ID:         fmt.Sprintf("ord-%06d", a.seq),
			CustomerID: req.CustomerID,
			Currency:   req.Currency,
			TotalMinor: req.TotalMinor,
			Status:     "PENDING",
			Version:    1,
			CreatedAt:  a.now().UTC(),
		}
		a.orders[ord.ID] = ord
		b, _ := json.Marshal(ord)
		return http.StatusCreated, b
	})
	if errors.Is(err, ErrIdempotencyConflict) {
		http.Error(w, err.Error(), http.StatusConflict)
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

func (a *API) handleListOrders(w http.ResponseWriter, r *http.Request) {
	limit := 20
	if rawLimit := r.URL.Query().Get("limit"); rawLimit != "" {
		v, err := strconv.Atoi(rawLimit)
		if err != nil {
			http.Error(w, "invalid limit", http.StatusBadRequest)
			return
		}
		limit = v
	}
	cursor := r.URL.Query().Get("cursor")

	a.mu.RLock()
	all := make([]OrderResource, 0, len(a.orders))
	for _, o := range a.orders {
		all = append(all, o)
	}
	a.mu.RUnlock()

	page, err := PaginateOrders(all, cursor, limit)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "private, max-age=5")
	_ = json.NewEncoder(w).Encode(page)
}

func (a *API) handleGetOrder(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	a.mu.RLock()
	ord, ok := a.orders[id]
	a.mu.RUnlock()
	if !ok {
		http.Error(w, "order not found", http.StatusNotFound)
		return
	}
	etag := ord.ETag()
	w.Header().Set("ETag", etag)
	w.Header().Set("Cache-Control", "private, max-age=30, must-revalidate")
	if r.Header.Get("If-None-Match") == etag {
		w.WriteHeader(http.StatusNotModified)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(ord)
}

func (a *API) handleCancelOrder(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	ifMatch := r.Header.Get("If-Match")

	a.mu.Lock()
	defer a.mu.Unlock()
	ord, ok := a.orders[id]
	if !ok {
		http.Error(w, "order not found", http.StatusNotFound)
		return
	}
	if ifMatch != "" && ifMatch != ord.ETag() {
		http.Error(w, "precondition failed: stale ETag", http.StatusPreconditionFailed)
		return
	}
	ord.Status = "CANCELLED"
	ord.Version++
	a.orders[id] = ord
	w.Header().Set("ETag", ord.ETag())
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(ord)
}
