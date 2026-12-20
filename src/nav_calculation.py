from pathlib import Path
import pandas as pd

# ============================================================
# FUND NAV CALCULATION ENGINE - EDUCATIONAL SAMPLE
# Reads portfolio holdings from data/nav_inputs.csv and writes:
#   reports/nav_holdings_report.csv
#   reports/nav_summary.csv
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"
INPUT_FILE = DATA_DIR / "nav_inputs.csv"

# Demo fund-level assumptions. Change these for a different sample fund.
FUND_NAME = "Growth Equity Fund"
CASH_BALANCE = 200000.00
OTHER_ASSETS = 25000.00
LIABILITIES = 50000.00
UNITS_OUTSTANDING = 100000.00


def main() -> None:
    print("=" * 44)
    print("          FUND NAV CALCULATION")
    print("=" * 44)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"NAV input file not found: {INPUT_FILE}. "
            "Create data/nav_inputs.csv before running the calculator."
        )

    holdings = pd.read_csv(INPUT_FILE)
    required_columns = ["security", "quantity", "market_price"]

    if holdings.empty:
        raise ValueError("Portfolio holdings file is empty.")

    missing_columns = [col for col in required_columns if col not in holdings.columns]
    if missing_columns:
        raise ValueError(f"Required columns are missing: {missing_columns}")

    if holdings["security"].isna().any() or holdings["security"].astype(str).str.strip().eq("").any():
        raise ValueError("Security names cannot be blank.")

    for column in ["quantity", "market_price"]:
        holdings[column] = pd.to_numeric(holdings[column], errors="coerce")
        if holdings[column].isna().any():
            raise ValueError(f"Column '{column}' contains missing or non-numeric values.")

    if (holdings["quantity"] < 0).any():
        raise ValueError("Negative security quantities are not allowed in this sample model.")
    if (holdings["market_price"] < 0).any():
        raise ValueError("Negative market prices are not allowed.")
    if UNITS_OUTSTANDING <= 0:
        raise ValueError("Units outstanding must be greater than zero.")
    if min(CASH_BALANCE, OTHER_ASSETS, LIABILITIES) < 0:
        raise ValueError("Cash, other assets and liabilities must not be negative.")

    # Security-level valuation
    holdings["market_value"] = holdings["quantity"] * holdings["market_price"]
    total_investment = float(holdings["market_value"].sum())

    # Fund-level NAV calculation
    total_assets = total_investment + CASH_BALANCE + OTHER_ASSETS
    net_asset_value = total_assets - LIABILITIES
    nav_per_unit = net_asset_value / UNITS_OUTSTANDING

    summary = pd.DataFrame([{
        "fund_name": FUND_NAME,
        "total_investment": total_investment,
        "cash_balance": CASH_BALANCE,
        "other_assets": OTHER_ASSETS,
        "total_assets": total_assets,
        "liabilities": LIABILITIES,
        "net_asset_value": net_asset_value,
        "units_outstanding": UNITS_OUTSTANDING,
        "nav_per_unit": nav_per_unit,
    }])

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    holdings.to_csv(REPORT_DIR / "nav_holdings_report.csv", index=False)
    summary.to_csv(REPORT_DIR / "nav_summary.csv", index=False)

    print(f"Fund name: {FUND_NAME}")
    print("\nPortfolio holdings:")
    print(holdings.to_string(index=False))
    print(f"\nTotal investment: ₹{total_investment:,.2f}")
    print(f"Cash balance: ₹{CASH_BALANCE:,.2f}")
    print(f"Other assets: ₹{OTHER_ASSETS:,.2f}")
    print(f"Total assets: ₹{total_assets:,.2f}")
    print(f"Liabilities: ₹{LIABILITIES:,.2f}")
    print(f"NET ASSET VALUE: ₹{net_asset_value:,.2f}")
    print(f"NAV PER UNIT: ₹{nav_per_unit:,.4f}")
    print("\nNAV reports generated:")
    print(REPORT_DIR / "nav_summary.csv")
    print(REPORT_DIR / "nav_holdings_report.csv")


if __name__ == "__main__":
    main()
