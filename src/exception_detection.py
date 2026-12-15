
import pandas as pd
import os

print("========================================")
print(" AUTOMATED EXCEPTION DETECTION SYSTEM")
print("========================================")

# Step 1: Define input files
cash_file = "reports/cash_reconciliation_report.csv"
position_file = "reports/position_reconciliation_report.csv"
trade_file = "reports/processed_trades.csv"

exceptions = []

# Step 2: Function to record exceptions
def add_exception(source, exception_type, record_id, details):
    exceptions.append({
        "source": source,
        "exception_type": exception_type,
        "record_id": record_id,
        "details": details
    })

# Step 3: Check cash reconciliation
if os.path.exists(cash_file):

    cash = pd.read_csv(cash_file)

    for _, row in cash.iterrows():

        status = str(row.get("status", "")).strip()

        if status.lower() != "matched":

            add_exception(
                "Cash Reconciliation",
                "Cash Discrepancy",
                row.get("trade_id", "Unknown"),
                f"Status: {status}"
            )

    print("\nCash reconciliation checked.")

else:
    print("Cash reconciliation report not found.")

# Step 4: Check position reconciliation
if os.path.exists(position_file):

    positions = pd.read_csv(position_file)

    for _, row in positions.iterrows():

        status = str(row.get("status", "")).strip()

        if status.lower() != "matched":

            add_exception(
                "Position Reconciliation",
                "Position Discrepancy",
                row.get("security", "Unknown"),
                f"Status: {status}"
            )

    print("Position reconciliation checked.")

else:
    print("Position reconciliation report not found.")

# Step 5: Check duplicate transactions
if os.path.exists(trade_file):

    trades = pd.read_csv(trade_file)

    if "trade_id" in trades.columns:

        duplicates = trades[
            trades.duplicated(subset=["trade_id"], keep=False)
        ]

        for _, row in duplicates.iterrows():

            add_exception(
                "Trade Processing",
                "Duplicate Transaction",
                row["trade_id"],
                "Duplicate trade ID detected"
            )

    print("Duplicate transaction check completed.")

else:
    print("Processed trades report not found.")

# Step 6: Generate exception report
os.makedirs("reports", exist_ok=True)

exception_df = pd.DataFrame(
    exceptions,
    columns=[
        "source",
        "exception_type",
        "record_id",
        "details"
    ]
)

exception_df.to_csv(
    "reports/exception_report.csv",
    index=False
)

# Step 7: Display results
print("\n========================================")
print("       EXCEPTION SUMMARY")
print("========================================")

print("Total Exceptions:", len(exception_df))

if not exception_df.empty:
    print("\nDetected Exceptions:")
    print(exception_df.to_string(index=False))
else:
    print("\nNo exceptions detected.")

print("\nException report generated successfully!")
