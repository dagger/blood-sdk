package bench_go

import (
	"context"
	"fmt"

	"dagger.io/dagger/core"
)

type BenchGo struct {
	Count int
}

func (m *BenchGo) Tick(by int) *BenchGo { return &BenchGo{Count: m.Count + by} }

// n API calls, one after the other.
func (m *BenchGo) Calls(ctx context.Context, n int, salt string) (int, error) {
	total := m.Count
	for i := 0; i < n; i++ {
		s, err := core.NewDirectory().WithNewFile("f", fmt.Sprintf("%s EDIT %d", salt, i)).File("f").Contents(ctx)
		if err != nil {
			return 0, err
		}
		total += len(s)
	}
	return total, nil
}

// One API call with n objects as arguments.
func (m *BenchGo) Fan(ctx context.Context, n int, salt string) (int, error) {
	d := core.NewDirectory()
	for i := 0; i < n; i++ {
		d = d.WithDirectory(fmt.Sprintf("d%d", i), core.NewDirectory().WithNewFile("f", fmt.Sprintf("%s %d", salt, i)))
	}
	e, err := d.Entries(ctx)
	return m.Count + len(e), err
}
