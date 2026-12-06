package assets

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestOptionalScriptProbe(t *testing.T) {
	handler := DesktopOptionalScript(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) { t.Fatal("probe was forwarded") }))
	w := httptest.NewRecorder()
	handler.ServeHTTP(w, httptest.NewRequest(http.MethodHead, "/wails/custom.js", nil))
	if w.Code != http.StatusNoContent || w.Body.Len() != 0 || w.Header().Get("Content-Type") != "" || w.Header().Get("Cache-Control") != "no-store" {
		t.Fatalf("unexpected probe response: %v", w.Result())
	}
}

func TestOtherRequestsAreForwarded(t *testing.T) {
	handler := DesktopOptionalScript(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusTeapot)
		_, _ = w.Write([]byte(r.Method + " " + r.URL.Path))
	}))
	for _, req := range [][2]string{{"GET", "/wails/custom.js"}, {"POST", "/wails/runtime"}, {"HEAD", "/wails/runtime.js"}, {"GET", "/favicon.ico"}, {"HEAD", "/wails/custom.js/other"}} {
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, httptest.NewRequest(req[0], req[1], nil))
		if w.Code != http.StatusTeapot || w.Body.String() != req[0]+" "+req[1] {
			t.Fatalf("request not forwarded: %v", req)
		}
	}
}
