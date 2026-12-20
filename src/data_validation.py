
import pandas as pd


def validate_dataframe(
    df,
    dataset_name,
    required_columns=None,
    duplicate_keys=None,
    numeric_columns=None,
    positive_columns=None,
    non_negative_columns=None,
    date_columns=None,
    allowed_values=None,
    date_order=None
):
    """
    Fund Accounting Data Validation Engine.

    Checks data quality, financial values,
    duplicate records, dates and transaction rules.

    Original DataFrame is never modified.
    """

    required_columns = required_columns or []
    numeric_columns = numeric_columns or []
    positive_columns = positive_columns or []
    non_negative_columns = non_negative_columns or []
    date_columns = date_columns or []
    allowed_values = allowed_values or {}

    results = []

    def add_result(check, status, count, details):
        results.append({
            "Dataset": dataset_name,
            "Validation": check,
            "Status": status,
            "Issue Count": int(count),
            "Details": details
        })

    # 1. Dataset availability
    if df.empty:
        add_result(
            "Dataset availability",
            "FAIL",
            1,
            "Dataset is empty or unavailable."
        )
        return pd.DataFrame(results)

    add_result(
        "Dataset availability",
        "PASS",
        0,
        f"{len(df)} records loaded."
    )

    # 2. Column names
    blank_columns = [
        col for col in df.columns
        if str(col).strip() == ""
    ]

    add_result(
        "Column names",
        "FAIL" if blank_columns else "PASS",
        len(blank_columns),
        str(blank_columns) if blank_columns
        else "All column names are valid."
    )

    # 3. Required columns
    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    add_result(
        "Required columns",
        "FAIL" if missing_columns else "PASS",
        len(missing_columns),
        str(missing_columns) if missing_columns
        else "All required columns exist."
    )

    # Stop field-level checks if required columns are missing
    if missing_columns:
        return pd.DataFrame(results)

    # 4. Missing values
    missing_count = int(df.isnull().sum().sum())

    add_result(
        "Missing values",
        "WARNING" if missing_count else "PASS",
        missing_count,
        f"{missing_count} missing cell(s) detected."
    )

    # 5. Duplicate records / keys
    if duplicate_keys:
        if all(col in df.columns for col in duplicate_keys):
            duplicate_count = int(
                df.duplicated(subset=duplicate_keys).sum()
            )
            details = f"Duplicate keys: {duplicate_keys}"
        else:
            duplicate_count = 0
            details = "Duplicate key columns unavailable."
    else:
        duplicate_count = int(df.duplicated().sum())
        details = "Checked complete rows."

    add_result(
        "Duplicate records",
        "FAIL" if duplicate_count else "PASS",
        duplicate_count,
        details
    )

    # 6. Numeric validation
    all_numeric = set(
        numeric_columns + positive_columns + non_negative_columns
    )

    for column in all_numeric:

        if column not in df.columns:
            add_result(
                f"Numeric check: {column}",
                "FAIL",
                1,
                "Expected numeric column is missing."
            )
            continue

        converted = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        invalid_count = int(
            (df[column].notna() & converted.isna()).sum()
        )

        add_result(
            f"Numeric check: {column}",
            "FAIL" if invalid_count else "PASS",
            invalid_count,
            f"{invalid_count} invalid numeric value(s)."
        )

        # Positive values: quantity, price, market price
        if column in positive_columns:
            negative_or_zero = int(
                (converted.notna() & (converted <= 0)).sum()
            )

            add_result(
                f"Positive value check: {column}",
                "FAIL" if negative_or_zero else "PASS",
                negative_or_zero,
                "Values must be greater than zero."
            )

        # Non-negative values: brokerage, etc.
        if column in non_negative_columns:
            negative_count = int(
                (converted.notna() & (converted < 0)).sum()
            )

            add_result(
                f"Non-negative check: {column}",
                "FAIL" if negative_count else "PASS",
                negative_count,
                "Negative values are not permitted."
            )

    # 7. Date validation
    parsed_dates = {}

    for column in date_columns:

        if column not in df.columns:
            add_result(
                f"Date check: {column}",
                "FAIL",
                1,
                "Expected date column is missing."
            )
            continue

        parsed = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        invalid_dates = int(
            (df[column].notna() & parsed.isna()).sum()
        )

        parsed_dates[column] = parsed

        add_result(
            f"Date check: {column}",
            "FAIL" if invalid_dates else "PASS",
            invalid_dates,
            f"{invalid_dates} invalid date value(s)."
        )

    # 8. Date sequence validation
    if date_order:
        start_col, end_col = date_order

        if start_col in parsed_dates and end_col in parsed_dates:

            invalid_sequence = (
                parsed_dates[start_col].notna()
                & parsed_dates[end_col].notna()
                & (
                    parsed_dates[end_col]
                    < parsed_dates[start_col]
                )
            )

            count = int(invalid_sequence.sum())

            add_result(
                "Date sequence",
                "FAIL" if count else "PASS",
                count,
                f"{count} record(s) have an invalid date sequence."
            )

    # 9. Allowed values
    for column, allowed in allowed_values.items():

        if column not in df.columns:
            add_result(
                f"Allowed values: {column}",
                "FAIL",
                1,
                "Expected column is missing."
            )
            continue

        valid_values = [str(x).upper() for x in allowed]

        invalid_mask = (
            df[column].notna()
            & ~df[column].astype(str).str.strip().str.upper().isin(
                valid_values
            )
        )

        count = int(invalid_mask.sum())

        add_result(
            f"Allowed values: {column}",
            "FAIL" if count else "PASS",
            count,
            f"Permitted values: {allowed}"
        )

    return pd.DataFrame(results)


# TRADE VALIDATION
def validate_trades(df):

    return validate_dataframe(
        df,
        dataset_name="Trades",
        required_columns=[
            "trade_id",
            "trade_date",
            "settlement_date",
            "security",
            "trade_type",
            "quantity",
            "price",
            "brokerage"
        ],
        duplicate_keys=["trade_id"],
        numeric_columns=[
            "quantity",
            "price",
            "brokerage"
        ],
        positive_columns=[
            "quantity",
            "price"
        ],
        non_negative_columns=[
            "brokerage"
        ],
        date_columns=[
            "trade_date",
            "settlement_date"
        ],
        allowed_values={
            "trade_type": ["BUY", "SELL"]
        },
        date_order=(
            "trade_date",
            "settlement_date"
        )
    )


# POSITION VALIDATION
def validate_positions(df, dataset_name="Positions"):

    return validate_dataframe(
        df,
        dataset_name=dataset_name,
        required_columns=["security", "quantity"],
        duplicate_keys=["security"],
        numeric_columns=["quantity"],
        positive_columns=["quantity"]
    )


# NAV INPUT VALIDATION
def validate_nav_inputs(df):

    return validate_dataframe(
        df,
        dataset_name="NAV Inputs",
        required_columns=[
            "security",
            "quantity",
            "market_price"
        ],
        duplicate_keys=["security"],
        numeric_columns=[
            "quantity",
            "market_price"
        ],
        positive_columns=[
            "quantity",
            "market_price"
        ]
    )


# BANK STATEMENT VALIDATION
def validate_bank_statement(df):

    return validate_dataframe(
        df,
        dataset_name="Bank Statement",
        required_columns=[
            "trade_id",
            "bank_amount"
        ],
        numeric_columns=["bank_amount"]
    )
