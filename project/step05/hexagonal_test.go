package step05

import (
	"context"
	"errors"
	"testing"
	"time"
)

func TestHexagonalOrderAggregateAndUseCase(t *testing.T) {
	t.Parallel()
	repo := NewInMemoryRepoAdapter()
	sink := &SliceSinkAdapter{}
	fixed := time.Date(2026, 11, 24, 15, 0, 0, 0, time.UTC)
	uc := NewOrderUseCase(repo, sink, func() time.Time { return fixed })

	lines := []OrderLine{
		{SKU: "go-vol3", Quantity: 2, Unit: Money{Minor: 1990, Currency: "RUB"}},
		{SKU: "sticker", Quantity: 1, Unit: Money{Minor: 250, Currency: "RUB"}},
	}
	agg, err := uc.PlaceAndPay(context.Background(), "ord-hex-1", "cust-1", lines)
	if err != nil {
		t.Fatalf("PlaceAndPay: %v", err)
	}
	if agg.Total().Minor != 4230 || agg.Status() != StatusPaid || agg.Version() != 3 {
		t.Fatalf("unexpected aggregate state: total=%+v status=%s ver=%d", agg.Total(), agg.Status(), agg.Version())
	}
	if len(sink.Events) != 3 {
		t.Fatalf("expected 3 domain events, got %d", len(sink.Events))
	}

	// Cannot cancel an already paid order.
	if err := agg.Cancel(fixed); !errors.Is(err, ErrInvalidTransition) {
		t.Fatalf("expected ErrInvalidTransition, got %v", err)
	}

	// Currency mismatch rejected.
	_, err = NewOrderAggregate("ord-bad", "cust-1", []OrderLine{
		{SKU: "a", Quantity: 1, Unit: Money{Minor: 100, Currency: "RUB"}},
		{SKU: "b", Quantity: 1, Unit: Money{Minor: 100, Currency: "USD"}},
	}, fixed)
	if err == nil {
		t.Fatal("expected currency mismatch error")
	}
}
