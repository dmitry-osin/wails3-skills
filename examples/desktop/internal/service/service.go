package service

import (
	"context"
	"errors"
	"strings"
	"sync"
	"time"
)

type Progress struct {
	JobID     string `json:"jobId"`
	Completed int    `json:"completed"`
	Total     int    `json:"total"`
}

type DemoService struct {
	emit   func(Progress)
	mu     sync.Mutex
	active map[string]struct{}
}

func New(emit func(Progress)) *DemoService {
	return &DemoService{emit: emit, active: make(map[string]struct{})}
}

func (*DemoService) Greet(name string) (string, error) {
	name = strings.TrimSpace(name)
	if name == "" || len(name) > 256 {
		return "", errors.New("name must contain 1–256 bytes")
	}
	return "Hello, " + name, nil
}

// Work returns the completed step count. A partial count with nil error means
// cooperative cancellation; validation, deadlines and other failures remain errors.
func (s *DemoService) Work(ctx context.Context, jobID string, steps int) (int, error) {
	if len(jobID) == 0 || len(jobID) > 80 || steps < 1 || steps > 100 {
		return 0, errors.New("invalid job parameters")
	}
	if !s.acquire(jobID) {
		return 0, errors.New("job already active or capacity exceeded")
	}
	defer s.release(jobID)
	for i := 1; i <= steps; i++ {
		if err := wait(ctx); err != nil {
			if errors.Is(err, context.Canceled) {
				return i - 1, nil
			}
			return i - 1, err
		}
		if s.emit != nil {
			s.emit(Progress{JobID: jobID, Completed: i, Total: steps})
		}
	}
	return steps, nil
}

func (s *DemoService) acquire(id string) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, ok := s.active[id]; ok || len(s.active) >= 4 {
		return false
	}
	s.active[id] = struct{}{}
	return true
}

func (s *DemoService) release(id string) {
	s.mu.Lock()
	defer s.mu.Unlock()
	delete(s.active, id)
}

func wait(ctx context.Context) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	timer := time.NewTimer(80 * time.Millisecond)
	defer timer.Stop()
	select {
	case <-ctx.Done():
		return ctx.Err()
	case <-timer.C:
		return ctx.Err()
	}
}
