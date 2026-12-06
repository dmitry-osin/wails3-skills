package assets

import "net/http"

// DesktopOptionalScript answers only the pinned runtime's optional HEAD probe.
// GET and every other path retain Wails' normal routing and security checks.
func DesktopOptionalScript(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodHead && r.URL.Path == "/wails/custom.js" {
			w.Header().Set("Cache-Control", "no-store")
			w.WriteHeader(http.StatusNoContent)
			return
		}
		next.ServeHTTP(w, r)
	})
}
