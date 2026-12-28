# InvoiceDesk

**Three-way invoice matching with Python, FastAPI and MCP**

InvoiceDesk compares what a business ordered, what arrived and what the supplier billed. It flags discrepancies for a finance reviewer, suggests expense categories and exports the review queue to Excel.

[Architecture](#architecture) · [Quick start](#quick-start) · [MCP tools](#mcp-tools) · [Project guide](docs/InvoiceDesk-Guide.pdf) · [Sample workbook](InvoiceReview.xlsx)

## Try the demo in one minute

Choose **Code → Download ZIP** on GitHub. Extract the folder and open [InvoiceDesk-Demo.html](InvoiceDesk-Demo.html) in your browser. The offline dashboard works without Python, cloud credentials or an API key.

Expand **INV02** to see why the system flagged it.

| Record | Quantity | Unit price | Amount |
| --- | ---: | ---: | ---: |
| Purchase order P02 | 10 | ₹800 | ₹8,000 |
| Goods receipt P02 | 7 | — | — |
| Supplier invoice INV02 | 10 | ₹800 | ₹8,000 |

The supplier billed for three more units than the warehouse recorded. That leaves **₹2,400 to investigate**. The reviewer can ask receiving whether the remaining units arrived. InvoiceDesk never approves or sends payments.

Clear the review filter to see all **12 synthetic rows**. Four matched and eight need review. Both copies of INV04 are flagged because the system cannot tell which copy is valid.

## Architecture

![InvoiceDesk data flow from purchase orders, receipts and invoices through Python to Excel, the browser and MCP clients](docs/InvoiceDesk-Architecture.png)

| Layer | Implementation |
| --- | --- |
| [Reconciliation](engine.py) | Joins CSV records by purchase order and checks vendors, prices, quantities, missing records and duplicates. |
| Expense classification | Uses TF-IDF and logistic regression to suggest hardware, software or supplies. Low scores trigger review. |
| [Dashboard](dashboard.py) and [Excel export](report.py) | Shows the evidence for each flag and creates separate review and full-batch worksheets with openpyxl. |
| [FastAPI](api.py) and [MCP server](bridge.py) | Exposes three read-only queries through HTTP and the Model Context Protocol. |
| [Tests](test_engine.py) and [GitHub Actions](.github/workflows/test.yml) | Checks reconciliation behavior and exercises the MCP tools on pushes and pull requests. |

## Quick start

Use Python 3.12 and open a terminal in the folder containing `engine.py`. On Windows, [start-demo.cmd](start-demo.cmd) automates setup, tests, exports and server startup. For manual setup, follow the steps below.

**1. Create and activate a virtual environment.**

Windows Command Prompt

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
```

macOS or Linux

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

**2. Install dependencies, run the tests and start the service.**

```sh
python -m pip install -r local.txt
python -m unittest -v
python -m uvicorn api:app
```

Open the [live dashboard](http://127.0.0.1:8000/) or [interactive API documentation](http://127.0.0.1:8000/docs). Leave the server running.

**3. Verify the tools and regenerate the exports.**

In a second terminal, activate the same environment. Close the workbook before running the export.

```sh
python verify.py
python report.py
python dashboard.py
```

The local sample passed 12 automated tests and all three MCP calls. The live dashboard rereads the CSV files on refresh. The workbook and offline HTML are snapshots.

## MCP tools

[verify.py](verify.py) starts the MCP server over standard input and output, discovers the tools and calls each one against the running API. It works without a Claude account.

| Tool | REST endpoint | Example result |
| --- | --- | --- |
| `invoice_summary()` | `GET /summary` | 12 total, 4 matched, 8 for review |
| `list_exceptions()` | `GET /exceptions` | Review rows with reasons, including both copies of INV04 |
| `explain_line(3)` | `GET /lines/3` | INV02 with 10 billed and 7 received |

Line numbers refer to the original invoices CSV. The header is line 1.

### Reproduce a corrected delivery

In a working copy of [receipts.csv](data/receipts.csv), change `P02,7` to `P02,10`. Refresh the dashboard. The corrected receipt brings the batch to **5 matches and 7 review rows**. Restore the original value before running the tests. The test `test_corrected_delivery` performs this experiment in memory.

## Optional integrations

The repository includes configuration and instructions for Claude Code, Cowork and Google Cloud Run. Live account connections and cloud deployment have not been verified.

### Claude Code

The project skill lives in [invoice review skill](.claude/skills/invoice-review/SKILL.md). With Claude Code installed and signed in, run these commands in Windows Command Prompt from the project root with the API running.

```bat
claude mcp add --transport stdio invoicedesk -- "%CD%\.venv\Scripts\python.exe" "%CD%\bridge.py"
claude mcp list
claude
```

For macOS/Linux use `claude mcp add --transport stdio invoicedesk -- "$PWD/.venv/bin/python" "$PWD/bridge.py"`. Inspect /mcp, then try `/invoice-review Explain line 3 and identify duplicate rows.` Review tool permissions before granting access. To remove the connection use `claude mcp remove invoicedesk`.

### Claude Cowork

If custom skills are enabled in your Claude account, upload [invoice-review.zip](invoice-review.zip) through the Skills settings and enable it. Give Cowork access to a separate folder containing only a copy of InvoiceReview.xlsx. The workbook path works independently of Claude Code's MCP settings. Try this prompt.

> Use invoice-review to prepare a brief from InvoiceReview.xlsx. Show why INV02 needs review, identify repeated bills and draft a question for the receiving team. Do not send anything.

### Google Cloud Run

This step requires a billed GCP project and permissions for Cloud Run, Cloud Build and Artifact Registry. It may incur charges. Keep only the synthetic fixtures in data. The [Dockerfile](Dockerfile) packages the API and dashboard. Run from the project root in an authenticated Google Cloud CLI terminal. Replace YOUR_PROJECT_ID.

```sh
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
gcloud meta list-files-for-upload
gcloud run deploy invoicedesk --source . --region asia-south1 --no-allow-unauthenticated --max-instances 1 --memory 1Gi
gcloud run services proxy invoicedesk --region asia-south1 --port 8000
```

Before deploying, check the upload list contains Dockerfile, requirements.txt, api.py, dashboard.py, engine.py and the three CSVs only. Stop the local API before starting the proxy. Use an account with Cloud Run Invoker permission. Rerun verify.py through the proxy, inspect Cloud Run request logs. Stop the proxy and remove the service when done.

```sh
gcloud run services delete invoicedesk --region asia-south1
```

Review leftover build artifacts and storage charges.

## Scope and limitations

- **Model.** The classifier learns from 18 labeled phrases. The 0.60 threshold is illustrative. The sample counts describe routing outcomes and do not measure model accuracy.
- **Accounting assumptions.** The demo expects trusted CSVs, whole rupees, one line and one receipt per order, and no tax adjustments. Split invoices go to review. Invalid numeric fields can stop the batch.
- **Production considerations.** Real invoices would require authenticated access, input validation, audit history, support for partial deliveries and evaluation on representative data.

This personal project was built with AI assistance using fictional records.
