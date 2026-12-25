package main

import (
	"strconv"
	"strings"
	"testing"
)

const payer, governor = "Org1MSP", "Org2MSP"

func bal(l *ledger) int { n, _ := strconv.Atoi(string(l.state["BAL"])); return n }

// C6: the trace of Table 14 (§4.8): seven committed transactions, two refusals at endorsement.
func TestC6Table14(t *testing.T) {
	d, l := &Debit{}, newLedger()
	ok := func(msp string, f func(*fakeCtx) error, balance int) {
		t.Helper()
		if _, err := l.tx(msp, f); err != nil {
			t.Fatal(err)
		}
		if bal(l) != balance {
			t.Fatalf("balance %d, want %d", bal(l), balance)
		}
	}
	refused := func(f func(*fakeCtx) error, reason string) {
		t.Helper()
		before := len(l.state)
		_, err := l.tx(payer, f)
		if err == nil || !strings.Contains(err.Error(), reason) || len(l.state) != before {
			t.Fatalf("want a refusal (%s) with nothing written, got %v", reason, err)
		}
	}
	debit := func(no, amount int, to string) func(*fakeCtx) error {
		return func(x *fakeCtx) error { _, e := d.Debit(x, no, amount, to, true, true); return e }
	}
	ok(payer, func(x *fakeCtx) error { return d.InitLedger(x) }, 0)                      // e1
	ok(payer, func(x *fakeCtx) error { return d.Credit(x, "a", 100, "authority") }, 100) // e3
	ok(payer, debit(1, 60, "b"), 40)                                                     // e4
	refused(debit(1, 30, "c"), "taken")                                                  // —
	if _, err := l.tx(payer, func(x *fakeCtx) error { return d.Activate(x, "d2") }); err == nil {
		t.Fatal("only the governing organization may change the rule")
	}
	ok(governor, func(x *fakeCtx) error { return d.Activate(x, "d2") }, 40)                 // e5
	ok(payer, debit(2, 30, "c"), 10)                                                        // e6
	refused(debit(3, 20, "b"), "no cover")                                                  // —
	ok(payer, func(x *fakeCtx) error { return d.Report(x, 3, 20, "b", 1, 2, "cover") }, 10) // e7
	ok(payer, func(x *fakeCtx) error { return d.Credit(x, "a", 50, "S") }, 60)              // e8
	ok(payer, debit(3, 20, "b"), 40)                                                        // e9
	if _, err := l.tx(payer, func(x *fakeCtx) error { return d.Report(x, 3, 20, "b", 2, 3, "cover") }); err == nil {
		t.Fatal("number 3 is taken; no report")
	}
	if string(l.state["RULE"]) != "d2" {
		t.Fatal("d2 is in force at the end")
	}
}

// The checks of the cause (§4.8): both rules judged on the same inputs.
func TestChecksOfTheCause(t *testing.T) {
	judge := func(rule string, debits [][2]int, no, amount int, recipient bool) bool {
		d, l := &Debit{}, newLedger()
		l.tx(payer, func(x *fakeCtx) error { return d.InitLedger(x) })
		l.tx(payer, func(x *fakeCtx) error { return d.Credit(x, "a", 100, "authority") })
		for _, o := range debits {
			o := o
			l.tx(payer, func(x *fakeCtx) error { _, e := d.Debit(x, o[0], o[1], "b", true, true); return e })
		}
		if rule == "d2" {
			l.tx(governor, func(x *fakeCtx) error { return d.Activate(x, "d2") })
		}
		_, err := l.tx(payer, func(x *fakeCtx) error { _, e := d.Debit(x, no, amount, "c", true, recipient); return e })
		return err == nil
	}
	if !judge("d1", nil, 1, 60, true) || judge("d2", nil, 1, 60, true) || !judge("d2", nil, 1, 50, true) {
		t.Fatal("d1 admits 60; d2 refuses it only for the limit of 50")
	}
	e4 := [][2]int{{1, 60}}
	if !judge("d1", e4, 2, 30, true) || !judge("d2", e4, 2, 30, true) {
		t.Fatal("both rules admit e6")
	}
	if !judge("d1", e4, 2, 30, false) || judge("d2", e4, 2, 30, false) {
		t.Fatal("without the recipient's signature the rules differ")
	}
}
