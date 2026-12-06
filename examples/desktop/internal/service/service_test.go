package service

import (
	"context"
	"errors"
	"testing"
	"time"
)

func TestGreet(t *testing.T) {
	s := New(nil)
	if got, err := s.Greet(" Ada "); err != nil || got != "Hello, Ada" {
		t.Fatalf("%q %v", got, err)
	}
	if _, err := s.Greet(" "); err == nil {
		t.Fatal("expected validation failure")
	}
}

func TestWork(t *testing.T) {
	var progress []Progress
	s := New(func(p Progress) { progress = append(progress, p) })
	count, err := s.Work(context.Background(), "job", 2)
	if err != nil || count != 2 || len(progress) != 2 || progress[1].Completed != 2 {
		t.Fatalf("%d %v %v", count, err, progress)
	}
}

func TestCancellation(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	s := New(func(Progress) { cancel() })
	count, err := s.Work(ctx, "job", 10)
	if count != 1 || err != nil {
		t.Fatalf("%d %v", count, err)
	}
	if !s.acquire("job") {
		t.Fatal("job not released")
	}
	s.release("job")
}

func TestDuplicateAndCapacity(t *testing.T) {
	s := New(nil)
	for _, id := range []string{"a", "b", "c", "d"} {
		if !s.acquire(id) {
			t.Fatal(id)
		}
	}
	if s.acquire("a") || s.acquire("e") {
		t.Fatal("capacity not enforced")
	}
	s.release("a")
	if !s.acquire("e") {
		t.Fatal("capacity not released")
	}
}

func TestInvalidWork(t *testing.T) {
	if _, err := New(nil).Work(context.Background(), "", 0); err == nil {
		t.Fatal("expected validation failure")
	}
}

func TestConcurrentWorkCapacityAndRelease(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	started := make(chan string, 4)
	type outcome struct {
		count int
		err   error
	}
	results := make(chan outcome, 4)
	s := New(func(p Progress) {
		if p.Completed == 1 {
			started <- p.JobID
		}
	})
	for _, id := range []string{"a", "b", "c", "d"} {
		go func(id string) { count, err := s.Work(ctx, id, 100); results <- outcome{count, err} }(id)
	}
	deadline := time.NewTimer(5 * time.Second)
	defer deadline.Stop()
	for i := 0; i < 4; i++ {
		select {
		case <-started:
		case <-deadline.C:
			t.Fatal("workers did not start")
		}
	}
	if _, err := s.Work(ctx, "e", 1); err == nil {
		t.Fatal("capacity exceeded")
	}
	if _, err := s.Work(ctx, "a", 1); err == nil {
		t.Fatal("duplicate accepted")
	}
	cancel()
	for i := 0; i < 4; i++ {
		select {
		case result := <-results:
			if result.err != nil || result.count < 1 || result.count >= 100 {
				t.Fatalf("unexpected result: %+v", result)
			}
		case <-deadline.C:
			t.Fatal("worker did not exit")
		}
	}
	if n, err := s.Work(context.Background(), "a", 1); err != nil || n != 1 {
		t.Fatalf("capacity not released: %d %v", n, err)
	}
}

func TestCancellationBeforeFirstStep(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	s := New(func(Progress) { t.Fatal("unexpected progress") })
	count, err := s.Work(ctx, "job", 2)
	if count != 0 || err != nil {
		t.Fatalf("%d %v", count, err)
	}
	if !s.acquire("job") {
		t.Fatal("job not released")
	}
	s.release("job")
}

func TestDeadlineRemainsError(t *testing.T) {
	ctx, cancel := context.WithDeadline(context.Background(), time.Now().Add(-time.Second))
	defer cancel()
	count, err := New(nil).Work(ctx, "job", 2)
	if count != 0 || !errors.Is(err, context.DeadlineExceeded) {
		t.Fatalf("%d %v", count, err)
	}
}

func TestCancellationOnFinalProgress(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	s := New(func(Progress) { cancel() })
	count, err := s.Work(ctx, "job", 1)
	if count != 1 || err != nil {
		t.Fatalf("completed work must remain complete: %d %v", count, err)
	}
}
