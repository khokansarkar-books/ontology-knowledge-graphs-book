# Chapter 22 — Measuring value and scaling the programme — listing from Section 22.6, as printed in the book.
users = defaultdict(set)
for date, consumer, terms in query_log:
    for t in terms.split():
        users[NW + t.split(":")[1]].add(consumer)
for url in contract_term_urls:
    users[url].add("contract:fieldserv")
shared = {t for t in governed_terms if len(users[t]) >= 2}
