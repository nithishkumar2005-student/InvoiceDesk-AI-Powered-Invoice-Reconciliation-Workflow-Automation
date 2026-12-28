from fastapi import FastAPI, HTTPException
from engine import run, summary

app = FastAPI(title="InvoiceDesk",description="Read-only synthetic invoice review")
@app.get("/summary")
def totals():
    return summary(run())

@app.get("/exceptions")
def exceptions():
    return [r for r in run() if r["status"]=="Review"]

@app.get("/lines/{line}")
def detail(line:int):
    for r in run():
        if r["line"]==line:
            return r
    raise HTTPException(404,"No such CSV line")

from fastapi.responses import HTMLResponse
from dashboard import render

@app.get("/",response_class=HTMLResponse)
def home():
    return render()
