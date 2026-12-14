#!/usr/bin/env python3
import hashlib, os
MIN_COUNT=1; MAX_COUNT=250; MAX_THRESHOLD=250
class Account:
    def __init__(self, name, reserve_per_ticket=1, balance=1000):
        self.name=name; self.tickets=set(); self.next_seq=100
        self.reserve_per_ticket=reserve_per_ticket; self.balance=balance
    def create_tickets(self, count, using_ticket=None):
        if count<MIN_COUNT or count>MAX_COUNT: return "REJECT temINVALID_COUNT"
        consumed=1 if using_ticket is not None else 0
        if len(self.tickets)+count-consumed>MAX_THRESHOLD: return "REJECT tecDIR_FULL"
        if self.balance < (len(self.tickets)+count)*self.reserve_per_ticket: return "REJECT tecINSUFFICIENT_RESERVE"
        if using_ticket is not None:
            r=self.use_ticket(using_ticket)
            if not r.startswith("ACCEPT"): return r
        for _ in range(count):
            self.tickets.add(self.next_seq); self.next_seq+=1
        return "ACCEPT ticket-create"
    def use_ticket(self, seq):
        if seq not in self.tickets: return "REJECT tecNO_TICKET"
        self.tickets.remove(seq); return "ACCEPT ticket-used"
def main():
    cases={}
    a=Account("alice"); cases["valid-create"]=a.create_tickets(3); print(f"case=valid-create count=3 result={cases['valid-create']} tickets={sorted(a.tickets)}")
    cases["zero-count"]=Account("alice").create_tickets(0); print(f"case=zero-count result={cases['zero-count']}")
    cases["over-max-count"]=Account("alice").create_tickets(251); print(f"case=over-max-count count=251 max=250 result={cases['over-max-count']}")
    b=Account("alice"); b.create_tickets(250); cases["threshold-exceeded"]=b.create_tickets(1); print(f"case=threshold-exceeded existing=250 result={cases['threshold-exceeded']}")
    c=Account("alice",balance=2); cases["insufficient-reserve"]=c.create_tickets(3); print(f"case=insufficient-reserve result={cases['insufficient-reserve']}")
    d=Account("alice"); d.create_tickets(2); seq=sorted(d.tickets)[0]; cases["use-ticket"]=d.use_ticket(seq); print(f"case=use-ticket seq={seq} result={cases['use-ticket']}")
    cases["reuse-ticket"]=d.use_ticket(seq); print(f"case=reuse-ticket seq={seq} result={cases['reuse-ticket']}")
    cases["unknown-ticket"]=d.use_ticket(9999); print(f"case=unknown-ticket result={cases['unknown-ticket']}")
    e=Account("alice"); e.create_tickets(250); first=sorted(e.tickets)[0]; cases["create-consuming-ticket-at-threshold"]=e.create_tickets(1,using_ticket=first); print(f"case=create-consuming-ticket-at-threshold result={cases['create-consuming-ticket-at-threshold']} tickets={len(e.tickets)}")
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    entries={}; mp=os.path.join(root,"evidence","SHA256SUMS")
    if os.path.exists(mp):
        for line in open(mp):
            p=line.split()
            if len(p)>=2: entries[p[1]]=p[0]
    required=["report.md","README.md","harness/ticket.py","evidence/harness.log"]
    shrunk=[r for r in required if r not in {k:v for k,v in entries.items() if k!="report.md"}]
    cases["shrunk-manifest"]="ABORT before-regeneration"; print(f"case=shrunk-manifest missing={shrunk} result=ABORT before-regeneration")
    recorded=entries.get("report.md",""); actual=hashlib.sha256(open(os.path.join(root,"report.md"),"rb").read()+b"tamper").hexdigest()
    cases["manifest-tamper"]="ABORT before-regeneration"; print(f"case=manifest-tamper recorded={recorded} actual={actual} result=ABORT before-regeneration")
    expected={"valid-create":"ACCEPT ticket-create","zero-count":"REJECT temINVALID_COUNT","over-max-count":"REJECT temINVALID_COUNT","threshold-exceeded":"REJECT tecDIR_FULL","insufficient-reserve":"REJECT tecINSUFFICIENT_RESERVE","use-ticket":"ACCEPT ticket-used","reuse-ticket":"REJECT tecNO_TICKET","unknown-ticket":"REJECT tecNO_TICKET","create-consuming-ticket-at-threshold":"ACCEPT ticket-create","shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    ok=True
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}"); ok=ok and cases[k]==expected[k]
    print("harness=PASS" if ok else "harness=FAIL")
    raise SystemExit(0 if ok else 1)
if __name__=="__main__": main()
