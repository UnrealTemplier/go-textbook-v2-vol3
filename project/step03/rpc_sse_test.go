package step03

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestProtobufWireRoundTripAndSizeAdvantage(t *testing.T) {
	cmd := OrderCommand{
		OrderID:    "ord-20261124-0001",
		CustomerID: "cust-9081",
		Amount:     149900,
	}
	wire := cmd.MarshalProto()
	jsonBytes, _ := json.Marshal(cmd)
	if len(wire) >= len(jsonBytes) {
		t.Fatalf("expected protobuf wire (%d B) smaller than JSON (%d B)", len(wire), len(jsonBytes))
	}
	decoded, err := UnmarshalOrderCommand(wire)
	if err != nil {
		t.Fatalf("UnmarshalOrderCommand: %v", err)
	}
	if decoded != cmd {
		t.Fatalf("mismatch: got %+v want %+v", decoded, cmd)
	}
}

func TestRPCInterceptorsSSEAndBFF(t *testing.T) {
	var trace []string
	inter := func(ctx context.Context, method string, req []byte, next UnaryHandler) ([]byte, error) {
		md := MetadataFromContext(ctx)
		trace = append(trace, method+":"+md["x-trace-id"])
		return next(ctx, req)
	}
	eng := NewRPCEngine(inter)

	ctx := WithMetadata(context.Background(), Metadata{"x-trace-id": "tr-77"})
	resp, err := eng.InvokeUnary(ctx, "/orderstream.v1.OrderService/CreateOrder",
		OrderCommand{OrderID: "ord-1", CustomerID: "c-1", Amount: 500}.MarshalProto(),
		func(ctx context.Context, req []byte) ([]byte, error) {
			c, err := UnmarshalOrderCommand(req)
			if err != nil {
				return nil, err
			}
			return []byte(c.OrderID + ":OK"), nil
		},
	)
	if err != nil || string(resp) != "ord-1:OK" {
		t.Fatalf("unexpected unary result: %q err=%v", resp, err)
	}
	if len(trace) != 1 || trace[0] != "/orderstream.v1.OrderService/CreateOrder:tr-77" {
		t.Fatalf("unexpected interceptor trace: %v", trace)
	}

	// SSE stream test
	eng.PublishEvent(OrderEvent{EventID: "ev-1", OrderID: "ord-1", Status: "RESERVED"})
	eng.PublishEvent(OrderEvent{EventID: "ev-2", OrderID: "ord-1", Status: "PAID"})

	mux := http.NewServeMux()
	mux.HandleFunc("GET /orders/{id}/events", SSEHandler(eng))
	req := httptest.NewRequest(http.MethodGet, "/orders/ord-1/events", nil)
	rec := httptest.NewRecorder()
	mux.ServeHTTP(rec, req)
	body := rec.Body.String()
	if !strings.Contains(body, "event: order_status") || !strings.Contains(body, `"status":"PAID"`) {
		t.Fatalf("unexpected SSE body: %s", body)
	}

	// BFF aggregator happy path & cancellation propagation
	sum, err := BuildBFFSummary(context.Background(), "ord-1",
		func(context.Context, string) (string, error) { return "PAID", nil },
		func(context.Context, string) (bool, error) { return true, nil },
		func(context.Context, string) (string, error) { return "TRK-99", nil },
	)
	if err != nil || !sum.Paid || sum.Tracking != "TRK-99" {
		t.Fatalf("unexpected summary: %+v err=%v", sum, err)
	}

	_, err = BuildBFFSummary(context.Background(), "ord-1",
		func(context.Context, string) (string, error) { return "", errors.New("orders down") },
		func(ctx context.Context, _ string) (bool, error) {
			<-ctx.Done()
			return false, ctx.Err()
		},
		func(context.Context, string) (string, error) {
			time.Sleep(5 * time.Millisecond)
			return "", nil
		},
	)
	if err == nil {
		t.Fatal("expected error from failing BFF branch")
	}
}
