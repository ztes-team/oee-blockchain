package main

import (
	"encoding/json"
	"reflect"
	"testing"
)

const payer, governor = "Org1MSP", "Org2MSP"

func mustTx(t *testing.T, l *ledger, msp string, f func(*fakeCtx) error) *fakeStub {
	t.Helper()
	s, err := l.tx(msp, f)
	if err != nil {
		t.Fatal(err)
	}
	return s
}

func pay(c *Consent, id string, amount int, to string, out **Order) func(*fakeCtx) error {
	return func(x *fakeCtx) error {
		o, err := c.Pay(x, id, amount, to)
		*out = o
		return err
	}
}

func setup(t *testing.T, balance int) (*Consent, *ledger) {
	c, l := &Consent{}, newLedger()
	mustTx(t, l, payer, func(x *fakeCtx) error { return c.InitLedger(x, balance) })
	return c, l
}

// C1: the same order, two grounds (§1.1); prediction F1 at the level of the contract.
func TestC1SameOrderTwoGrounds(t *testing.T) {
	var o1, o2 *Order
	// (i) the change of rule before the order
	c, l1 := setup(t, 40)
	mustTx(t, l1, payer, func(x *fakeCtx) error { return c.Grant(x, "A") })
	mustTx(t, l1, governor, func(x *fakeCtx) error { return c.Activate(x, "d2") })
	s1 := mustTx(t, l1, payer, pay(c, "w1", 30, "c", &o1))
	// (ii) the change of rule after the order
	_, l2 := setup(t, 40)
	mustTx(t, l2, payer, func(x *fakeCtx) error { return c.Grant(x, "A") })
	s2 := mustTx(t, l2, payer, pay(c, "w1", 30, "c", &o2))
	mustTx(t, l2, governor, func(x *fakeCtx) error { return c.Activate(x, "d2") })

	if !o1.Admitted || !o2.Admitted {
		t.Fatal("both orders must be admitted")
	}
	if !reflect.DeepEqual(s1.writes, s2.writes) || string(s1.writes["BAL"]) != "10" {
		t.Fatalf("the write sets must be equal with BAL 10: %v %v", s1.writes, s2.writes)
	}
	if !s1.read("CONSENT") || s2.read("CONSENT") {
		t.Fatal("CONSENT is read under d2 and only under d2")
	}
}

func TestC1WithoutConsentAndAuthority(t *testing.T) {
	var o *Order
	c, l := setup(t, 40)
	mustTx(t, l, governor, func(x *fakeCtx) error { return c.Activate(x, "d2") })
	mustTx(t, l, payer, pay(c, "w1", 30, "c", &o))
	if o.Admitted {
		t.Fatal("d2 refuses an order without a recorded consent act")
	}
	if _, err := l.tx(payer, func(x *fakeCtx) error { return c.Activate(x, "d1") }); err == nil {
		t.Fatal("a client of the paying organization may not change the rule")
	}
	var big *Order
	mustTx(t, l, payer, func(x *fakeCtx) error { return c.Grant(x, "A") })
	mustTx(t, l, payer, pay(c, "w2", 60, "c", &big))
	if big.Admitted {
		t.Fatal("d2 refuses an amount above the limit")
	}
}

// C2: renewal of consent, orders aDc and acD; the payment reads the act in force.
func TestC2Renewal(t *testing.T) {
	for _, order := range []string{"aDc", "acD"} {
		c, l := setup(t, 40)
		mustTx(t, l, governor, func(x *fakeCtx) error { return c.Activate(x, "d2") })
		var o *Order
		var at *fakeStub
		for _, e := range order {
			switch e {
			case 'a':
				mustTx(t, l, payer, func(x *fakeCtx) error { return c.Grant(x, "a") })
			case 'c':
				mustTx(t, l, payer, func(x *fakeCtx) error { return c.Grant(x, "c") })
			case 'D':
				at = mustTx(t, l, payer, pay(c, "w1", 30, "c", &o))
			}
		}
		want := map[string]string{"aDc": "a", "acD": "c"}[order]
		if !o.Admitted || string(at.values["CONSENT"]) != want {
			t.Fatalf("%s: admitted %v, consent read %q, want %q", order, o.Admitted, at.values["CONSENT"], want)
		}
	}
}

// C3: the two orders of Table 13 under the rule of experiment 011.
func TestC3Table13(t *testing.T) {
	for order, want := range map[string][2]string{"ACGDH": {"d2", "C"}, "AGDCH": {"d2", "A"}} {
		c, l := setup(t, 40)
		var o *Order
		var at *fakeStub
		for _, e := range order {
			switch e {
			case 'A':
				mustTx(t, l, payer, func(x *fakeCtx) error { return c.Grant(x, "A") })
			case 'C':
				mustTx(t, l, payer, func(x *fakeCtx) error { return c.Grant(x, "C") })
			case 'G':
				mustTx(t, l, governor, func(x *fakeCtx) error { return c.Activate(x, "d2") })
			case 'H':
				mustTx(t, l, governor, func(x *fakeCtx) error { return c.Activate(x, "d3") })
			case 'D':
				at = mustTx(t, l, payer, pay(c, "w1", 30, "c", &o))
			}
		}
		got := [2]string{string(at.values["RULE"]), string(at.values["CONSENT"])}
		if !o.Admitted || got != want {
			t.Fatalf("%s: admitted %v, read %v, want %v", order, o.Admitted, got, want)
		}
		var rec Order
		if err := json.Unmarshal(l.state["ORDER_w1"], &rec); err != nil || rec != *o {
			t.Fatalf("%s: the record names the order and its outcome only: %s", order, l.state["ORDER_w1"])
		}
	}
}

func TestD3StopsDebits(t *testing.T) {
	var o *Order
	c, l := setup(t, 40)
	mustTx(t, l, governor, func(x *fakeCtx) error { return c.Activate(x, "d3") })
	s := mustTx(t, l, payer, pay(c, "w1", 30, "c", &o))
	if o.Admitted || s.read("CONSENT") {
		t.Fatal("d3 refuses and does not read the consent")
	}
	if _, err := l.tx(payer, pay(c, "w1", 10, "c", &o)); err == nil {
		t.Fatal("an order is judged once")
	}
}
