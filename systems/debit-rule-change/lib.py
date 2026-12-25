def payload(o):
    # [ω] the order as P submits it: the payload names the order, not the rule or the regime
    return {'no': o['no'], 'amount': o['amount'], 'to': o['to'],
            'sig_owner': o['sig_owner'], 'sig_recipient': o['sig_recipient']}


def balance(credits, debits):
    return sum(c['amount'] for c in credits) - sum(d['amount'] for d in debits)


def key_free(no, debits):
    # the key (a, no) is taken by an admitted debit with that number
    return all(d['no'] != no for d in debits)


def current(O, debits, regime):
    # P's current order: the first order of the active regime that is not yet recorded
    for o in O:
        if o['regime'] == regime and payload(o) not in debits:
            return payload(o)
    return None


def next_credit(CR, credits, reports):
    # the next authorized credit, once its trigger is in the record
    k = len(credits)
    if k < len(CR) and CR[k]['after_reports'] <= len(reports):
        return {'to': CR[k]['to'], 'amount': CR[k]['amount'], 'by': CR[k]['by']}
    return None


def reported(o, reports):
    return any(r['no'] == o['no'] and r['amount'] == o['amount'] and r['to'] == o['to'] for r in reports)
