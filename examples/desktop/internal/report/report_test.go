package report

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestReport(t *testing.T) {
	for _, tc := range []struct {
		method string
		status int
	}{{http.MethodGet, 200}, {http.MethodPost, 405}} {
		t.Run(tc.method, func(t *testing.T) {
			w := httptest.NewRecorder()
			(&Handler{}).ServeHTTP(w, httptest.NewRequest(tc.method, "/api/report", nil))
			if w.Code != tc.status {
				t.Fatalf("status %d", w.Code)
			}
			if tc.status == 200 {
				var result map[string]string
				if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil || result["status"] != "demo" {
					t.Fatal("invalid JSON")
				}
			}
		})
	}
}
