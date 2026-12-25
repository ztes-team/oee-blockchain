// Package main is the chaincode payment of study X23 (fabric/DESIGN.md, section 3): the system payment
// of ZTES Minimal (examples/payment). Three requests of 50 from a to b, a fraud check of each request,
// an authorized override of a failed check, and transfers. A transfer is admitted if the check of its
// request passed or an override is recorded. Like the criterion in ZTES, a transfer reads the whole
// streams of requests, checks, overrides and transfers. A refused attempt is recorded with Admitted
// false: the finite checks of §4.9 take the attempt D as observed.
package main

import (
	"encoding/json"
	"fmt"

	"github.com/hyperledger/fabric-contract-api-go/v2/contractapi"
)

// Requests are the requests of the system payment: the constant R of examples/payment.
var Requests = []Request{{1, "a", "b", 50}, {2, "a", "b", 50}, {3, "a", "b", 50}}

// Auth names who may override the failed check of a request: the constant AUTH of examples/payment.
var Auth = map[int]string{2: "supervisor-1"}

// Payment is the contract.
type Payment struct {
	contractapi.Contract
}

// Request is a payment request.
type Request struct {
	ID     int    `json:"id"`
	From   string `json:"from"`
	To     string `json:"to"`
	Amount int    `json:"amount"`
}

// Check is the result of the fraud check of a request.
type Check struct {
	ID     int  `json:"id"`
	Passed bool `json:"passed"`
}

// Override is an authorized override of a failed check.
type Override struct {
	ID int    `json:"id"`
	By string `json:"by"`
}

// Transfer is the record of a judged transfer: its payload and its outcome, not its ground.
type Transfer struct {
	ID       int    `json:"id"`
	From     string `json:"from"`
	To       string `json:"to"`
	Amount   int    `json:"amount"`
	Admitted bool   `json:"admitted"`
}

func key(prefix string, id int) string { return fmt.Sprintf("%s_%03d", prefix, id) }

// stream reads every value of a stream with a range query, which puts the range into the read set.
func stream(ctx contractapi.TransactionContextInterface, prefix string) ([][]byte, error) {
	it, err := ctx.GetStub().GetStateByRange(prefix+"_", prefix+"_~")
	if err != nil {
		return nil, err
	}
	defer it.Close()
	var out [][]byte
	for it.HasNext() {
		kv, err := it.Next()
		if err != nil {
			return nil, err
		}
		out = append(out, kv.Value)
	}
	return out, nil
}

func get(ctx contractapi.TransactionContextInterface, k string, v interface{}) (bool, error) {
	raw, err := ctx.GetStub().GetState(k)
	if err != nil || raw == nil {
		return false, err
	}
	return true, json.Unmarshal(raw, v)
}

func put(ctx contractapi.TransactionContextInterface, k string, v interface{}) error {
	raw, err := json.Marshal(v)
	if err != nil {
		return err
	}
	return ctx.GetStub().PutState(k, raw)
}

// Request records the next request of the list.
func (p *Payment) Request(ctx contractapi.TransactionContextInterface, id int) error {
	reqs, err := stream(ctx, "REQ")
	if err != nil {
		return err
	}
	if id != len(reqs)+1 || id > len(Requests) {
		return fmt.Errorf("the next request is %d, not %d", len(reqs)+1, id)
	}
	r := Requests[id-1]
	if r.Amount <= 0 || r.From == r.To {
		return fmt.Errorf("request %d is not a valid payment", id)
	}
	return put(ctx, key("REQ", id), r)
}

// Check records the fraud check of the next recorded request: passed unless an earlier identical
// request exists.
func (p *Payment) Check(ctx contractapi.TransactionContextInterface, id int) (*Check, error) {
	checks, err := stream(ctx, "CHK")
	if err != nil {
		return nil, err
	}
	if id != len(checks)+1 {
		return nil, fmt.Errorf("the next check is of request %d, not %d", len(checks)+1, id)
	}
	var r Request
	ok, err := get(ctx, key("REQ", id), &r)
	if err != nil || !ok {
		return nil, fmt.Errorf("request %d is not recorded", id)
	}
	reqs, err := stream(ctx, "REQ")
	if err != nil {
		return nil, err
	}
	passed := true
	for _, raw := range reqs {
		var e Request
		if err := json.Unmarshal(raw, &e); err != nil {
			return nil, err
		}
		if e.ID < id && e.From == r.From && e.To == r.To && e.Amount == r.Amount {
			passed = false
		}
	}
	c := Check{ID: id, Passed: passed}
	return &c, put(ctx, key("CHK", id), c)
}

// Override records an authorized override of a failed check.
func (p *Payment) Override(ctx contractapi.TransactionContextInterface, id int, by string) error {
	var c Check
	ok, err := get(ctx, key("CHK", id), &c)
	if err != nil || !ok {
		return fmt.Errorf("request %d is not checked", id)
	}
	if c.Passed {
		return fmt.Errorf("the check of request %d passed; nothing to override", id)
	}
	if Auth[id] == "" || Auth[id] != by {
		return fmt.Errorf("%s may not override the check of request %d", by, id)
	}
	var o Override
	if done, err := get(ctx, key("OVR", id), &o); err != nil || done {
		return fmt.Errorf("request %d is already overridden", id)
	}
	return put(ctx, key("OVR", id), Override{ID: id, By: by})
}

// Transfer is the judged attempt: the transfer of the next request, once its check is recorded. It is
// admitted if the check passed or an override is recorded. A refused transfer may be judged again, as
// the agenda of ZTES evaluates transfer again after an override; the earlier refusal stays in the
// ledger as a valid transaction.
func (p *Payment) Transfer(ctx contractapi.TransactionContextInterface, id int) (*Transfer, error) {
	reqs, err := stream(ctx, "REQ")
	if err != nil {
		return nil, err
	}
	checks, err := stream(ctx, "CHK")
	if err != nil {
		return nil, err
	}
	overrides, err := stream(ctx, "OVR")
	if err != nil {
		return nil, err
	}
	transfers, err := stream(ctx, "TRF")
	if err != nil {
		return nil, err
	}
	admittedBefore := 0
	for _, raw := range transfers {
		var t Transfer
		if err := json.Unmarshal(raw, &t); err != nil {
			return nil, err
		}
		if t.Admitted {
			admittedBefore++
			if t.ID == id {
				return nil, fmt.Errorf("transfer %d is already admitted", id)
			}
		}
	}
	if id != admittedBefore+1 {
		return nil, fmt.Errorf("the next transfer is %d, not %d", admittedBefore+1, id)
	}
	var r *Request
	for _, raw := range reqs {
		var e Request
		if err := json.Unmarshal(raw, &e); err != nil {
			return nil, err
		}
		if e.ID == id {
			r = &e
		}
	}
	var c *Check
	for _, raw := range checks {
		var e Check
		if err := json.Unmarshal(raw, &e); err != nil {
			return nil, err
		}
		if e.ID == id {
			c = &e
		}
	}
	if r == nil || c == nil {
		return nil, fmt.Errorf("request %d and its check must be recorded first", id)
	}
	overridden := false
	for _, raw := range overrides {
		var e Override
		if err := json.Unmarshal(raw, &e); err != nil {
			return nil, err
		}
		if e.ID == id {
			overridden = true
		}
	}
	t := Transfer{ID: id, From: r.From, To: r.To, Amount: r.Amount, Admitted: c.Passed || overridden}
	return &t, put(ctx, key("TRF", id), t)
}

func main() {
	cc, err := contractapi.NewChaincode(&Payment{})
	if err != nil {
		panic(err)
	}
	if err := cc.Start(); err != nil {
		panic(err)
	}
}
