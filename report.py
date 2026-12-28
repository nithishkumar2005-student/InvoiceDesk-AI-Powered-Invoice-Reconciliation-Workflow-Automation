from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter
from engine import run,summary

def export():
    rows=run()
    book=Workbook()
    book.remove(book.active)
    for name,items in [("Review queue",[r for r in rows if r["status"]=="Review"]),("All invoices",rows)]:
        s=book.create_sheet(name)
        fields=list(rows[0])
        s.merge_cells("A1:M1")
        s["A1"]="  INVOICEDESK     /     "+name.upper()+"      •      "+str(len(items))+" rows      /      Synthetic data in INR"
        s["A1"].font=Font(size=15,color="FFFFFF",bold=True)
        s["A1"].fill=PatternFill("solid",fgColor="133555")
        s.row_dimensions[1].height=34
        s.append([x.replace("_"," ").title() for x in fields])
        for r in items:
            s.append([r[k] for k in fields])
        for i,w in enumerate([8,14,10,17,18,14,38,12,12,10,18,16],1):
            s.column_dimensions[get_column_letter(i)].width=w
        for row in s.iter_rows(min_row=2,max_col=len(fields)):
            i=row[0].row
            s.row_dimensions[i].height=23
            for c in row:
                if c.data_type=="f":
                    c.data_type="s"
                color="12756D" if i==2 else ("F0F5FA" if i%2 else "FFFFFF")
                c.fill=PatternFill("solid",fgColor=color)
                c.font=Font(color="FFFFFF" if i==2 else "193552",bold=i==2)
                c.alignment=Alignment(vertical="center")
            if i>2:
                row[3].number_format='#,##0'
                row[5].fill=PatternFill("solid",fgColor="FFE4C9" if row[5].value=="Review" else "CCF2E4")
        s.freeze_panes="C3"
        s.auto_filter.ref=f"A2:L{len(items)+2}"
        s.sheet_view.showGridLines=False
    book.save("InvoiceReview.xlsx")
    print(summary(rows))
if __name__=="__main__":
    export()
