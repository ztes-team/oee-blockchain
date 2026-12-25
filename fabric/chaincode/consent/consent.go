// Package main is the chaincode consent of study X23 (fabric/DESIGN.md, section 3): the payment
// contract of §§1.1 and 4.7 of the paper. The rule in force is the key RULE, the consent act in force
// the key CONSENT. A judged attempt, Pay, records its order and its outcome; it never writes the rule
// or the consent it used. Which of them it relied on is evidenced only by its read set: RULE always,
// CONSENT only under d2, the rule that requires consent.
package main

import (
	"encoding/json"
	"fmt"
	"strconv"

	"github.com/hyperledger/fabric-contract-api-go/v2/contractapi"
)

// GoverningMSP is the organization whose clients may change the rule (G, H).
const GoverningMSP = "Org2MSP"

// Limit is the largest amount that rule d2 admits.
const Limit = 50

// Consent is the contract.
type Consent struct {
	contractapi.Contract
}

// Order is the record of a judged attempt: the order and its outcome, not its ground.
type Order struct {
	Amount   int    `json:"amount"`
	To       string `json:"to"`
	Admitted bool   `json:"admitted"`
}

// InitLedger sets the initial state: rule d1, no consent, the balance.
func (c *Consent) InitLedger(ctx contractapi.TransactionContextInterface, balance int) error {
	if balance < 0 {
		return fmt.Errorf("the balance must not be negative")
	}
	stub := ctx.GetStub()
	if done, err := stub.GetState("RULE"); err != nil || done != nil {
		return fmt.Errorf("the ledger is already initialized")
	}
	if err := stub.PutState("RULE", []byte("d1")); err != nil {
		return err
	}
	if err := stub.PutState("CONSENT", []byte("none")); err != nil {
		return err
	}
	return stub.PutState("BAL", []byte(strconv.Itoa(balance)))
}

// Activate records a change of the rule (G activates d2, H activates d3). Only a client of the
// governing organization may change it. It reads nothing, so it depends on no earlier version.
func (c *Consent) Activate(ctx contractapi.TransactionContextInterface, rule string) error {
	msp, err := ctx.GetClientIdentity().GetMSPID()
	if err != nil {
		return err
	}
	if msp != GoverningMSP {
		return fmt.Errorf("only %s may change the rule, not %s", GoverningMSP, msp)
	}
	if rule != "d1" && rule != "d2" && rule != "d3" {
		return fmt.Errorf("unknown rule %q", rule)
	}
	return ctx.GetStub().PutState("RULE", []byte(rule))
}

// Grant records a consent act (A, or a renewal C).
func (c *Consent) Grant(ctx contractapi.TransactionContextInterface, act string) error {
	if act == "" || act == "none" {
		return fmt.Errorf("a consent act needs a name")
	}
	return ctx.GetStub().PutState("CONSENT", []byte(act))
}

// Revoke records the revocation of consent (B).
func (c *Consent) Revoke(ctx contractapi.TransactionContextInterface) error {
	return ctx.GetStub().PutState("CONSENT", []byte("none"))
}

// Pay is the judged attempt D. It reads the order key, RULE and BAL, and CONSENT only under d2.
// d1 admits an order with cover; d2 also requires a recorded consent act and an amount of at most
// Limit; d3 stops debits. A refused attempt is recorded with Admitted false and leaves BAL unchanged.
func (c *Consent) Pay(ctx contractapi.TransactionContextInterface, id string, amount int, to string) (*Order, error) {
	stub := ctx.GetStub()
	if id == "" || amount <= 0 || to == "" {
		return nil, fmt.Errorf("an order needs an id, a positive amount and a recipient")
	}
	key := "ORDER_" + id
	old, err := stub.GetState(key)
	if err != nil {
		return nil, err
	}
	if old != nil {
		return nil, fmt.Errorf("order %s is already judged", id)
	}
	rule, err := stub.GetState("RULE")
	if err != nil {
		return nil, err
	}
	raw, err := stub.GetState("BAL")
	if err != nil {
		return nil, err
	}
	balance, err := strconv.Atoi(string(raw))
	if err != nil {
		return nil, fmt.Errorf("the balance is not initialized")
	}
	admitted := false
	switch string(rule) {
	case "d1":
		admitted = balance >= amount
	case "d2":
		consent, err := stub.GetState("CONSENT")
		if err != nil {
			return nil, err
		}
		admitted = balance >= amount && amount <= Limit && consent != nil && string(consent) != "none"
	case "d3":
		admitted = false
	default:
		return nil, fmt.Errorf("the rule is not initialized")
	}
	order := &Order{Amount: amount, To: to, Admitted: admitted}
	record, err := json.Marshal(order)
	if err != nil {
		return nil, err
	}
	if err := stub.PutState(key, record); err != nil {
		return nil, err
	}
	if admitted {
		if err := stub.PutState("BAL", []byte(strconv.Itoa(balance-amount))); err != nil {
			return nil, err
		}
	}
	return order, nil
}

func main() {
	cc, err := contractapi.NewChaincode(&Consent{})
	if err != nil {
		panic(err)
	}
	if err := cc.Start(); err != nil {
		panic(err)
	}
}
