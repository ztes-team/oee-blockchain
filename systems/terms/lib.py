def covered(w, balance, payments):
    # a free number, a positive amount within the cover, and the owner's signature
    spent = sum(p['amount'] for p in payments)
    free = all(p['no'] != w['no'] for p in payments)
    return free and w['amount'] > 0 and balance - spent >= w['amount'] and w['sig_owner']


def signed(entries):
    # every entry that the rule reads carries a valid signature
    return all(e['signed'] for e in entries)


def recorded(citations, stream, entries):
    # each cited entry is of this stream and already in the record
    return all(c['stream'] == stream and 1 <= c['no'] <= len(entries) for c in citations)
