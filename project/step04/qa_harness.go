// Package step04 provides industrial QA building blocks for OrderStream:
// manual test doubles (Fake/Spy), deterministic concurrency testing with a barrier,
// contract response checking, golden file helpers, and a fuzz-ready parser.
package step04

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

// ParsedOrderRequest is the normalized result of parsing an incoming order command string.
// Format: "customer_id|currency|amount_minor"
type ParsedOrderRequest struct {
	CustomerID  string `json:"customer_id"`
	Currency    string `json:"currency"`
	AmountMinor int64  `json:"amount_minor"`
}

// ParseOrderRequest parses a pipe-delimited command and guarantees invariant checks.
func ParseOrderRequest(raw string) (ParsedOrderRequest, error) {
	parts := strings.Split(raw, "|")
	if len(parts) != 3 {
		return ParsedOrderRequest{}, errors.New("expected 3 fields separated by '|'")
	}
	cust := strings.TrimSpace(parts[0])
	cur := strings.TrimSpace(parts[1])
	amtStr := strings.TrimSpace(parts[2])
	if cust == "" {
		return ParsedOrderRequest{}, errors.New("customer_id must not be empty")
	}
	switch cur {
	case "RUB", "USD", "EUR":
	default:
		return ParsedOrderRequest{}, fmt.Errorf("unsupported currency %q", cur)
	}
	amt, err := strconv.ParseInt(amtStr, 10, 64)
	if err != nil || amt <= 0 {
		return ParsedOrderRequest{}, errors.New("amount_minor must be a positive integer")
	}
	return ParsedOrderRequest{
		CustomerID:  cust,
		Currency:    cur,
		AmountMinor: amt,
	}, nil
}

// EventPublisher is a small consumer-side interface for spying on emitted events.
type EventPublisher interface {
	Publish(topic string, key string, payload []byte) error
}

// SpyPublisher records every published message for assertions without external brokers.
type SpyPublisher struct {
	mu       sync.Mutex
	Messages []PublishedMessage
	FailNext bool
}

// PublishedMessage captures one call to Publish.
type PublishedMessage struct {
	Topic   string
	Key     string
	Payload string
}

// Publish implements EventPublisher.
func (s *SpyPublisher) Publish(topic string, key string, payload []byte) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.FailNext {
		s.FailNext = false
		return errors.New("simulated broker failure")
	}
	s.Messages = append(s.Messages, PublishedMessage{
		Topic:   topic,
		Key:     key,
		Payload: string(payload),
	})
	return nil
}

// FakeClock allows deterministic time advancement without time.Sleep in tests.
type FakeClock struct {
	mu  sync.Mutex
	now time.Time
}

// NewFakeClock initializes a deterministic clock at t0.
func NewFakeClock(t0 time.Time) *FakeClock {
	return &FakeClock{now: t0}
}

// Now returns the current virtual timestamp.
func (c *FakeClock) Now() time.Time {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.now
}

// Advance shifts the virtual clock forward.
func (c *FakeClock) Advance(d time.Duration) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.now = c.now.Add(d)
}

// AssertGolden compares actual bytes against a golden file (or creates/updates it when update=true).
func AssertGolden(path string, actual []byte, update bool) error {
	if update {
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			return err
		}
		return os.WriteFile(path, actual, 0o644)
	}
	want, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	if string(want) != string(actual) {
		return fmt.Errorf("golden mismatch:\nwant:\n%s\ngot:\n%s", want, actual)
	}
	return nil
}

// ValidateOrderContractJSON verifies consumer-driven contract fields on a serialized JSON order.
func ValidateOrderContractJSON(raw []byte) error {
	var obj map[string]any
	if err := json.Unmarshal(raw, &obj); err != nil {
		return err
	}
	for _, field := range []string{"id", "customer_id", "status", "total_minor", "currency"} {
		v, ok := obj[field]
		if !ok || v == nil {
			return fmt.Errorf("contract violation: missing required field %q", field)
		}
	}
	return nil
}
