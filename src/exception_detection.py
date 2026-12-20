
import pandas as pd
from pathlib import Path
from datetime import datetime

# ============================================================
# FUND ACCOUNTING | ENHANCED EXCEPTION DETECTION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

cash_file = REPORT_DIR / "cash_reconciliation_report.csv"
position_file = REPORT_DIR / "position_reconciliation_report.csv"
trade_file = REPORT_DIR / "processed_trades.csv"
exception_file = REPORT_DIR / "exception_report.csv"

today = datetime.now().strftime("%Y-%m-%d")

print("=" * 55)
print(" FUND ACCOUNTING - EXCEPTION MANAGEMENT SYSTEM")
print("=" * 55)

# ---------- Load previous exception register ----------
if exception_file.exists():
    previous = pd.read_csv(exception_file)
else:
    previous = pd.DataFrame()

# Store previous exception records by unique ID.
previous_records = {}

if not previous.empty and "exception_id" in previous.columns:
    for _, row in previous.iterrows():
        previous_records[str(row["exception_id"])] = row.to_dict()

# ---------- Exception collection ----------
current_exceptions = {}


def add_exception(source, exception_type, record_id, details, severity):

    exception_id = f"{source}|{exception_type}|{record_id}"

    current_exceptions[exception_id] = {
        "exception_id": exception_id,
        "source": source,
        "exception_type": exception_type,
        "record_id": str(record_id),
        "details": str(details),
        "severity": severity,
        "last_detected": today,
        "currently_detected": True
    }


# ---------- 1. Cash reconciliation ----------
if cash_file.exists():

    cash = pd.read_csv(cash_file)

    if "status" in cash.columns:

        for _, row in cash.iterrows():

            status = str(row.get("status", "")).strip()

            if status.lower() != "matched":

                add_exception(
                    "Cash Reconciliation",
                    "Cash Discrepancy",
                    row.get("trade_id", "Unknown"),
                    f"Reconciliation status: {status}",
                    "High"
                )

    print("Cash reconciliation checked.")

else:
    print("Cash reconciliation report not found.")


# ---------- 2. Position reconciliation ----------
if position_file.exists():

    positions = pd.read_csv(position_file)

    if "status" in positions.columns:

        for _, row in positions.iterrows():

            status = str(row.get("status", "")).strip()

            if status.lower() != "matched":

                add_exception(
                    "Position Reconciliation",
                    "Position Discrepancy",
                    row.get("security", "Unknown"),
                    f"Reconciliation status: {status}",
                    "Medium"
                )

    print("Position reconciliation checked.")

else:
    print("Position reconciliation report not found.")


# ---------- 3. Duplicate transaction detection ----------
if trade_file.exists():

    trades = pd.read_csv(trade_file)

    if "trade_id" in trades.columns:

        duplicates = trades[
            trades.duplicated(subset=["trade_id"], keep=False)
        ]

        duplicate_ids = duplicates["trade_id"].dropna().unique()

        for trade_id in duplicate_ids:

            add_exception(
                "Trade Processing",
                "Duplicate Transaction",
                trade_id,
                "Duplicate trade ID detected in processed trades.",
                "High"
            )

    print("Duplicate transaction check completed.")

else:
    print("Processed trades report not found.")


# ---------- 4. Build updated exception register ----------
columns = [
    "exception_id",
    "source",
    "exception_type",
    "record_id",
    "details",
    "severity",
    "status",
    "first_detected",
    "last_detected",
    "currently_detected",
    "resolution_date",
    "resolution_notes"
]

updated_records = []

# Add currently detected exceptions.
for exception_id, current in current_exceptions.items():

    old = previous_records.get(exception_id, {})


    updated_records.append({
        **current,
        "status": (
            "Open"
            if old.get("status") == "Resolved"
            else old.get("status", "Open")
        ),
        "first_detected": old.get("first_detected", today),
        "resolution_date": (
            ""
            if old.get("status") == "Resolved"
            else old.get("resolution_date", "")
        ),
        "resolution_notes": (
            ""
            if old.get("status") == "Resolved"
            else old.get("resolution_notes", "")
        )
    })



# Retain historical exceptions that are no longer detected.
# Do not automatically mark them as resolved.
for exception_id, old in previous_records.items():

    if exception_id not in current_exceptions:

        old["currently_detected"] = False

        # Retain all existing information.
        for column in columns:
            old.setdefault(column, "")

        updated_records.append(old)


exception_df = pd.DataFrame(
    updated_records,
    columns=columns
)

exception_df.to_csv(exception_file, index=False)


# ---------- 5. Summary ----------
print("\n" + "=" * 55)
print(" EXCEPTION SUMMARY")
print("=" * 55)

print("Total exceptions in register:", len(exception_df))
print("Currently detected:", len(current_exceptions))

if not exception_df.empty:

    print("\nSeverity breakdown:")
    print(exception_df["severity"].value_counts().to_string())

    print("\nStatus breakdown:")
    print(exception_df["status"].value_counts().to_string())

    print("\nException register:")
    print(exception_df.to_string(index=False))

else:
    print("\nNo exceptions detected.")

print("\nException report generated successfully!")
print(exception_file)
