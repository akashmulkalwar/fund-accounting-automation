
import pandas as pd

# Step 1: Read transaction data
trades = pd.read_csv("data/trades.csv")

# Step 2: Calculate gross transaction value
trades["gross_value"] = (
    trades["quantity"] * trades["price"]
)

# Step 3: Calculate net cash impact
trades["cash_impact"] = 0.0

buy = trades["trade_type"] == "BUY"
sell = trades["trade_type"] == "SELL"

trades.loc[buy, "cash_impact"] = -(
    trades.loc[buy, "gross_value"]
    + trades.loc[buy, "brokerage"]
)

trades.loc[sell, "cash_impact"] = (
    trades.loc[sell, "gross_value"]
    - trades.loc[sell, "brokerage"]
)

# Step 4: Display processed transactions
print("\nPROCESSED TRADE REPORT")
print("----------------------")

print(trades[
    ["trade_id", "security", "trade_type",
     "gross_value", "brokerage", "cash_impact"]
])

# Step 5: Calculate total cash impact
total_cash_impact = trades["cash_impact"].sum()

print("\nTotal Cash Impact:", total_cash_impact)

# Step 6: Save processed data
trades.to_csv("reports/processed_trades.csv", index=False)

print("\nReport successfully generated!")
