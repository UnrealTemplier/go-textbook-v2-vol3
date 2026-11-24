// Package step03 demonstrates Protobuf binary wire encoding (varint, tags, length-delimited),
// an in-memory gRPC-style unary + server-streaming RPC dispatcher with interceptors and deadlines,
// Server-Sent Events (SSE) over HTTP, and a BFF order-summary aggregator.
package step03

import (
	"bytes"
	"context"
	"encoding/binary"
	"errors"
	"fmt"
	"io"
	"net/http"
	"sync"
	"time"
)

// Protobuf wire types (matching proto3 specification).
const (
	WireVarint          uint64 = 0
	WireLengthDelimited uint64 = 2
)

// OrderCommand mirrors orderstream.v1.CreateOrderRequest on the wire.
type OrderCommand struct {
	OrderID    string
	CustomerID string
	Amount     int64
}

// MarshalProto encodes OrderCommand using canonical protobuf wire format (no external protoc runtime required).
func (c OrderCommand) MarshalProto() []byte {
	var buf bytes.Buffer
	writeStringField(&buf, 1, c.OrderID)
	writeStringField(&buf, 2, c.CustomerID)
	if c.Amount != 0 {
		writeTag(&buf, 3, WireVarint)
		writeUvarint(&buf, uint64(c.Amount))
	}
	return buf.Bytes()
}

// UnmarshalOrderCommand decodes a protobuf wire payload into OrderCommand, skipping unknown fields safely.
func UnmarshalOrderCommand(data []byte) (OrderCommand, error) {
	var cmd OrderCommand
	pos := 0
	for pos < len(data) {
		tag, n := binary.Uvarint(data[pos:])
		if n <= 0 {
			return OrderCommand{}, errors.New("corrupt protobuf tag")
		}
		pos += n
		fieldNum := tag >> 3
		wireType := tag & 0x7

		switch wireType {
		case WireVarint:
			v, vn := binary.Uvarint(data[pos:])
			if vn <= 0 {
				return OrderCommand{}, errors.New("corrupt varint field")
			}
			pos += vn
			if fieldNum == 3 {
				cmd.Amount = int64(v)
			}
		case WireLengthDelimited:
			ln, lnn := binary.Uvarint(data[pos:])
			if lnn <= 0 || pos+lnn+int(ln) > len(data) {
				return OrderCommand{}, errors.New("corrupt length-delimited field")
			}
			pos += lnn
			val := string(data[pos : pos+int(ln)])
			pos += int(ln)
			switch fieldNum {
			case 1:
				cmd.OrderID = val
			case 2:
				cmd.CustomerID = val
			}
		default:
			return OrderCommand{}, fmt.Errorf("unsupported wire type %d", wireType)
		}
	}
	return cmd, nil
}

func writeTag(buf *bytes.Buffer, field uint64, wire uint64) {
	writeUvarint(buf, (field<<3)|wire)
}

func writeUvarint(buf *bytes.Buffer, v uint64) {
	var tmp [binary.MaxVarintLen64]byte
	n := binary.PutUvarint(tmp[:], v)
	buf.Write(tmp[:n])
}

func writeStringField(buf *bytes.Buffer, field uint64, s string) {
	if s == "" {
		return
	}
	writeTag(buf, field, WireLengthDelimited)
	writeUvarint(buf, uint64(len(s)))
	buf.WriteString(s)
}

// Metadata models gRPC request metadata (key -> values).
type Metadata map[string]string

type metadataKey struct{}

// WithMetadata attaches RPC metadata to context.
func WithMetadata(ctx context.Context, md Metadata) context.Context {
	return context.WithValue(ctx, metadataKey{}, md)
}

// MetadataFromContext reads RPC metadata from context.
func MetadataFromContext(ctx context.Context) Metadata {
	if md, ok := ctx.Value(metadataKey{}).(Metadata); ok {
		return md
	}
	return nil
}

// UnaryHandler handles a single binary RPC payload and returns a binary response.
type UnaryHandler func(ctx context.Context, req []byte) ([]byte, error)

// UnaryInterceptor wraps a UnaryHandler for cross-cutting concerns (deadlines, auth, logging).
type UnaryInterceptor func(ctx context.Context, method string, req []byte, next UnaryHandler) ([]byte, error)

// OrderEvent represents a real-time status event delivered via gRPC streaming or SSE.
type OrderEvent struct {
	EventID string `json:"event_id"`
	OrderID string `json:"order_id"`
	Status  string `json:"status"`
}

// RPCEngine provides in-process unary RPC with interceptor chaining and server streaming.
type RPCEngine struct {
	interceptors []UnaryInterceptor
	mu           sync.RWMutex
	events       map[string][]OrderEvent
	subs         map[string][]chan OrderEvent
}

// NewRPCEngine creates an RPCEngine with optional unary interceptors.
func NewRPCEngine(interceptors ...UnaryInterceptor) *RPCEngine {
	return &RPCEngine{
		interceptors: interceptors,
		events:       make(map[string][]OrderEvent),
		subs:         make(map[string][]chan OrderEvent),
	}
}

// InvokeUnary runs interceptors in registration order and enforces context deadlines.
func (e *RPCEngine) InvokeUnary(ctx context.Context, method string, req []byte, handler UnaryHandler) ([]byte, error) {
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	chained := handler
	for i := len(e.interceptors) - 1; i >= 0; i-- {
		inter := e.interceptors[i]
		next := chained
		chained = func(c context.Context, r []byte) ([]byte, error) {
			return inter(c, method, r, next)
		}
	}
	return chained(ctx, req)
}

// PublishEvent records an order event and broadcasts it to active stream subscribers.
func (e *RPCEngine) PublishEvent(ev OrderEvent) {
	e.mu.Lock()
	defer e.mu.Unlock()
	e.events[ev.OrderID] = append(e.events[ev.OrderID], ev)
	for _, ch := range e.subs[ev.OrderID] {
		select {
		case ch <- ev:
		default:
		}
	}
}

// Subscribe returns a channel of live events after replaying historical events for orderID.
func (e *RPCEngine) Subscribe(ctx context.Context, orderID string) <-chan OrderEvent {
	ch := make(chan OrderEvent, 16)
	e.mu.Lock()
	hist := append([]OrderEvent(nil), e.events[orderID]...)
	e.subs[orderID] = append(e.subs[orderID], ch)
	e.mu.Unlock()

	go func() {
		defer close(ch)
		for _, ev := range hist {
			select {
			case ch <- ev:
			case <-ctx.Done():
				return
			}
		}
		<-ctx.Done()
	}()
	return ch
}

// SSEHandler streams OrderEvent messages in text/event-stream format.
func SSEHandler(engine *RPCEngine) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		orderID := r.PathValue("id")
		w.Header().Set("Content-Type", "text/event-stream")
		w.Header().Set("Cache-Control", "no-cache")
		w.Header().Set("Connection", "keep-alive")

		ctx, cancel := context.WithTimeout(r.Context(), 50*time.Millisecond)
		defer cancel()
		ch := engine.Subscribe(ctx, orderID)
		flusher, _ := w.(http.Flusher)

		for ev := range ch {
			_, _ = fmt.Fprintf(w, "id: %s\nevent: order_status\ndata: {\"order_id\":%q,\"status\":%q}\n\n",
				ev.EventID, ev.OrderID, ev.Status)
			if flusher != nil {
				flusher.Flush()
			}
		}
		_, _ = io.WriteString(w, ": stream-closed\n\n")
	}
}

// BFFOrderSummary aggregates data from orders, payments, and shipping backends concurrently.
type BFFOrderSummary struct {
	OrderID  string
	Status   string
	Paid     bool
	Tracking string
}

// BuildBFFSummary fetches 3 downstream projections in parallel with a shared context budget.
func BuildBFFSummary(
	ctx context.Context,
	orderID string,
	fetchOrder func(context.Context, string) (string, error),
	fetchPayment func(context.Context, string) (bool, error),
	fetchShipping func(context.Context, string) (string, error),
) (BFFOrderSummary, error) {
	ctx, cancel := context.WithCancel(ctx)
	defer cancel()

	var (
		wg       sync.WaitGroup
		mu       sync.Mutex
		firstErr error
		summary  BFFOrderSummary
	)
	summary.OrderID = orderID

	setErr := func(err error) {
		if err == nil {
			return
		}
		mu.Lock()
		if firstErr == nil {
			firstErr = err
			cancel()
		}
		mu.Unlock()
	}

	wg.Add(3)
	go func() {
		defer wg.Done()
		st, err := fetchOrder(ctx, orderID)
		if err != nil {
			setErr(err)
			return
		}
		mu.Lock()
		summary.Status = st
		mu.Unlock()
	}()
	go func() {
		defer wg.Done()
		paid, err := fetchPayment(ctx, orderID)
		if err != nil {
			setErr(err)
			return
		}
		mu.Lock()
		summary.Paid = paid
		mu.Unlock()
	}()
	go func() {
		defer wg.Done()
		trk, err := fetchShipping(ctx, orderID)
		if err != nil {
			setErr(err)
			return
		}
		mu.Lock()
		summary.Tracking = trk
		mu.Unlock()
	}()

	wg.Wait()
	if firstErr != nil {
		return BFFOrderSummary{}, firstErr
	}
	return summary, nil
}
