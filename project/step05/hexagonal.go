// Package step05 demonstrates Clean/Hexagonal Architecture and DDD aggregates for OrderStream:
// domain entities with strict state transitions and integer minor units,
// consumer-defined output ports, application use cases, and an explicit DI assembly.
package step05

import (
	"context"
	"errors"
	"fmt"
	"sync"
	"time"
)

// Money enforces integer minor units and matching currency arithmetic.
type Money struct {
	Minor    int64
	Currency string
}

// Add sums two Money amounts of the same currency.
func (m Money) Add(other Money) (Money, error) {
	if m.Currency != other.Currency {
		return Money{}, fmt.Errorf("currency mismatch: %s != %s", m.Currency, other.Currency)
	}
	return Money{Minor: m.Minor + other.Minor, Currency: m.Currency}, nil
}

// Status represents the order aggregate lifecycle.
type Status string

const (
	StatusPending    Status = "PENDING"
	StatusReserved   Status = "RESERVED"
	StatusPaid       Status = "PAID"
	StatusDispatched Status = "DISPATCHED"
	StatusCancelled  Status = "CANCELLED"
)

// OrderLine is a value object inside the Order aggregate.
type OrderLine struct {
	SKU      string
	Quantity int
	Unit     Money
}

// DomainEvent records a state change inside the Order aggregate.
type DomainEvent struct {
	Name     string
	OrderID  string
	Status   Status
	Occurred time.Time
}

// OrderAggregate encapsulates business invariants and state transitions.
type OrderAggregate struct {
	id         string
	customerID string
	lines      []OrderLine
	total      Money
	status     Status
	version    int
	events     []DomainEvent
}

var (
	ErrInvalidTransition = errors.New("invalid order state transition")
	ErrEmptyOrder        = errors.New("order must contain at least one line")
)

// NewOrderAggregate creates a PENDING order aggregate and emits OrderCreated.
func NewOrderAggregate(id, customerID string, lines []OrderLine, now time.Time) (*OrderAggregate, error) {
	if id == "" || customerID == "" {
		return nil, errors.New("id and customerID are required")
	}
	if len(lines) == 0 {
		return nil, ErrEmptyOrder
	}
	cur := lines[0].Unit.Currency
	total := Money{Minor: 0, Currency: cur}
	for _, ln := range lines {
		if ln.Quantity <= 0 || ln.Unit.Minor <= 0 {
			return nil, errors.New("line quantity and unit price must be positive")
		}
		var err error
		total, err = total.Add(Money{Minor: int64(ln.Quantity) * ln.Unit.Minor, Currency: ln.Unit.Currency})
		if err != nil {
			return nil, err
		}
	}
	agg := &OrderAggregate{
		id:         id,
		customerID: customerID,
		lines:      append([]OrderLine(nil), lines...),
		total:      total,
		status:     StatusPending,
		version:    1,
	}
	agg.events = append(agg.events, DomainEvent{
		Name:     "OrderCreated",
		OrderID:  id,
		Status:   StatusPending,
		Occurred: now,
	})
	return agg, nil
}

func (o *OrderAggregate) ID() string     { return o.id }
func (o *OrderAggregate) Status() Status { return o.status }
func (o *OrderAggregate) Total() Money   { return o.total }
func (o *OrderAggregate) Version() int   { return o.version }

// PullEvents drains uncommitted domain events.
func (o *OrderAggregate) PullEvents() []DomainEvent {
	out := o.events
	o.events = nil
	return out
}

// MarkReserved transitions PENDING -> RESERVED.
func (o *OrderAggregate) MarkReserved(now time.Time) error {
	if o.status != StatusPending {
		return fmt.Errorf("%w: %s -> %s", ErrInvalidTransition, o.status, StatusReserved)
	}
	o.status = StatusReserved
	o.version++
	o.events = append(o.events, DomainEvent{Name: "OrderReserved", OrderID: o.id, Status: o.status, Occurred: now})
	return nil
}

// MarkPaid transitions RESERVED -> PAID.
func (o *OrderAggregate) MarkPaid(now time.Time) error {
	if o.status != StatusReserved {
		return fmt.Errorf("%w: %s -> %s", ErrInvalidTransition, o.status, StatusPaid)
	}
	o.status = StatusPaid
	o.version++
	o.events = append(o.events, DomainEvent{Name: "OrderPaid", OrderID: o.id, Status: o.status, Occurred: now})
	return nil
}

// Cancel transitions PENDING or RESERVED -> CANCELLED.
func (o *OrderAggregate) Cancel(now time.Time) error {
	if o.status != StatusPending && o.status != StatusReserved {
		return fmt.Errorf("%w: %s -> %s", ErrInvalidTransition, o.status, StatusCancelled)
	}
	o.status = StatusCancelled
	o.version++
	o.events = append(o.events, DomainEvent{Name: "OrderCancelled", OrderID: o.id, Status: o.status, Occurred: now})
	return nil
}

// OrderRepository is a driven port owned by the application layer.
type OrderRepository interface {
	Save(ctx context.Context, agg *OrderAggregate) error
	Load(ctx context.Context, id string) (*OrderAggregate, error)
}

// EventSink is a driven port for publishing uncommitted domain events.
type EventSink interface {
	Publish(ctx context.Context, events []DomainEvent) error
}

// OrderUseCase orchestrates domain invariants with injected ports.
type OrderUseCase struct {
	repo OrderRepository
	sink EventSink
	now  func() time.Time
}

// NewOrderUseCase explicitly wires dependencies (no global state or DI containers).
func NewOrderUseCase(repo OrderRepository, sink EventSink, now func() time.Time) *OrderUseCase {
	if now == nil {
		now = time.Now
	}
	return &OrderUseCase{repo: repo, sink: sink, now: now}
}

// PlaceAndPay creates an order, reserves it, and marks it paid.
func (uc *OrderUseCase) PlaceAndPay(ctx context.Context, id, customerID string, lines []OrderLine) (*OrderAggregate, error) {
	agg, err := NewOrderAggregate(id, customerID, lines, uc.now())
	if err != nil {
		return nil, err
	}
	if err := agg.MarkReserved(uc.now()); err != nil {
		return nil, err
	}
	if err := agg.MarkPaid(uc.now()); err != nil {
		return nil, err
	}
	if err := uc.repo.Save(ctx, agg); err != nil {
		return nil, err
	}
	if err := uc.sink.Publish(ctx, agg.PullEvents()); err != nil {
		return nil, err
	}
	return agg, nil
}

// InMemoryRepoAdapter is a secondary adapter implementing OrderRepository.
type InMemoryRepoAdapter struct {
	mu    sync.RWMutex
	items map[string]*OrderAggregate
}

func NewInMemoryRepoAdapter() *InMemoryRepoAdapter {
	return &InMemoryRepoAdapter{items: make(map[string]*OrderAggregate)}
}

func (r *InMemoryRepoAdapter) Save(_ context.Context, agg *OrderAggregate) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.items[agg.ID()] = agg
	return nil
}

func (r *InMemoryRepoAdapter) Load(_ context.Context, id string) (*OrderAggregate, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	agg, ok := r.items[id]
	if !ok {
		return nil, fmt.Errorf("order %q not found", id)
	}
	return agg, nil
}

// SliceSinkAdapter is a secondary adapter implementing EventSink.
type SliceSinkAdapter struct {
	mu     sync.Mutex
	Events []DomainEvent
}

func (s *SliceSinkAdapter) Publish(_ context.Context, events []DomainEvent) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.Events = append(s.Events, events...)
	return nil
}
