// Command x23client executes one run of a case of study X23 (fabric/DESIGN.md) on a Fabric network
// through the Fabric Gateway, records what happened to every step, and fetches the blocks of the
// run's channel from a peer, so that fabric/verify.py can check them without Fabric.
//
//	x23client -profile connection.json -channel x23-c1-i -run run.json -out ledgers/C1/i
//
// The run file names the chaincode and its steps in order. A step is submitted and its commit is
// awaited, unless its mode says otherwise:
//
//	submit (default)  endorse, submit and wait for the commit status
//	endorse           endorse only and hold the endorsed transaction under the name in "hold"
//	submit-held       submit the transaction held under "hold" and wait for its commit status
//	together          endorse every step of "steps", then submit them in order without waiting, then
//	                  wait for all commit statuses (to put them into one block)
//
// A step whose endorsement fails is recorded with its error; it fails the run only if "expect" is
// not "refused". The output directory receives transactions.json and blocks/<n>.block, the raw
// blocks 0 to the last block of the run as delivered by the peer, with their validation codes.
package main

import (
	"context"
	"crypto/x509"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"log"
	"os"
	"path/filepath"
	"strings"
	"time"

	"github.com/hyperledger/fabric-gateway/pkg/client"
	"github.com/hyperledger/fabric-gateway/pkg/identity"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials"
	"google.golang.org/protobuf/proto"
)

// Org is how a client of one organization reaches its gateway peer.
type Org struct {
	MSPID   string `json:"mspid"`
	Peer    string `json:"peer"`
	Host    string `json:"host"`
	TLSCA   string `json:"tlsca"`
	Cert    string `json:"cert"`
	KeyDir  string `json:"keydir"`
	CertDir string `json:"certdir"`
}

// Profile lists the organizations of the network.
type Profile struct {
	Orgs map[string]Org `json:"orgs"`
}

// Step is one transaction of a run.
type Step struct {
	Label  string   `json:"label"`
	Org    string   `json:"org"`
	Fn     string   `json:"fn"`
	Args   []string `json:"args"`
	Mode   string   `json:"mode,omitempty"`
	Hold   string   `json:"hold,omitempty"`
	Expect string   `json:"expect,omitempty"`
	Steps  []Step   `json:"steps,omitempty"`
}

// Run is the order of transactions of one run of a case.
type Run struct {
	Chaincode string `json:"chaincode"`
	Steps     []Step `json:"steps"`
}

// Outcome is what happened to one step.
type Outcome struct {
	Label     string   `json:"label"`
	Org       string   `json:"org"`
	Fn        string   `json:"fn"`
	Args      []string `json:"args"`
	Mode      string   `json:"mode"`
	Endorsed  bool     `json:"endorsed"`
	Error     string   `json:"error,omitempty"`
	TxID      string   `json:"tx_id,omitempty"`
	Result    string   `json:"result,omitempty"`
	Submitted bool     `json:"submitted"`
	Code      string   `json:"code,omitempty"`
	Valid     bool     `json:"valid"`
	Block     *uint64  `json:"block,omitempty"`
}

type session struct {
	gateways map[string]*client.Gateway
	contract map[string]*client.Contract
	network  *client.Network
	held     map[string]*client.Transaction
	heldOut  map[string]*Outcome
	out      []*Outcome
	last     uint64
}

func readFirst(dir string) ([]byte, error) {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return nil, err
	}
	for _, e := range entries {
		if !e.IsDir() {
			return os.ReadFile(filepath.Join(dir, e.Name()))
		}
	}
	return nil, fmt.Errorf("no file in %s", dir)
}

func connect(o Org, channel, chaincode string) (*client.Gateway, *client.Network, *client.Contract, error) {
	caPEM, err := os.ReadFile(o.TLSCA)
	if err != nil {
		return nil, nil, nil, err
	}
	ca, err := identity.CertificateFromPEM(caPEM)
	if err != nil {
		return nil, nil, nil, err
	}
	pool := x509.NewCertPool()
	pool.AddCert(ca)
	conn, err := grpc.NewClient(o.Peer, grpc.WithTransportCredentials(credentials.NewClientTLSFromCert(pool, o.Host)))
	if err != nil {
		return nil, nil, nil, err
	}
	var certPEM []byte
	if o.Cert != "" {
		certPEM, err = os.ReadFile(o.Cert)
	} else {
		certPEM, err = readFirst(o.CertDir)
	}
	if err != nil {
		return nil, nil, nil, err
	}
	cert, err := identity.CertificateFromPEM(certPEM)
	if err != nil {
		return nil, nil, nil, err
	}
	id, err := identity.NewX509Identity(o.MSPID, cert)
	if err != nil {
		return nil, nil, nil, err
	}
	keyPEM, err := readFirst(o.KeyDir)
	if err != nil {
		return nil, nil, nil, err
	}
	key, err := identity.PrivateKeyFromPEM(keyPEM)
	if err != nil {
		return nil, nil, nil, err
	}
	sign, err := identity.NewPrivateKeySign(key)
	if err != nil {
		return nil, nil, nil, err
	}
	gw, err := client.Connect(id, client.WithSign(sign), client.WithClientConnection(conn),
		client.WithEvaluateTimeout(30*time.Second), client.WithEndorseTimeout(60*time.Second),
		client.WithSubmitTimeout(30*time.Second), client.WithCommitStatusTimeout(2*time.Minute))
	if err != nil {
		return nil, nil, nil, err
	}
	network := gw.GetNetwork(channel)
	return gw, network, network.GetContract(chaincode), nil
}

func (s *session) record(st Step, mode string) *Outcome {
	o := &Outcome{Label: st.Label, Org: st.Org, Fn: st.Fn, Args: st.Args, Mode: mode}
	if o.Args == nil {
		o.Args = []string{}
	}
	s.out = append(s.out, o)
	return o
}

func (s *session) endorse(st Step, o *Outcome) (*client.Transaction, error) {
	c, ok := s.contract[st.Org]
	if !ok {
		return nil, fmt.Errorf("step %s: unknown organization %q", st.Label, st.Org)
	}
	p, err := c.NewProposal(st.Fn, client.WithArguments(st.Args...))
	if err != nil {
		return nil, err
	}
	o.TxID = p.TransactionID()
	tx, err := p.Endorse()
	if err != nil {
		o.Error = strings.TrimSpace(err.Error())
		var e *client.EndorseError
		if errors.As(err, &e) {
			for _, d := range e.Details() {
				o.Error += " | " + d.String()
			}
		}
		if st.Expect == "refused" {
			return nil, nil
		}
		return nil, fmt.Errorf("step %s (%s): endorsement failed: %s", st.Label, st.Fn, o.Error)
	}
	if st.Expect == "refused" {
		return nil, fmt.Errorf("step %s (%s): expected a refusal, but it was endorsed", st.Label, st.Fn)
	}
	o.Endorsed = true
	o.Result = string(tx.Result())
	return tx, nil
}

func (s *session) status(commit *client.Commit, o *Outcome) error {
	st, err := commit.Status()
	if err != nil {
		return err
	}
	o.Code = st.Code.String()
	o.Valid = st.Successful
	b := st.BlockNumber
	o.Block = &b
	if b > s.last {
		s.last = b
	}
	return nil
}

func (s *session) step(st Step) error {
	mode := st.Mode
	if mode == "" {
		mode = "submit"
	}
	switch mode {
	case "submit":
		o := s.record(st, mode)
		tx, err := s.endorse(st, o)
		if err != nil || tx == nil {
			return err
		}
		commit, err := tx.Submit()
		if err != nil {
			return fmt.Errorf("step %s: submit: %w", st.Label, err)
		}
		o.Submitted = true
		return s.status(commit, o)
	case "endorse":
		o := s.record(st, mode)
		tx, err := s.endorse(st, o)
		if err != nil || tx == nil {
			return err
		}
		s.held[st.Hold] = tx
		s.heldOut[st.Hold] = o
		return nil
	case "submit-held":
		tx, ok := s.held[st.Hold]
		if !ok {
			return fmt.Errorf("step %s: nothing is held under %q", st.Label, st.Hold)
		}
		o := s.heldOut[st.Hold]
		o.Mode = "endorse, submitted later"
		commit, err := tx.Submit()
		if err != nil {
			return fmt.Errorf("step %s: submit: %w", st.Label, err)
		}
		o.Submitted = true
		return s.status(commit, o)
	case "together":
		var txs []*client.Transaction
		var outs []*Outcome
		for _, sub := range st.Steps {
			o := s.record(sub, "together")
			tx, err := s.endorse(sub, o)
			if err != nil {
				return err
			}
			if tx == nil {
				return fmt.Errorf("step %s: a step submitted together was refused", sub.Label)
			}
			txs, outs = append(txs, tx), append(outs, o)
		}
		var commits []*client.Commit
		for i, tx := range txs {
			commit, err := tx.Submit()
			if err != nil {
				return fmt.Errorf("step %s: submit: %w", outs[i].Label, err)
			}
			outs[i].Submitted = true
			commits = append(commits, commit)
		}
		for i, commit := range commits {
			if err := s.status(commit, outs[i]); err != nil {
				return err
			}
		}
		return nil
	}
	return fmt.Errorf("step %s: unknown mode %q", st.Label, mode)
}

func (s *session) fetch(dir string) error {
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	blocks, err := s.network.BlockEvents(ctx, client.WithStartBlock(0))
	if err != nil {
		return err
	}
	for b := range blocks {
		raw, err := proto.Marshal(b)
		if err != nil {
			return err
		}
		n := b.GetHeader().GetNumber()
		if err := os.WriteFile(filepath.Join(dir, fmt.Sprintf("%d.block", n)), raw, 0o644); err != nil {
			return err
		}
		if n >= s.last {
			return nil
		}
	}
	return fmt.Errorf("the block stream ended before block %d", s.last)
}

func main() {
	profilePath := flag.String("profile", "", "connection profile (JSON)")
	channel := flag.String("channel", "", "channel of the run")
	runPath := flag.String("run", "", "run file (JSON)")
	outDir := flag.String("out", "", "output directory")
	flag.Parse()
	if *profilePath == "" || *channel == "" || *runPath == "" || *outDir == "" {
		flag.Usage()
		os.Exit(2)
	}
	var prof Profile
	var run Run
	for path, v := range map[string]interface{}{*profilePath: &prof, *runPath: &run} {
		raw, err := os.ReadFile(path)
		if err != nil {
			log.Fatal(err)
		}
		if err := json.Unmarshal(raw, v); err != nil {
			log.Fatalf("%s: %v", path, err)
		}
	}
	s := &session{gateways: map[string]*client.Gateway{}, contract: map[string]*client.Contract{},
		held: map[string]*client.Transaction{}, heldOut: map[string]*Outcome{}}
	for name, o := range prof.Orgs {
		gw, network, contract, err := connect(o, *channel, run.Chaincode)
		if err != nil {
			log.Fatalf("%s: %v", name, err)
		}
		defer gw.Close()
		s.gateways[name], s.contract[name] = gw, contract
		if name == "Org1" || s.network == nil {
			s.network = network
		}
	}
	var failure error
	for _, st := range run.Steps {
		if err := s.step(st); err != nil {
			failure = err
			break
		}
	}
	if err := os.MkdirAll(*outDir, 0o755); err != nil {
		log.Fatal(err)
	}
	raw, _ := json.MarshalIndent(map[string]interface{}{"channel": *channel, "chaincode": run.Chaincode, "steps": s.out}, "", "  ")
	if err := os.WriteFile(filepath.Join(*outDir, "transactions.json"), append(raw, '\n'), 0o644); err != nil {
		log.Fatal(err)
	}
	if failure != nil {
		log.Fatal(failure)
	}
	if err := s.fetch(filepath.Join(*outDir, "blocks")); err != nil {
		log.Fatal(err)
	}
	fmt.Printf("%s: %d steps, blocks 0-%d in %s\n", *channel, len(s.out), s.last, *outDir)
}
