// Package step07 implements an append-only partitioned Commit Log inspired by Apache Kafka:
// FNV-1a key-based partitioning (preserving per-order ordering), producer idempotency
// via (ProducerID, Seq), consumer group partition assignment/rebalance with committed offsets,
// and tombstone-aware log compaction.
package step07

import (
	"errors"
	"fmt"
	"hash/fnv"
	"slices"
	"sync"
)

// Record is an immutable log entry inside a topic partition.
type Record struct {
	Offset     int64
	Key        string
	Value      []byte // nil represents a tombstone for Log Compaction
	ProducerID string
	Seq        int64
}

// PartitionedLog models a Kafka topic split into N append-only partitions.
type PartitionedLog struct {
	mu           sync.RWMutex
	partitions   [][]Record
	producerSeq  map[string]int64
	groupOffsets map[string]map[int]int64
}

// NewPartitionedLog initializes a topic with partitionCount partitions.
func NewPartitionedLog(partitionCount int) *PartitionedLog {
	if partitionCount <= 0 {
		partitionCount = 1
	}
	return &PartitionedLog{
		partitions:   make([][]Record, partitionCount),
		producerSeq:  make(map[string]int64),
		groupOffsets: make(map[string]map[int]int64),
	}
}

// PartitionFor computes deterministic partition index for a message key.
func (l *PartitionedLog) PartitionFor(key string) int {
	if key == "" {
		return 0
	}
	h := fnv.New32a()
	_, _ = h.Write([]byte(key))
	return int(h.Sum32()) % len(l.partitions)
}

var ErrOutOfOrderSeq = errors.New("producer sequence out of order")

// AppendIdempotent appends a record, deduplicating retries with the same (ProducerID, Seq).
func (l *PartitionedLog) AppendIdempotent(producerID string, seq int64, key string, value []byte) (partition int, offset int64, duplicate bool, err error) {
	l.mu.Lock()
	defer l.mu.Unlock()

	if producerID != "" {
		last := l.producerSeq[producerID]
		if seq <= last {
			return 0, 0, true, nil
		}
		if seq != last+1 {
			return 0, 0, false, fmt.Errorf("%w: got %d want %d", ErrOutOfOrderSeq, seq, last+1)
		}
		l.producerSeq[producerID] = seq
	}

	p := l.PartitionFor(key)
	nextOff := int64(len(l.partitions[p]))
	rec := Record{
		Offset:     nextOff,
		Key:        key,
		Value:      slices.Clone(value),
		ProducerID: producerID,
		Seq:        seq,
	}
	l.partitions[p] = append(l.partitions[p], rec)
	return p, nextOff, false, nil
}

// ReadFrom returns up to maxRecords starting at offset in the given partition.
func (l *PartitionedLog) ReadFrom(partition int, offset int64, maxRecords int) []Record {
	l.mu.RLock()
	defer l.mu.RUnlock()
	if partition < 0 || partition >= len(l.partitions) || offset < 0 {
		return nil
	}
	part := l.partitions[partition]
	if int(offset) >= len(part) {
		return nil
	}
	end := min(len(part), int(offset)+maxRecords)
	return slices.Clone(part[int(offset):end])
}

// CommitOffset persists consumer group offset for a partition.
func (l *PartitionedLog) CommitOffset(group string, partition int, offset int64) {
	l.mu.Lock()
	defer l.mu.Unlock()
	if l.groupOffsets[group] == nil {
		l.groupOffsets[group] = make(map[int]int64)
	}
	l.groupOffsets[group][partition] = offset
}

// CommittedOffset returns the next unread offset for a group and partition.
func (l *PartitionedLog) CommittedOffset(group string, partition int) int64 {
	l.mu.RLock()
	defer l.mu.RUnlock()
	if l.groupOffsets[group] == nil {
		return 0
	}
	return l.groupOffsets[group][partition]
}

// AssignPartitions performs deterministic range assignment for consumer group members.
func AssignPartitions(partitionCount int, members []string) map[string][]int {
	res := make(map[string][]int)
	if len(members) == 0 || partitionCount <= 0 {
		return res
	}
	sorted := slices.Clone(members)
	slices.Sort(sorted)
	for p := 0; p < partitionCount; p++ {
		owner := sorted[p%len(sorted)]
		res[owner] = append(res[owner], p)
	}
	return res
}

// CompactPartition keeps only the latest value per key and drops tombstones (Value == nil).
func (l *PartitionedLog) CompactPartition(partition int) int {
	l.mu.Lock()
	defer l.mu.Unlock()
	part := l.partitions[partition]
	latestIdx := make(map[string]int, len(part))
	for i, rec := range part {
		latestIdx[rec.Key] = i
	}
	compacted := make([]Record, 0, len(latestIdx))
	for i, rec := range part {
		if latestIdx[rec.Key] == i && rec.Value != nil {
			compacted = append(compacted, rec)
		}
	}
	l.partitions[partition] = compacted
	return len(compacted)
}
