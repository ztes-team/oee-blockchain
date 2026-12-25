def valid(w, balance, payments):
    # d1: a free number, cover and the owner's signature
    spent = sum(p['amount'] for p in payments)
    free = all(p['no'] != w['no'] for p in payments)
    return free and w['amount'] > 0 and balance - spent >= w['amount'] and w['sig_owner']


def in_force(w, acts):
    # the last act for the order is a grant; before the first act there is no consent
    own = [a for a in acts if a['order'] == w['no']]
    return len(own) > 0 and own[-1]['kind'] == 'grant'
