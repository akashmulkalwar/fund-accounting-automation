
import pandas as pd
import os

print("====================================")
print("       FUND NAV CALCULATION")
print("====================================")

# Step 1: Fund financial information
fund_name = "Growth Equity Fund"

cash_balance = 200000
other_assets = 25000
liabilities = 50000
units_outstanding = 100000

# Step 2: Read portfolio holdings
file_path = "data/nav_inputs.csv"

holdings = pd.read_csv(file_path)

# Step 3: Validate input data
required_columns = ["security", "quantity", "market_price"]

if holdings.empty:
    raise ValueError("Portfolio holdings file is empty.")

if not all(column in holdings.columns for column in required_columns):
    raise ValueError("Required columns are missing.")

if holdings[required_columns].isnull().any().any():
    raise ValueError("Missing values found in input data.")

if (holdings["quantity"] < 0).any() or (holdings["market_price"] < 0).any():
    raise ValueError("Negative quantity or market price found.")

if units_outstanding <= 0:
    raise ValueError("Units outstanding must be positive.")

# Step 4: Calculate market value
holdings["market_value"] = (
    holdings["quantity"] * holdings["market_price"]
)

total_investment = holdings["market_value"].sum()

# Step 5: Calculate total assets
total_assets = (
    total_investment + cash_balance + other_assets
)

# Step 6: Calculate NAV
nav = total_assets - liabilities

# Step 7: Calculate NAV per unit
nav_per_unit = nav / units_outstanding

# Step 8: Display results
print("\nFund Name:", fund_name)
print("\nPortfolio Holdings:")
print(holdings.to_string(index=False))

print("\nTotal Investment:", total_investment)
print("Cash Balance:", cash_balance)
print("Other Assets:", other_assets)
print("Total Assets:", total_assets)
print("Liabilities:", liabilities)

print("\nNET ASSET VALUE:", nav)
print("NAV PER UNIT:", round(nav_per_unit, 4))

# Step 9: Save reports
os.makedirs("reports", exist_ok=True)

holdings.to_csv(
    "reports/nav_holdings_report.csv",
    index=False
)

summary = pd.DataFrame([{
    "fund_name": fund_name,
    "total_investment": total_investment,
    "cash_balance": cash_balance,
    "other_assets": other_assets,
    "total_assets": total_assets,
    "liabilities": liabilities,
    "net_asset_value": nav,
    "units_outstanding": units_outstanding,
    "nav_per_unit": nav_per_unit
}])

summary.to_csv(
    "reports/nav_summary.csv",
    index=False
)

print("\nNAV reports generated successfully!")
