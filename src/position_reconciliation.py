
import pandas as pd

# Step 1: Read internal investment records
internal = pd.read_csv("data/internal_positions.csv")

# Step 2: Read custodian records
custodian = pd.read_csv("data/custodian_positions.csv")

# Step 3: Compare both datasets
result = pd.merge(
    internal,
    custodian,
    on="security",
    how="outer",
    suffixes=("_internal", "_custodian"),
    indicator=True
)

# Step 4: Calculate quantity difference
result["quantity_internal"] = (
    result["quantity_internal"].fillna(0)
)

result["quantity_custodian"] = (
    result["quantity_custodian"].fillna(0)
)

result["difference"] = (
    result["quantity_custodian"]
    - result["quantity_internal"]
)

# Step 5: Identify reconciliation status
def check_status(row):

    if row["_merge"] == "left_only":
        return "Missing in Custodian"

    elif row["_merge"] == "right_only":
        return "Missing Internally"

    elif row["difference"] != 0:
        return "Quantity Mismatch"

    else:
        return "Matched"


result["status"] = result.apply(
    check_status, axis=1
)

# Step 6: Display results
print("\nPOSITION RECONCILIATION REPORT")
print("--------------------------------")

print(result[
    ["security", "quantity_internal",
     "quantity_custodian", "difference", "status"]
].to_string(index=False))

# Step 7: Save report
result.drop(columns=["_merge"]).to_csv(
    "reports/position_reconciliation_report.csv",
    index=False
)

print("\nPosition reconciliation report generated!")
