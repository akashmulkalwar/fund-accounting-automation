
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_validation import validate_trades


def sample_trades():
    return pd.DataFrame([
        {
            "trade_id": "T001",
            "trade_date": "2026-12-01",
            "settlement_date": "2026-12-03",
            "security": "INFOSYS",
            "trade_type": "BUY",
            "quantity": 100,
            "price": 1500,
            "brokerage": 150
        },
        {
            "trade_id": "T001",
            "trade_date": "2026-12-01",
            "settlement_date": "2026-11-30",
            "security": "TCS",
            "trade_type": "INVALID",
            "quantity": -50,
            "price": 0,
            "brokerage": -20
        }
    ])


def test_validate_trades_returns_dataframe():
    report = validate_trades(sample_trades())

    assert isinstance(report, pd.DataFrame)
    assert not report.empty


def test_validate_trades_detects_duplicate_trade_id():
    report = validate_trades(sample_trades())

    duplicate_check = report[
        report["Validation"] == "Duplicate records"
    ]

    assert not duplicate_check.empty
    assert duplicate_check.iloc[0]["Status"] == "FAIL"


def test_validate_trades_detects_invalid_trade_values():
    report = validate_trades(sample_trades())

    failed_checks = report[report["Status"] == "FAIL"]

    assert not failed_checks.empty
