package desktopconfig

import "testing"

func TestTrayEnabled(t *testing.T) {
	cases := []struct {
		os, setting string
		want        bool
	}{
		{"windows", "", true}, {"windows", "0", false}, {"windows", "1", true},
		{"linux", "", false}, {"linux", "1", true}, {"linux", "0", false},
		{"darwin", "", false}, {"darwin", "1", true}, {"darwin", "0", false},
		{"windows", "invalid", false},
	}
	for _, tc := range cases {
		t.Run(tc.os+"/"+tc.setting, func(t *testing.T) {
			if got := TrayEnabled(tc.os, tc.setting); got != tc.want {
				t.Fatalf("TrayEnabled(%q, %q) = %v; want %v", tc.os, tc.setting, got, tc.want)
			}
		})
	}
}

func TestShortcutMessage(t *testing.T) {
	for _, tc := range []struct{ os, want string }{
		{"windows", "Shortcut requested: Ctrl+Shift+F9. Press to verify."},
		{"linux", "Shortcut requested: Ctrl+Shift+F9. Press to verify."},
		{"darwin", "Shortcut requested: Cmd+Shift+F9. Press to verify."},
	} {
		if got := ShortcutMessage(tc.os); got != tc.want {
			t.Errorf("ShortcutMessage(%q) = %q; want %q", tc.os, got, tc.want)
		}
	}
}
