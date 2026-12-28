import unittest
from engine import run,summary,read,reconcile

class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=run()
    def test_counts(self):
        self.assertEqual(summary(self.rows),dict(total=12,matched=4,review=8))
    def test_duplicate(self):
        self.assertEqual([r["reason"] for r in self.rows[3:5]],["Duplicate invoice"]*2)
    def test_receipt(self):
        self.assertEqual(self.rows[1]["reason"],"Receipt quantity mismatch")
    def test_price(self):
        self.assertEqual(self.rows[2]["reason"],"Price mismatch")
    def test_fallback(self):
        self.assertEqual(self.rows[7]["reason"],"Check category")
    def test_vendor(self):
        self.assertEqual(self.rows[8]["reason"],"Vendor mismatch")
    def test_missing(self):
        self.assertEqual(self.rows[9]["reason"],"Missing receipt")
        self.assertEqual(self.rows[11]["reason"],"Missing order")
    def test_split(self):
        a=read("invoices")[0]
        result=reconcile([a,dict(a,invoice="NEW")],read("orders"),read("receipts"))
        self.assertTrue(all(r["status"]=="Review" for r in result))
    def test_invalid(self):
        a=dict(read("invoices")[0],qty="-1")
        self.assertIn("Invalid fields",reconcile([a],read("orders"),read("receipts"))[0]["reason"])

    def test_dashboard(self):
        from dashboard import render
        html=render()
        self.assertEqual(html.count('<details class="review"'),8)
        self.assertIn('₹2,400',html)

    def test_corrected_delivery(self):
        receipts=read("receipts")
        next(r for r in receipts if r["po"]=="P02")["received"]="10"
        rows=reconcile(read("invoices"),read("orders"),receipts)
        self.assertEqual(summary(rows),dict(total=12,matched=5,review=7))

    def test_excess_billing(self):
        item=dict(read("invoices")[0],qty="6")
        reasons=reconcile([item],read("orders"),read("receipts"))[0]["reason"]
        self.assertIn("Order quantity mismatch",reasons)
        self.assertIn("Receipt quantity mismatch",reasons)
