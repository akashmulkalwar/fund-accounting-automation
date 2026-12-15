
import pandas as pd

# Step 1: Read internal cash ledger
internal = pd.read_csv("reports/processed_trades.csv")

# Step 2: Read bank statement
bank = pd.read_csv("data/bank_statement.csv")

# Step 3: Select required internal columns
internal = internal[["trade_id", "cash_impact"]]

# Step 4: Match both records using trade ID
result = pd.merge(
    internal,
    bank,
    on="trade_id",
    how="outer",
    indicator=True
)

# Step 5: Calculate difference
result["difference"] = (
    result["bank_amount"] - result["cash_impact"]
)

# Step 6: Identify reconciliation status
def check_status(row):

    if row["_merge"] == "left_only":
        return "Missing in Bank"

    elif row["_merge"] == "right_only":
        return "Missing Internally"

    elif abs(row["difference"]) > 0.01:
        return "Mismatch"

    else:
        return "Matched"


result["status"] = result.apply(
    check_status, axis=1
)

# Step 7: Display report
print("\nCASH RECONCILIATION REPORT")
print("--------------------------")

print(result[
    ["trade_id", "cash_impact",
     "bank_amount", "difference", "status"]
].to_string(index=False))

# Step 8: Save reconciliation report
result.drop(columns=["_merge"]).to_csv(
    "reports/cash_reconciliation_report.csv",
    index=False
)

print("\nReconciliation report generated!")
