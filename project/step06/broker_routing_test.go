package step06

import (
	"errors"
	"testing"
)

func TestTopicAndNATSSubjectMatching(t *testing.T) {
	t.Parallel()
	if !MatchAMQPTopic("orders.*.created", "orders.eu.created") {
		t.Fatal("expected AMQP * wildcard match")
	}
	if !MatchAMQPTopic("orders.#", "orders.eu.payment.failed") {
		t.Fatal("expected AMQP # wildcard match")
	}
	if MatchAMQPTopic("orders.*.created", "orders.eu.us.created") {
		t.Fatal("unexpected AMQP * match across two words")
	}

	if !MatchNATSSubject("orders.*.paid", "orders.ru.paid") {
		t.Fatal("expected NATS * match")
	}
	if !MatchNATSSubject("orders.>", "orders.ru.paid.v1") {
		t.Fatal("expected NATS > tail match")
	}
	if MatchNATSSubject("orders.>", "orders") {
		t.Fatal("NATS > requires at least one trailing token")
	}
}

func TestBrokerQoSRetryAndDLQ(t *testing.T) {
	t.Parallel()
	b := NewQueueBroker(2)
	b.DeclareExchange("orders.events", ExchangeTopic)
	if err := b.BindQueue("orders.events", "billing.q", "orders.*.created"); err != nil {
		t.Fatalf("bind: %v", err)
	}
	if err := b.BindQueue("orders.events", "audit.q", "orders.#"); err != nil {
		t.Fatalf("bind: %v", err)
	}

	routed, err := b.Publish("orders.events", "orders.ru.created", Message{ID: "m1", Payload: []byte("ok")})
	if err != nil || routed != 2 {
		t.Fatalf("expected 2 routed queues, got %d err=%v", routed, err)
	}
	_, _ = b.Publish("orders.events", "orders.ru.created", Message{ID: "poison", Payload: []byte("bad")})

	// Prefetch 1 processes m1 only.
	ack, ret, dlq := b.ConsumeBatch("billing.q", 1, func(m Message) error {
		if m.ID == "poison" {
			return errors.New("decode failure")
		}
		return nil
	})
	if ack != 1 || ret != 0 || dlq != 0 {
		t.Fatalf("unexpected first batch stats: ack=%d ret=%d dlq=%d", ack, ret, dlq)
	}

	// Poison fails twice and moves to DLQ on attempt 2.
	_, ret, dlq = b.ConsumeBatch("billing.q", 1, func(Message) error { return errors.New("bad json") })
	if ret != 1 || dlq != 0 {
		t.Fatalf("expected retry on attempt 1, got ret=%d dlq=%d", ret, dlq)
	}
	_, ret, dlq = b.ConsumeBatch("billing.q", 1, func(Message) error { return errors.New("bad json") })
	if ret != 0 || dlq != 1 {
		t.Fatalf("expected DLQ on attempt 2, got ret=%d dlq=%d", ret, dlq)
	}
	dead := b.DLQ("billing.q")
	if len(dead) != 1 || dead[0].ID != "poison" || dead[0].DeadReason != "bad json" {
		t.Fatalf("unexpected DLQ content: %+v", dead)
	}
}
