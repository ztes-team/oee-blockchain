package main

import (
	"fmt"
	"strings"
	"testing"
)

const client = "Org1MSP"

// run executes one order of events of the second transfer (R1-R3 requests, F1-F3 checks, O the
// override of request 2, T the first transfer, D the judged second transfer) and returns the record of D.
func run(t *testing.T, order string) *Transfer {
	t.Helper()
	p, l := &Payment{}, newLedger()
	var d *Transfer
	for _, e := range strings.Fields(order) {
		var err error
		switch {
		case e[0] == 'R':
			_, err = l.tx(client, func(x *fakeCtx) error { return p.Request(x, int(e[1]-'0')) })
		case e[0] == 'F':
			_, err = l.tx(client, func(x *fakeCtx) error { _, e2 := p.Check(x, int(e[1]-'0')); return e2 })
		case e == "O":
			_, err = l.tx(client, func(x *fakeCtx) error { return p.Override(x, 2, "supervisor-1") })
		case e == "T":
			_, err = l.tx(client, func(x *fakeCtx) error {
				r, e2 := p.Transfer(x, 1)
				if e2 == nil && !r.Admitted {
					t.Fatalf("%s: the first transfer must be admitted", order)
				}
				return e2
			})
		case e == "D":
			_, err = l.tx(client, func(x *fakeCtx) error { r, e2 := p.Transfer(x, 2); d = r; return e2 })
		}
		if err != nil {
			t.Fatalf("%s: %s: %v", order, e, err)
		}
	}
	return d
}

// C4: one order for each of the six cuts of Table 15 (the first of each cut in payment_168.csv).
func TestC4SixCuts(t *testing.T) {
	cases := map[string]bool{
		"R1 R2 F1 F2 T D R3 F3 O": false,
		"R1 R2 F1 F2 O T D R3 F3": true,
		"R1 R2 R3 F1 F2 T D F3 O": false,
		"R1 R2 R3 F1 F2 F3 T D O": false,
		"R1 R2 R3 F1 F2 O T D F3": true,
		"R1 R2 R3 F1 F2 F3 O T D": true,
	}
	for order, admitted := range cases {
		d := run(t, order)
		if d == nil || d.Admitted != admitted {
			t.Fatalf("%s: the second transfer must be admitted=%v, got %+v", order, admitted, d)
		}
		if d.From != "a" || d.To != "b" || d.Amount != 50 {
			t.Fatalf("%s: the payload is the request: %+v", order, d)
		}
	}
}

func TestPaymentRules(t *testing.T) {
	p, l := &Payment{}, newLedger()
	if _, err := l.tx(client, func(x *fakeCtx) error { return p.Request(x, 2) }); err == nil {
		t.Fatal("requests come in order")
	}
	for _, id := range []int{1, 2} {
		id := id
		if _, err := l.tx(client, func(x *fakeCtx) error { return p.Request(x, id) }); err != nil {
			t.Fatal(err)
		}
	}
	var c1, c2 *Check
	l.tx(client, func(x *fakeCtx) error { var e error; c1, e = p.Check(x, 1); return e })
	l.tx(client, func(x *fakeCtx) error { var e error; c2, e = p.Check(x, 2); return e })
	if !c1.Passed || c2.Passed {
		t.Fatal("the check of a repeated identical request fails")
	}
	if _, err := l.tx(client, func(x *fakeCtx) error { return p.Override(x, 2, "someone") }); err == nil {
		t.Fatal("only the authorized supervisor may override")
	}
	if _, err := l.tx(client, func(x *fakeCtx) error { _, e := p.Transfer(x, 2); return e }); err == nil {
		t.Fatal("transfers come in order")
	}
}

// The whole run of examples/payment (DESIGN.md, section 6 there): transfer 2 is first refused and,
// after the override, admitted; transfer 3 is refused.
func TestWholeRun(t *testing.T) {
	p, l := &Payment{}, newLedger()
	step := func(f func(*fakeCtx) error) {
		t.Helper()
		if _, err := l.tx(client, f); err != nil {
			t.Fatal(err)
		}
	}
	var got []bool
	transfer := func(id int) func(*fakeCtx) error {
		return func(x *fakeCtx) error {
			r, err := p.Transfer(x, id)
			if err == nil {
				got = append(got, r.Admitted)
			}
			return err
		}
	}
	var checks []bool
	for id := 1; id <= 3; id++ {
		id := id
		step(func(x *fakeCtx) error { return p.Request(x, id) })
	}
	for id := 1; id <= 3; id++ {
		id := id
		step(func(x *fakeCtx) error {
			c, err := p.Check(x, id)
			if err == nil {
				checks = append(checks, c.Passed)
			}
			return err
		})
	}
	step(transfer(1))
	step(transfer(2))
	step(func(x *fakeCtx) error { return p.Override(x, 2, "supervisor-1") })
	step(transfer(2))
	step(transfer(3))
	if fmt.Sprint(checks) != "[true false false]" || fmt.Sprint(got) != "[true false true false]" {
		t.Fatalf("checks %v, transfers %v", checks, got)
	}
	if _, err := l.tx(client, func(x *fakeCtx) error { return p.Override(x, 3, "supervisor-1") }); err == nil {
		t.Fatal("request 3 has no entry in AUTH")
	}
}
