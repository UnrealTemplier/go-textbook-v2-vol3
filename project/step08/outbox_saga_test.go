package step08

import (
	"context"
	"errors"
	"slices"
	"testing"
	"time"
)

func TestOutboxInboxCQRSAndReplayableSaga(t *testing.T) {
	t.Parallel()
	now := time.Date(2026, 11, 24, 16, 0, 0, 0, time.UTC)

	writeModel := NewOrderWriteModel()
	inbox := NewInboxConsumer()
	writeModel.SaveOrderWithOutbox("ord-s8", "PENDING", "ev-101", `{"status":"PENDING"}`, now)

	var relayed []OutboxRecord
	sent, err := writeModel.RelayPending(func(r OutboxRecord) error {
		relayed = append(relayed, r)
		return nil
	})
	if err != nil || sent != 1 {
		t.Fatalf("expected 1 relayed event, got %d err=%v", sent, err)
	}

	// Simulate at-least-once duplicate delivery to Inbox + CQRS projection.
	if dup := inbox.Handle(relayed[0]); dup {
		t.Fatal("first delivery must not be duplicate")
	}
	if dup := inbox.Handle(relayed[0]); !dup {
		t.Fatal("second delivery must be deduplicated by Inbox")
	}
	if view, ok := inbox.ReadProjection("ord-s8"); !ok || view != `{"status":"PENDING"}` {
		t.Fatalf("unexpected CQRS view: %q ok=%v", view, ok)
	}

	// Saga failure on Dispatch triggers RefundPayment then ReleaseInventory (LIFO).
	var log []string
	eng := NewWorkflowEngine()
	err = eng.RunOrderSaga(context.Background(), "wf-fail", "ord-s8", SagaActivities{
		ReserveInventory: func(context.Context, string) (string, error) {
			log = append(log, "reserve")
			return "res-1", nil
		},
		ReleaseInventory: func(context.Context, string) error {
			log = append(log, "release")
			return nil
		},
		ChargePayment: func(context.Context, string) (string, error) {
			log = append(log, "charge")
			return "pay-1", nil
		},
		RefundPayment: func(context.Context, string) error {
			log = append(log, "refund")
			return nil
		},
		DispatchShipment: func(context.Context, string) (string, error) {
			log = append(log, "dispatch-fail")
			return "", errors.New("carrier offline")
		},
	})
	if err == nil {
		t.Fatal("expected saga error")
	}
	wantLog := []string{"reserve", "charge", "dispatch-fail", "refund", "release"}
	if !slices.Equal(log, wantLog) {
		t.Fatalf("compensation order mismatch: got %v want %v", log, wantLog)
	}

	// Re-running after fixing Dispatch replays Reserve and Charge from history without re-executing them!
	reserveCalls := 0
	err = eng.RunOrderSaga(context.Background(), "wf-fail", "ord-s8", SagaActivities{
		ReserveInventory: func(context.Context, string) (string, error) {
			reserveCalls++
			return "res-1", nil
		},
		ChargePayment: func(context.Context, string) (string, error) {
			reserveCalls++
			return "pay-1", nil
		},
		DispatchShipment: func(context.Context, string) (string, error) {
			return "ship-1", nil
		},
	})
	if err != nil {
		t.Fatalf("expected replay recovery to succeed, got %v", err)
	}
	if reserveCalls != 0 {
		t.Fatalf("expected 0 activity re-executions on durable replay, got %d", reserveCalls)
	}
	if len(eng.History("wf-fail")) != 3 {
		t.Fatalf("expected 3 durable history events, got %d", len(eng.History("wf-fail")))
	}
}
