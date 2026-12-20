# Fund Accounting & Reconciliation System

A Python-based institutional fund operations dashboard built with Streamlit. This project demonstrates fund accounting workflows, trade processing, cash and position reconciliation, NAV calculation, automated exception detection, and audit history tracking.

## Project Overview

The Fund Accounting & Reconciliation System is an interactive operations dashboard designed to simulate key workflows performed by fund administrators and institutional operations teams.

It brings multiple operational activities into one interface, helping users review transactions, reconcile records, calculate Net Asset Value (NAV), identify discrepancies, and monitor exception resolution.

**Note:** This project uses synthetic demonstration data. It is an educational portfolio project and is not connected to live financial institutions or production accounting systems.

## Key Features

### 1. Executive Overview
- Consolidated operational dashboard.
- Fund and reconciliation summary metrics.
- Overview of key operational activities.

### 2. Trade Processing
- Trade data loading and processing.
- Transaction-level review.
- Processed trade reporting.

### 3. Cash Reconciliation
- Comparison of internal cash records with bank statements.
- Identification of cash discrepancies.
- Reconciliation reporting.

### 4. Position Reconciliation
- Comparison of internal holdings with custodian positions.
- Identification of missing or mismatched securities.
- Position reconciliation reporting.

### 5. NAV & Valuation
- Security-level valuation calculations.
- Fund-level NAV computation.
- NAV per unit calculation.
- Holdings and summary report generation.

### 6. Exception Management
- Automated exception detection.
- Exception severity and status tracking.
- Exception investigation and resolution updates.

### 7. Audit History Viewer
- Tracks exception status and note changes.
- Displays illustrative audit history.
- Supports filtering and reviewing audit records.

### 8. Data Validation
- Dataset availability checks.
- Duplicate and invalid trade detection.
- Input validation for operational datasets.

### 9. Data & Reports
- Centralized report inventory.
- CSV-based reporting outputs.
- Data validation summary.

## Technology Stack

- **Language:** Python
- **Dashboard:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Visualization:** Plotly
- **Data Storage:** CSV files
- **Testing:** Pytest
- **Development Environment:** Visual Studio Code

## Project Structure

```text
fund-accounting-automation/
│
├── dashboard.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── trades.csv
│   ├── nav_inputs.csv
│   ├── bank_statement.csv
│   ├── custodian_positions.csv
│   └── internal_positions.csv
│
├── reports/
│   ├── cash_reconciliation_report.csv
│   ├── exception_audit_log.csv
│   ├── exception_report.csv
│   ├── nav_holdings_report.csv
│   ├── nav_summary.csv
│   ├── position_reconciliation_report.csv
│   └── processed_trades.csv
│
├── src/
│   ├── data_validation.py
│   ├── exception_detection.py
│   └── nav_calculation.py
│
└── tests/
    └── test_validation.py
```

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/akashmulkalwar/fund-accounting-automation.git
cd fund-accounting-automation
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
pip install pytest
```

### 5. Run the dashboard

```bash
streamlit run dashboard.py
```

Open the local URL displayed in the terminal, usually:

`http://localhost:8501`

## Running Tests

Execute the validation test suite:

```bash
python -m pytest tests -v
```

## Demonstration Data

The project uses synthetic CSV datasets to demonstrate:

- Trade records
- Bank cash balances
- Internal and custodian positions
- NAV inputs
- Reconciliation reports
- Exception registers
- Illustrative audit history

No real investor, client, bank, or institutional financial information is included.

## Project Scope & Limitations

This is a demonstration project developed for learning and portfolio purposes.

- No live bank, custodian, exchange, or fund administrator integrations.
- CSV files are used for demonstration data storage.
- NAV assumptions are illustrative and should not be treated as production accounting rules.
- Audit history is illustrative and is not a tamper-proof regulatory audit system.
- Persistent production deployment would require a suitable database and secure storage architecture.

## Author

**Akash R Mulkalwar**

MBA – Finance

GitHub: [akashmulkalwar](https://github.com/akashmulkalwar)

---

*Built to demonstrate practical understanding of fund accounting, financial operations, reconciliation workflows, NAV computation, and exception management using Python.*