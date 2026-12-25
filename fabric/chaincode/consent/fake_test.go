package main

// A minimal ledger for the unit tests: each transaction is simulated on the committed state, its
// reads are recorded, and its writes are committed only if it succeeds, as on Fabric. The
// multiversion check of Fabric is not modelled here; case C5 runs on a Fabric network.

import (
	"crypto/x509"
	"sort"

	"github.com/hyperledger/fabric-chaincode-go/v2/pkg/cid"
	"github.com/hyperledger/fabric-chaincode-go/v2/shim"
	"github.com/hyperledger/fabric-protos-go-apiv2/ledger/queryresult"
)

type ledger struct{ state map[string][]byte }

func newLedger() *ledger { return &ledger{state: map[string][]byte{}} }

type fakeStub struct {
	shim.ChaincodeStubInterface
	state  map[string][]byte
	reads  []string
	values map[string][]byte
	writes map[string][]byte
}

func (s *fakeStub) GetState(k string) ([]byte, error) {
	s.reads = append(s.reads, k)
	v := s.state[k]
	s.values[k] = v
	return v, nil
}

func (s *fakeStub) PutState(k string, v []byte) error {
	s.writes[k] = v
	return nil
}

func (s *fakeStub) GetStateByRange(start, end string) (shim.StateQueryIteratorInterface, error) {
	s.reads = append(s.reads, "range:"+start)
	var keys []string
	for k := range s.state {
		if k >= start && k < end {
			keys = append(keys, k)
		}
	}
	sort.Strings(keys)
	it := &iter{}
	for _, k := range keys {
		it.kvs = append(it.kvs, &queryresult.KV{Key: k, Value: s.state[k]})
	}
	return it, nil
}

func (s *fakeStub) read(k string) bool {
	for _, r := range s.reads {
		if r == k {
			return true
		}
	}
	return false
}

type iter struct {
	kvs []*queryresult.KV
	i   int
}

func (it *iter) HasNext() bool                  { return it.i < len(it.kvs) }
func (it *iter) Next() (*queryresult.KV, error) { it.i++; return it.kvs[it.i-1], nil }
func (it *iter) Close() error                   { return nil }

type fakeID struct{ msp string }

func (f fakeID) GetID() (string, error)                         { return "client@" + f.msp, nil }
func (f fakeID) GetMSPID() (string, error)                      { return f.msp, nil }
func (f fakeID) GetAttributeValue(string) (string, bool, error) { return "", false, nil }
func (f fakeID) AssertAttributeValue(string, string) error      { return nil }
func (f fakeID) GetX509Certificate() (*x509.Certificate, error) { return nil, nil }

type fakeCtx struct {
	stub *fakeStub
	msp  string
}

func (c *fakeCtx) GetStub() shim.ChaincodeStubInterface  { return c.stub }
func (c *fakeCtx) GetClientIdentity() cid.ClientIdentity { return fakeID{c.msp} }

// tx runs one transaction for a client of the organization msp and commits its writes if it succeeds.
func (l *ledger) tx(msp string, f func(*fakeCtx) error) (*fakeStub, error) {
	s := &fakeStub{state: l.state, values: map[string][]byte{}, writes: map[string][]byte{}}
	if err := f(&fakeCtx{stub: s, msp: msp}); err != nil {
		return s, err
	}
	for k, v := range s.writes {
		l.state[k] = v
	}
	return s, nil
}
