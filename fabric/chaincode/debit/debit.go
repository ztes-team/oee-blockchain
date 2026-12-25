// Package main is the chaincode debit of study X23 (fabric/DESIGN.md, section 3): the system
// systems/debit-rule-change of this repository (§4.8 of the paper, Table 14). Account a is credited
// by authorized credits; debits need a free number, cover and the owner's signature under rule d1,
// and also an amount of at most 50 and the recipient's signature under d2; the governing
// organization changes d1 to d2; a refusal for lack of cover is reported. A refused debit returns an
// error at endorsement and leaves no transaction, as a refusal leaves no event in ZTES.
package main

import (
	"encoding/json"
	"fmt"
	"strconv"

	"github.com/hyperledger/fabric-contract-api-go/v2/contractapi"
)

// GoverningMSP is the organization whose clients may change the rule.
const GoverningMSP = "Org2MSP"

// Limit is the largest amount that rule d2 admits.
const Limit = 50

// AuthorizedCredit is one entry of the list of authorized credits, with the number of recorded
// reports after which it may be made: the constant CR of systems/debit-rule-change.
type AuthorizedCredit struct {
	To           string
	Amount       int
	By           string
	AfterReports int
}

// Credits is the list of authorized credits of account a.
var Credits = []AuthorizedCredit{{"a", 100, "authority", 0}, {"a", 50, "S", 1}}

// Debit is the contract.
type Debit struct {
	contractapi.Contract
}

// Credit is a recorded credit of account a.
type Credit struct {
	To     string `json:"to"`
	Amount int    `json:"amount"`
	By     string `json:"by"`
}

// Order is a recorded debit of account a: the order, not the rule that judged it.
type Order struct {
	No           int    `json:"no"`
	Amount       int    `json:"amount"`
	To           string `json:"to"`
	SigOwner     bool   `json:"sig_owner"`
	SigRecipient bool   `json:"sig_recipient"`
}

// Report is the report of a refusal for lack of cover, naming the order and the prefix it fails on
// by the numbers of credits and debits recorded.
type Report struct {
	No      int    `json:"no"`
	Amount  int    `json:"amount"`
	To      string `json:"to"`
	Credits int    `json:"credits"`
	Debits  int    `json:"debits"`
	Reason  string `json:"reason"`
}

func count(ctx contractapi.TransactionContextInterface, prefix string) (int, [][]byte, error) {
	it, err := ctx.GetStub().GetStateByRange(prefix+"_", prefix+"_~")
	if err != nil {
		return 0, nil, err
	}
	defer it.Close()
	var vals [][]byte
	for it.HasNext() {
		kv, err := it.Next()
		if err != nil {
			return 0, nil, err
		}
		vals = append(vals, kv.Value)
	}
	return len(vals), vals, nil
}

func balance(ctx contractapi.TransactionContextInterface) (int, error) {
	raw, err := ctx.GetStub().GetState("BAL")
	if err != nil {
		return 0, err
	}
	if raw == nil {
		return 0, fmt.Errorf("the account is not initialized")
	}
	return strconv.Atoi(string(raw))
}

func put(ctx contractapi.TransactionContextInterface, k string, v interface{}) error {
	raw, err := json.Marshal(v)
	if err != nil {
		return err
	}
	return ctx.GetStub().PutState(k, raw)
}

// InitLedger sets rule d1 (e1 of Table 14) and a balance of 0.
func (d *Debit) InitLedger(ctx contractapi.TransactionContextInterface) error {
	if done, err := ctx.GetStub().GetState("RULE"); err != nil || done != nil {
		return fmt.Errorf("the ledger is already initialized")
	}
	if err := ctx.GetStub().PutState("RULE", []byte("d1")); err != nil {
		return err
	}
	return ctx.GetStub().PutState("BAL", []byte("0"))
}

// Activate changes the rule from d1 to d2, once, by a client of the governing organization.
func (d *Debit) Activate(ctx contractapi.TransactionContextInterface, rule string) error {
	msp, err := ctx.GetClientIdentity().GetMSPID()
	if err != nil {
		return err
	}
	if msp != GoverningMSP {
		return fmt.Errorf("only %s may change the rule, not %s", GoverningMSP, msp)
	}
	current, err := ctx.GetStub().GetState("RULE")
	if err != nil {
		return err
	}
	if string(current) != "d1" || rule != "d2" {
		return fmt.Errorf("the only change is d1 to d2, once")
	}
	return ctx.GetStub().PutState("RULE", []byte("d2"))
}

// Credit records the next authorized credit, once its trigger is in the ledger.
func (d *Debit) Credit(ctx contractapi.TransactionContextInterface, to string, amount int, by string) error {
	k, _, err := count(ctx, "CRD")
	if err != nil {
		return err
	}
	reports, _, err := count(ctx, "REP")
	if err != nil {
		return err
	}
	if k >= len(Credits) {
		return fmt.Errorf("no authorized credit is left")
	}
	c := Credits[k]
	if c.To != to || c.Amount != amount || c.By != by || reports < c.AfterReports {
		return fmt.Errorf("credit %s %d by %s is not the next authorized credit", to, amount, by)
	}
	bal, err := balance(ctx)
	if err != nil {
		return err
	}
	if err := put(ctx, fmt.Sprintf("CRD_%03d", k+1), Credit{To: to, Amount: amount, By: by}); err != nil {
		return err
	}
	return ctx.GetStub().PutState("BAL", []byte(strconv.Itoa(bal+amount)))
}

// Debit judges an order under the rule in force. A refused order returns an error and leaves no
// transaction; an admitted one takes the key of its number and changes the balance.
func (d *Debit) Debit(ctx contractapi.TransactionContextInterface, no int, amount int, to string, sigOwner bool, sigRecipient bool) (*Order, error) {
	stub := ctx.GetStub()
	rule, err := stub.GetState("RULE")
	if err != nil {
		return nil, err
	}
	bal, err := balance(ctx)
	if err != nil {
		return nil, err
	}
	taken, err := stub.GetState(fmt.Sprintf("KEY_%03d", no))
	if err != nil {
		return nil, err
	}
	switch {
	case amount <= 0:
		return nil, fmt.Errorf("refused: the amount must be positive")
	case taken != nil:
		return nil, fmt.Errorf("refused: number %d is taken", no)
	case bal < amount:
		return nil, fmt.Errorf("refused: no cover for %d (balance %d)", amount, bal)
	case !sigOwner:
		return nil, fmt.Errorf("refused: the owner's signature is missing")
	}
	switch string(rule) {
	case "d1":
	case "d2":
		if amount > Limit {
			return nil, fmt.Errorf("refused: %d is above the limit of %d", amount, Limit)
		}
		if !sigRecipient {
			return nil, fmt.Errorf("refused: the recipient's signature is required")
		}
	default:
		return nil, fmt.Errorf("the rule is not initialized")
	}
	n, _, err := count(ctx, "DEB")
	if err != nil {
		return nil, err
	}
	o := Order{No: no, Amount: amount, To: to, SigOwner: sigOwner, SigRecipient: sigRecipient}
	if err := put(ctx, fmt.Sprintf("DEB_%03d", n+1), o); err != nil {
		return nil, err
	}
	if err := stub.PutState(fmt.Sprintf("KEY_%03d", no), []byte("taken")); err != nil {
		return nil, err
	}
	return &o, stub.PutState("BAL", []byte(strconv.Itoa(bal-amount)))
}

// Report records a refusal for lack of cover on the present prefix, once per order.
func (d *Debit) Report(ctx contractapi.TransactionContextInterface, no int, amount int, to string, credits int, debits int, reason string) error {
	stub := ctx.GetStub()
	nc, _, err := count(ctx, "CRD")
	if err != nil {
		return err
	}
	nd, _, err := count(ctx, "DEB")
	if err != nil {
		return err
	}
	nr, reports, err := count(ctx, "REP")
	if err != nil {
		return err
	}
	bal, err := balance(ctx)
	if err != nil {
		return err
	}
	taken, err := stub.GetState(fmt.Sprintf("KEY_%03d", no))
	if err != nil {
		return err
	}
	for _, raw := range reports {
		var r Report
		if err := json.Unmarshal(raw, &r); err != nil {
			return err
		}
		if r.No == no && r.Amount == amount && r.To == to {
			return fmt.Errorf("order %d is already reported", no)
		}
	}
	switch {
	case reason != "cover":
		return fmt.Errorf("only a refusal for lack of cover is reported")
	case credits != nc || debits != nd:
		return fmt.Errorf("the report must name the present prefix (%d credits, %d debits)", nc, nd)
	case taken != nil:
		return fmt.Errorf("number %d is taken; the order is not refused for lack of cover", no)
	case bal >= amount:
		return fmt.Errorf("the balance %d covers %d", bal, amount)
	}
	return put(ctx, fmt.Sprintf("REP_%03d", nr+1), Report{No: no, Amount: amount, To: to, Credits: credits, Debits: debits, Reason: reason})
}

func main() {
	cc, err := contractapi.NewChaincode(&Debit{})
	if err != nil {
		panic(err)
	}
	if err := cc.Start(); err != nil {
		panic(err)
	}
}
