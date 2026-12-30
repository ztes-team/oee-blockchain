def signed(w, balance, settlements):
    # d1: a free number, cover and the owner's signature
    spent = sum(p['amount'] for p in settlements)
    free = all(p['no'] != w['no'] for p in settlements)
    return free and w['amount'] > 0 and balance - spent >= w['amount'] and w['sig_owner']


def complete(closing, first, second):
    # a kind of record is complete when its closing is recorded or the records of both devices are
    return len(closing) > 0 or (len(first) > 0 and len(second) > 0)
