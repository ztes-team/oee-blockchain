def covered(w, credits, payments):
    # a free number, a positive amount within the cover, and the owner's signature
    spent = sum(p['order']['amount'] for p in payments)
    free = all(p['order']['no'] != w['no'] for p in payments)
    return free and 0 < w['amount'] <= sum(c['amount'] for c in credits) - spent and w['sig_owner']


def in_force(w, acts):
    # the last act for the order is a grant; before the first act there is no consent
    own = [a for a in acts if a['order'] == w['no']]
    return len(own) > 0 and own[-1]['kind'] == 'grant'


def number(read, stream):
    # how many entries of the stream a payment found
    return sum(r['no'] for r in read if r['stream'] == stream)


def histories(changes, acts, credits, statements, comparisons):
    # the cuts at D that agree with the citations of the statements and with the comparisons
    out = []
    for g in range(len(changes) + 1):
        for c in range(len(acts) + 1):
            for k in range(len(credits) + 1):
                for s in range(len(statements) + 1):
                    cut = {'governor': g, 'consent': c, 'account': k, 'statement': s}
                    cited = all(cut[x['stream']] >= x['no'] for z in statements[:s] for x in z['cites'])
                    told = all((cut[m['stream']] >= m['no']) == m['before'] for m in comparisons)
                    if cited and told:
                        out.append(cut)
    return out


def finding(cut, w, acts, credits, scope):
    # the rule in force, its verdict, and the prefixes in scope that this rule reads
    rule = 1 + cut['governor']
    reads = ['account'] if rule == 1 else ['consent', 'account']
    cover = covered(w, credits[:cut['account']], [])
    admitted = cover and (rule == 1 or in_force(w, acts[:cut['consent']]))
    return {'rule': rule, 'admitted': admitted, 'read': [{'stream': s, 'no': cut[s]} for s in reads if s in scope]}
