package step07

import (
	"errors"
	"testing"
)

func TestIdempotentPartitionedLogRebalanceAndCompaction(t *testing.T) {
	t.Parallel()
	log := NewPartitionedLog(4)

	p1, off1, dup, err := log.AppendIdempotent("prod-1", 1, "ord-100", []byte(`{"status":"PENDING"}`))
	if err != nil || dup || off1 != 0 {
		t.Fatalf("append 1 failed: p=%d off=%d dup=%v err=%v", p1, off1, dup, err)
	}
	// Duplicate retry with same (producer, seq) is ignored safely.
	_, _, dup2, err := log.AppendIdempotent("prod-1", 1, "ord-100", []byte(`{"status":"PENDING"}`))
	if err != nil || !dup2 {
		t.Fatalf("expected duplicate flag, got dup=%v err=%v", dup2, err)
	}
	// Out-of-order seq gap fails loudly.
	if _, _, _, err := log.AppendIdempotent("prod-1", 3, "ord-100", []byte("x")); !errors.Is(err, ErrOutOfOrderSeq) {
		t.Fatalf("expected ErrOutOfOrderSeq, got %v", err)
	}

	p2, off2, _, err := log.AppendIdempotent("prod-1", 2, "ord-100", []byte(`{"status":"PAID"}`))
	if err != nil || p2 != p1 || off2 != 1 {
		t.Fatalf("expected same partition %d and offset 1, got p=%d off=%d err=%v", p1, p2, off2, err)
	}

	// Tombstone for another key on same or different partition.
	p3, _, _, _ := log.AppendIdempotent("prod-1", 3, "ord-200", []byte(`{"status":"PENDING"}`))
	_, _, _, _ = log.AppendIdempotent("prod-1", 4, "ord-200", nil)

	log.CompactPartition(p1)
	recs := log.ReadFrom(p1, 0, 10)
	if len(recs) == 0 {
		t.Fatal("expected compacted record for ord-100")
	}
	foundPaid := false
	for _, r := range recs {
		if r.Key == "ord-100" && string(r.Value) == `{"status":"PAID"}` {
			foundPaid = true
		}
	}
	if !foundPaid {
		t.Fatalf("expected latest PAID record after compaction, got %+v", recs)
	}
	if p3 == p1 {
		for _, r := range recs {
			if r.Key == "ord-200" {
				t.Fatal("expected tombstone key ord-200 to be removed")
			}
		}
	}

	// Consumer group assignment and offset commit.
	assign := AssignPartitions(4, []string{"worker-b", "worker-a"})
	if len(assign["worker-a"]) != 2 || len(assign["worker-b"]) != 2 {
		t.Fatalf("uneven assignment: %+v", assign)
	}
	log.CommitOffset("orders-cg", p1, 2)
	if got := log.CommittedOffset("orders-cg", p1); got != 2 {
		t.Fatalf("expected offset 2, got %d", got)
	}
}
