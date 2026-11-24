package step04

import (
	"encoding/json"
	"path/filepath"
	"sync"
	"testing"
	"time"
)

func TestSpyPublisherAndFakeClockDeterminism(t *testing.T) {
	t.Parallel()
	clk := NewFakeClock(time.Date(2026, 11, 24, 10, 0, 0, 0, time.UTC))
	spy := &SpyPublisher{}

	var wg sync.WaitGroup
	start := make(chan struct{})
	for i := range 8 {
		wg.Add(1)
		go func(idx int) {
			defer wg.Done()
			<-start
			_ = spy.Publish("orders.events", "ord-1", []byte(clk.Now().Format(time.RFC3339)))
			_ = idx
		}(i)
	}
	close(start)
	wg.Wait()

	if len(spy.Messages) != 8 {
		t.Fatalf("expected 8 messages, got %d", len(spy.Messages))
	}
	clk.Advance(5 * time.Minute)
	if got := clk.Now().Minute(); got != 5 {
		t.Fatalf("expected minute 5, got %d", got)
	}
}

func TestGoldenAndContractValidation(t *testing.T) {
	t.Parallel()
	dir := t.TempDir()
	golden := filepath.Join(dir, "order_contract.golden.json")
	payload := map[string]any{
		"id":          "ord-001",
		"customer_id": "cust-10",
		"status":      "PENDING",
		"total_minor": 4200,
		"currency":    "RUB",
	}
	raw, _ := json.MarshalIndent(payload, "", "  ")

	if err := AssertGolden(golden, raw, true); err != nil {
		t.Fatalf("write golden: %v", err)
	}
	if err := AssertGolden(golden, raw, false); err != nil {
		t.Fatalf("verify golden: %v", err)
	}
	if err := ValidateOrderContractJSON(raw); err != nil {
		t.Fatalf("contract valid payload failed: %v", err)
	}
	if err := ValidateOrderContractJSON([]byte(`{"id":"1"}`)); err == nil {
		t.Fatal("expected contract violation error")
	}
}

func FuzzParseOrderRequest(f *testing.F) {
	f.Add("cust-1|RUB|1500")
	f.Add("bad-input")
	f.Add("cust-2|USD|-10")
	f.Add("|EUR|100")

	f.Fuzz(func(t *testing.T, input string) {
		parsed, err := ParseOrderRequest(input)
		if err != nil {
			return
		}
		if parsed.CustomerID == "" || parsed.AmountMinor <= 0 {
			t.Fatalf("invariant violated for %q: %+v", input, parsed)
		}
		if parsed.Currency != "RUB" && parsed.Currency != "USD" && parsed.Currency != "EUR" {
			t.Fatalf("invalid currency leaked: %q", parsed.Currency)
		}
	})
}
