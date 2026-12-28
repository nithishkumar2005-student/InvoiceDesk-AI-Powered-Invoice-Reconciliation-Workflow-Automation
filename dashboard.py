"""Render the same read-only view for the FastAPI route and the offline demo."""
from html import escape
from pathlib import Path
from engine import run, summary

STYLE = """
*{box-sizing:border-box}body{background:#f2f5f7;color:#162f43;font:16px/1.5 system-ui;margin:0}
main{max-width:970px;margin:auto;padding:32px 5%}header,summary,section{display:flex;align-items:center;gap:12px}
header{justify-content:space-between;color:#14685e}h1{font-size:clamp(26px,4vw,40px);margin:30px 0 0;letter-spacing:-1px}
p{margin:6px 0 22px;color:#52667b}article,details{border:1px solid #dae3ea;background:white;border-radius:12px}
article{flex:1;padding:15px}article b{display:block;font-size:30px}article:first-child{background:#14354c;color:white}
article:nth-child(2){background:#def5ed;color:#07574e}article:last-child{background:#fff0db;color:#843f18}
details{margin:8px 0}summary{cursor:pointer;padding:14px;flex-wrap:wrap}
summary:before{content:'+';color:#13675e}details[open] summary:before{content:'−'}
summary strong{margin-left:auto}small{font-size:13px;color:#516878}
div{padding:14px;background:#f8fafb;border-radius:0 0 12px 12px}em{font-style:normal;color:#884721}
input{accent-color:#12675c;margin:28px 6px 18px 0}input:checked~.matched{display:none}
@media(max-width:580px){article{padding:9px;font-size:13px}summary span{order:5;width:100%}section{gap:5px}}
"""
def render():
    rows = run()
    stats = summary(rows)
    page = ['<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>InvoiceDesk | Review</title><style>'+STYLE+'</style><main>'
            '<header><b>InvoiceDesk</b><small>Synthetic data · INR</small></header>'
            '<h1>Invoice reconciliation</h1><p>Expand a row to compare the order, delivery and bill.</p><section>']
    for title, key in [('Invoice rows','total'),('Matched','matched'),('Review','review')]:
        page.append(f'<article>{title}<b>{stats[key]}</b></article>')
    page.append('</section><input type="checkbox" id="filter" checked>'
                '<label for="filter">Show only rows needing review</label>')
    for row in rows:
        r = {k: escape(str(v)) if v is not None else "Missing" for k,v in row.items()}
        page.append(f"""<details class="{r['status'].lower()}" {'open' if row['line']==3 else ''}>
        <summary><b>{r['invoice']}</b><small>Line {r['line']}</small><span>{r['reason']}</span>
        <strong>₹{row['amount_inr']:,}</strong></summary>
        <div>{r['po']} · {r['category']}<br>Ordered {r['ordered']} · Received {r['received']} · Billed {r['billed']}
        <br>Unit price in INR &nbsp; Order {r['ordered_price']} · Bill {r['billed_price']}""")
        if row["received"] is not None and row["billed"] > row["received"] >= 0 and row["billed_price"]>0:
            gap = row['billed'] - row['received']
            page.append(f"<br><em>Check {gap} extra billed units × ₹{row['billed_price']:,} = ₹{gap*row['billed_price']:,} with receiving.</em>")
        page.append('</div></details>')
    return ''.join(page) + '<p>Read-only demo. A match does not authorize payment.</p></main></html>'

if __name__ == "__main__":
    Path("InvoiceDesk-Demo.html").write_text(render(),encoding="utf-8")
