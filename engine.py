"""One INR line per PO. No payment or external updates."""
from pathlib import Path
from csv import DictReader
from collections import Counter
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

TRAIN = {
    "Hardware": ["keyboard","mouse","laptop","monitor","computer stand","external hard drive"],
    "Software": ["cloud subscription","hosting","database","software license","antivirus","online subscription"],
    "Supplies": ["office paper","printer ink","stationery","notebook","envelopes","desk supplies"]
}
pairs = [(x,y) for y,items in TRAIN.items() for x in items]
model = make_pipeline(TfidfVectorizer(), LogisticRegression(C=10, random_state=42))
model.fit(*zip(*pairs))

def read(name):
    with (Path(__file__).parent/"data"/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(DictReader(f))

def index(rows):
    result = {r["po"]:r for r in rows}
    if len(result)!=len(rows):
        raise ValueError("Expected unique PO keys in reference data")
    return result

def reconcile(rows, orders, receipts):
    orders, receipts = index(orders), index(receipts)
    keys = Counter((r["vendor"],r["invoice"]) for r in rows)
    usage = Counter(r["po"] for r in rows)
    output = []
    for line,r in enumerate(rows,2):
        po = r["po"]
        order, receipt = orders.get(po), receipts.get(po)
        qty,price = int(r["qty"]),int(r["price_inr"])
        issues = []
        if not all(r[k].strip() for k in ("invoice","vendor","po")) or min(qty,price)<=0:
            issues.append("Invalid fields")
        if keys[(r["vendor"],r["invoice"])]>1:
            issues.append("Duplicate invoice")
        elif usage[po]>1:
            issues.append("Multiple invoices for PO")
        if not order:
            issues.append("Missing order")
        else:
            if r["vendor"]!=order["vendor"]:
                issues.append("Vendor mismatch")
            if price!=int(order["price_inr"]):
                issues.append("Price mismatch")
            if qty!=int(order["ordered"]):
                issues.append("Order quantity mismatch")
            if not receipt:
                issues.append("Missing receipt")
            elif qty!=int(receipt["received"]):
                issues.append("Receipt quantity mismatch")
        probs = model.predict_proba([r["description"]])[0]
        category = str(model.classes_[probs.argmax()]) if max(probs)>=0.60 else "Unclassified"
        if category=="Unclassified":
            issues.append("Check category")
        output.append(dict(line=line,invoice=r["invoice"],po=po,amount_inr=qty*price,
                           category=category,status="Review" if issues else "Matched",
                           reason=", ".join(issues) or "Three-way match",
                           ordered=int(order["ordered"]) if order else None,
                           received=int(receipt["received"]) if receipt else None,
                           billed=qty,ordered_price=int(order["price_inr"]) if order else None,
                           billed_price=price))
    return output

def run():
    return reconcile(read("invoices"),read("orders"),read("receipts"))

def summary(rows):
    return dict(total=len(rows),matched=sum(r["status"]=="Matched" for r in rows),
                review=sum(r["status"]=="Review" for r in rows))
