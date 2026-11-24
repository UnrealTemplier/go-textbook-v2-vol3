// Package step06 models asynchronous messaging semantics from RabbitMQ and NATS:
// AMQP exchanges (Direct, Fanout, Topic), prefetch/QoS, manual Ack/Nack with retry
// and Dead Letter Queue (DLQ), plus NATS subject wildcard matching ('*' and '>').
package step06

import (
	"errors"
	"slices"
	"strings"
	"sync"
)

// ExchangeType mirrors AMQP exchange routing strategies.
type ExchangeType string

const (
	ExchangeDirect ExchangeType = "direct"
	ExchangeFanout ExchangeType = "fanout"
	ExchangeTopic  ExchangeType = "topic"
)

// Message represents an envelope passing through a queue or subject router.
type Message struct {
	ID         string
	RoutingKey string
	Payload    []byte
	Attempts   int
	DeadReason string
}

// Binding links a queue to an exchange with a routing pattern.
type Binding struct {
	Queue   string
	Pattern string
}

// MatchAMQPTopic implements AMQP topic matching where '*' matches 1 word and '#' matches 0+ words.
func MatchAMQPTopic(pattern, routingKey string) bool {
	pParts := strings.Split(pattern, ".")
	kParts := strings.Split(routingKey, ".")
	return matchAMQPParts(pParts, kParts)
}

func matchAMQPParts(p, k []string) bool {
	if len(p) == 0 && len(k) == 0 {
		return true
	}
	if len(p) > 0 && p[0] == "#" {
		if len(p) == 1 {
			return true
		}
		for i := 0; i <= len(k); i++ {
			if matchAMQPParts(p[1:], k[i:]) {
				return true
			}
		}
		return false
	}
	if len(p) == 0 || len(k) == 0 {
		return false
	}
	if p[0] == "*" || p[0] == k[0] {
		return matchAMQPParts(p[1:], k[1:])
	}
	return false
}

// MatchNATSSubject implements NATS subject matching ('*' = 1 token, '>' = 1+ trailing tokens).
func MatchNATSSubject(pattern, subject string) bool {
	p := strings.Split(pattern, ".")
	s := strings.Split(subject, ".")
	for i := 0; i < len(p); i++ {
		if p[i] == ">" {
			return i == len(p)-1 && len(s) > i
		}
		if i >= len(s) {
			return false
		}
		if p[i] != "*" && p[i] != s[i] {
			return false
		}
	}
	return len(p) == len(s)
}

// QueueBroker simulates RabbitMQ exchanges, queues, prefetch QoS, retries, and DLQ.
type QueueBroker struct {
	mu         sync.Mutex
	exchanges  map[string]ExchangeType
	bindings   map[string][]Binding
	queues     map[string][]Message
	dlq        map[string][]Message
	maxRetries int
}

// NewQueueBroker creates a broker with a maximum retry budget before moving messages to DLQ.
func NewQueueBroker(maxRetries int) *QueueBroker {
	if maxRetries < 1 {
		maxRetries = 1
	}
	return &QueueBroker{
		exchanges:  make(map[string]ExchangeType),
		bindings:   make(map[string][]Binding),
		queues:     make(map[string][]Message),
		dlq:        make(map[string][]Message),
		maxRetries: maxRetries,
	}
}

func (b *QueueBroker) DeclareExchange(name string, kind ExchangeType) {
	b.mu.Lock()
	defer b.mu.Unlock()
	b.exchanges[name] = kind
}

func (b *QueueBroker) BindQueue(exchange, queue, pattern string) error {
	b.mu.Lock()
	defer b.mu.Unlock()
	if _, ok := b.exchanges[exchange]; !ok {
		return errors.New("exchange does not exist")
	}
	b.bindings[exchange] = append(b.bindings[exchange], Binding{Queue: queue, Pattern: pattern})
	return nil
}

// Publish routes a message to all matching bound queues (publisher confirm returns routed count).
func (b *QueueBroker) Publish(exchange, routingKey string, msg Message) (int, error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	kind, ok := b.exchanges[exchange]
	if !ok {
		return 0, errors.New("unknown exchange")
	}
	routed := 0
	seen := make(map[string]bool)
	for _, bind := range b.bindings[exchange] {
		matched := false
		switch kind {
		case ExchangeFanout:
			matched = true
		case ExchangeDirect:
			matched = bind.Pattern == routingKey
		case ExchangeTopic:
			matched = MatchAMQPTopic(bind.Pattern, routingKey)
		}
		if matched && !seen[bind.Queue] {
			seen[bind.Queue] = true
			copyMsg := msg
			copyMsg.RoutingKey = routingKey
			copyMsg.Payload = slices.Clone(msg.Payload)
			b.queues[bind.Queue] = append(b.queues[bind.Queue], copyMsg)
			routed++
		}
	}
	return routed, nil
}

// ConsumeBatch fetches up to prefetch messages and runs handler; failed messages retry or move to DLQ.
func (b *QueueBroker) ConsumeBatch(queue string, prefetch int, handler func(Message) error) (acked, retried, deadLettered int) {
	if prefetch <= 0 {
		prefetch = 1
	}
	b.mu.Lock()
	q := b.queues[queue]
	n := min(prefetch, len(q))
	batch := slices.Clone(q[:n])
	b.queues[queue] = slices.Clone(q[n:])
	b.mu.Unlock()

	for _, m := range batch {
		m.Attempts++
		if err := handler(m); err == nil {
			acked++
			continue
		} else if m.Attempts >= b.maxRetries {
			m.DeadReason = err.Error()
			b.mu.Lock()
			b.dlq[queue+".dlq"] = append(b.dlq[queue+".dlq"], m)
			b.mu.Unlock()
			deadLettered++
		} else {
			b.mu.Lock()
			b.queues[queue] = append(b.queues[queue], m)
			b.mu.Unlock()
			retried++
		}
	}
	return acked, retried, deadLettered
}

func (b *QueueBroker) QueueLen(queue string) int {
	b.mu.Lock()
	defer b.mu.Unlock()
	return len(b.queues[queue])
}

func (b *QueueBroker) DLQ(queue string) []Message {
	b.mu.Lock()
	defer b.mu.Unlock()
	return slices.Clone(b.dlq[queue+".dlq"])
}
