import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from src.data_validation import (
    validate_trades,
    validate_positions,
    validate_nav_inputs,
    validate_bank_statement
)
# ============================================================
# FUND ACCOUNTING & RECONCILIATION | INSTITUTIONAL DASHBOARD
# Built around the existing project data/report structure.
# ============================================================

st.set_page_config(
    page_title="Fund Accounting | Operations Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

# ---------- Theme ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f4f7fb; }
    [data-testid="stHeader"] { background: rgba(244,247,251,0.92); }
    [data-testid="stSidebar"] { background: #101d33; }
    [data-testid="stSidebar"] * { color: #e7edf7 !important; }
    .hero {
        background: linear-gradient(115deg, #10223f 0%, #173b64 62%, #1b5275 100%);
        padding: 26px 30px; border-radius: 16px; color: white;
        margin: 4px 0 22px 0; box-shadow: 0 8px 24px rgba(16,34,63,.14);
    }
    .hero h1 { color: white; font-size: 28px; margin: 0 0 5px 0; }
    .hero p { color: #c8d8ea; margin: 0; font-size: 13px; }
    .section-title { color: #142b49; font-size: 19px; font-weight: 700; margin: 8px 0 12px; }
    .subtle { color: #68788d; font-size: 12px; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e4eaf2; padding: 15px 17px;
        border-radius: 12px; box-shadow: 0 2px 8px rgba(20,43,73,.04);
    }
    div[data-testid="stMetricLabel"] { color: #63748a; }
    div[data-testid="stMetricValue"] { color: #142b49; }
    div[data-testid="stDataFrame"] {
        border: 1px solid #e4eaf2; border-radius: 10px; overflow: hidden;
    }
    .status-pill {
        display: inline-block; padding: 4px 9px; border-radius: 20px;
        background: #e8f4ee; color: #17643d; font-size: 11px; font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Helpers ----------
def load_csv(folder: Path, filename: str) -> pd.DataFrame:
    path = folder / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
        return pd.DataFrame()


def numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    if df.empty or column not in df.columns:
        return pd.Series(dtype="float64")
    return pd.to_numeric(df[column], errors="coerce")


def status_counts(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "status" not in df.columns:
        return pd.DataFrame(columns=["Status", "Count"])
    out = df["status"].fillna("Unknown").astype(str).str.strip().value_counts()
    return out.rename_axis("Status").reset_index(name="Count")


def money(value) -> str:
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return "—"


def filter_table(df: pd.DataFrame, date_col: str | None, security_col: str | None, key: str):
    filtered = df.copy()
    with st.expander("Filter this table", expanded=False):
        c1, c2 = st.columns(2)
        if security_col and security_col in filtered.columns:
            values = sorted(filtered[security_col].dropna().astype(str).unique().tolist())
            selected = c1.multiselect("Security", values, key=f"{key}_security")
            if selected:
                filtered = filtered[filtered[security_col].astype(str).isin(selected)]
        if date_col and date_col in filtered.columns:
            dates = pd.to_datetime(filtered[date_col], errors="coerce").dropna()
            if not dates.empty:
                min_d, max_d = dates.min().date(), dates.max().date()
                selected_dates = c2.date_input(
                    "Date range", value=(min_d, max_d), min_value=min_d,
                    max_value=max_d, key=f"{key}_dates"
                )
                if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
                    start, end = selected_dates
                    parsed = pd.to_datetime(filtered[date_col], errors="coerce").dt.date
                    filtered = filtered[(parsed >= start) & (parsed <= end)]
    return filtered


# ---------- Load existing project outputs ----------
trades = load_csv(DATA_DIR, "trades.csv")
processed = load_csv(REPORT_DIR, "processed_trades.csv")
cash = load_csv(REPORT_DIR, "cash_reconciliation_report.csv")
positions = load_csv(REPORT_DIR, "position_reconciliation_report.csv")
exceptions = load_csv(REPORT_DIR, "exception_report.csv")
# NAV calculator outputs nav_summary.csv and nav_holdings_report.csv.
# Keep nav_report.csv as a legacy fallback for older project versions.
nav_summary = load_csv(REPORT_DIR, "nav_summary.csv")
if nav_summary.empty:
    nav_summary = load_csv(REPORT_DIR, "nav_report.csv")
nav_holdings = load_csv(REPORT_DIR, "nav_holdings_report.csv")
nav_inputs = load_csv(DATA_DIR, "nav_inputs.csv")
bank_statement = load_csv(DATA_DIR, "bank_statement.csv")
custodian_positions = load_csv(DATA_DIR, "custodian_positions.csv")
internal_positions = load_csv(DATA_DIR, "internal_positions.csv")
trade_view = processed if not processed.empty else trades

# ---------- Sidebar ----------
st.sidebar.markdown("## FUND OPERATIONS")
st.sidebar.caption("Portfolio administration workspace")
page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Executive Overview",
        "Trade Processing",
        "Cash Reconciliation",
        "Position Reconciliation",
        "NAV & Valuation",
        "Exception Management",
        "Data & Reports",
    ],
)
st.sidebar.divider()
st.sidebar.caption("DATA SOURCES")
for label, df in [
    ("Trades", trades), ("Processed trades", processed), ("Cash report", cash),
    ("Position report", positions), ("Exception report", exceptions),
    ("NAV summary", nav_summary), ("NAV holdings", nav_holdings),
]:
    st.sidebar.markdown(f"• {label}: {'Loaded' if not df.empty else 'Not found'}")
st.sidebar.caption("Local CSV files • Streamlit • Pandas • Plotly")

# ---------- Header ----------
st.markdown(
    """
    <div class="hero">
      <h1>Fund Accounting & Reconciliation</h1>
      <p>Institutional operations dashboard · Trade lifecycle · Cash & position controls · NAV oversight</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Shared calculations ----------
total_trades = len(trade_view)
cash_status = status_counts(cash)
position_status = status_counts(positions)
cash_matched = int((cash["status"].astype(str).str.lower() == "matched").sum()) if "status" in cash.columns else 0
position_matched = int((positions["status"].astype(str).str.lower() == "matched").sum()) if "status" in positions.columns else 0
exception_count = (
    int(
        (
            exceptions["status"]
            .astype(str)
            .str.strip()
            .str.lower() == "open"
        ).sum()
    )
    if "status" in exceptions.columns else 0
)

if page == "Executive Overview":
    st.markdown('<div class="section-title">Executive overview</div>', unsafe_allow_html=True)
    st.caption("A consolidated view of operational activity based only on the project CSV outputs.")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total trades", f"{total_trades:,}")
    k2.metric("Cash matched", f"{cash_matched:,}", help="Rows marked Matched in the cash reconciliation report.")
    k3.metric("Positions matched", f"{position_matched:,}", help="Rows marked Matched in the position reconciliation report.")
    k4.metric("Open exceptions", f"{exception_count:,}")

    st.markdown("")


    left, right = st.columns([1.15, 0.85], gap="large")

    # LEFT COLUMN
    with left:
        st.markdown("**Trade activity**")

        if not trade_view.empty:

            if "trade_type" in trade_view.columns:
                counts = (
                    trade_view["trade_type"]
                    .fillna("Unknown")
                    .astype(str)
                    .value_counts()
                    .rename_axis("Trade type")
                    .reset_index(name="Count")
                )

                fig = px.bar(
                    counts,
                    x="Trade type",
                    y="Count",
                    color="Trade type",
                    text="Count",
                    title="Trades by transaction type"
                )

                fig.update_layout(
                    showlegend=False,
                    margin=dict(l=10, r=10, t=55, b=10),
                    paper_bgcolor="white",
                    plot_bgcolor="white"
                )

                st.plotly_chart(fig, width="stretch")

            elif "security" in trade_view.columns:
                counts = (
                    trade_view["security"]
                    .astype(str)
                    .value_counts()
                    .rename_axis("Security")
                    .reset_index(name="Count")
                )

                fig = px.bar(
                    counts,
                    x="Security",
                    y="Count",
                    text="Count",
                    title="Trades by security"
                )

                fig.update_layout(
                    margin=dict(l=10, r=10, t=55, b=10),
                    paper_bgcolor="white",
                    plot_bgcolor="white"
                )

                st.plotly_chart(fig, width="stretch")

            else:
                st.info(
                    "Trade data is loaded. Add a trade_type or security column for the activity chart."
                )

        else:
            st.info("No trade records are available yet.")

    # RIGHT COLUMN
    with right:
        st.markdown("**Reconciliation status**")

        status_frames = []

        for name, frame in [
            ("Cash", cash_status),
            ("Positions", position_status)
        ]:
            if not frame.empty:
                temp = frame.copy()
                temp["Control"] = name
                status_frames.append(temp)

        if status_frames:
            combined = pd.concat(status_frames, ignore_index=True)

            fig = px.bar(
                combined,
                x="Control",
                y="Count",
                color="Status",
                barmode="group",
                title="Matched and unmatched records"
            )

            fig.update_layout(
                margin=dict(l=10, r=10, t=55, b=10),
                paper_bgcolor="white",
                plot_bgcolor="white"
            )

            st.plotly_chart(fig, width="stretch")

        else:
            st.info("No reconciliation records available.")

    # LATEST PROCESSED TRADES
    st.markdown("**Latest processed trades**")

    if not trade_view.empty:
        st.dataframe(
            trade_view.tail(8),
            width="stretch",
            hide_index=True
        )
    else:
        st.info("Trade report not found.")


# TRADE PROCESSING MODULE
elif page == "Trade Processing":

    st.markdown(
        '<div class="section-title">Trade processing</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Processed trade records take priority; raw trades are shown when no processed report exists."
    )

    if not trade_view.empty:

        date_col = "trade_date" if "trade_date" in trade_view.columns else None
        security_col = "security" if "security" in trade_view.columns else None

        view = filter_table(
            trade_view, date_col, security_col, "trades"
        )

        value_col = "gross_value" if "gross_value" in view.columns else None

        a, b, c = st.columns(3)

        a.metric("Records displayed", len(view))

        if value_col:
            b.metric(
                "Gross trade value",
                money(numeric_series(view, value_col).sum())
            )

        if "trade_type" in view.columns:
            c.metric("Trade types", view["trade_type"].nunique())

        st.dataframe(view, width="stretch", hide_index=True)

        st.download_button(
            "Download trade data (CSV)",
            view.to_csv(index=False).encode("utf-8"),
            "trade_data.csv",
            "text/csv"
        )

    else:
        st.info(
            "Trade data is not available. Check data/trades.csv or reports/processed_trades.csv."
        )


# CASH RECONCILIATION MODULE
elif page == "Cash Reconciliation":

    st.markdown(
        '<div class="section-title">Cash reconciliation</div>',
        unsafe_allow_html=True
    )

    if not cash.empty:

        if not cash_status.empty:

            total = int(cash_status["Count"].sum())
            matched_pct = (cash_matched / total * 100) if total else 0

            a, b, c = st.columns(3)

            a.metric("Cash records", total)
            b.metric("Matched", cash_matched)
            c.metric("Match rate", f"{matched_pct:.1f}%")

            fig = px.pie(
                cash_status,
                names="Status",
                values="Count",
                hole=0.58,
                title="Cash reconciliation breakdown"
            )

            fig.update_layout(
                margin=dict(l=10, r=10, t=55, b=10),
                paper_bgcolor="white"
            )

            st.plotly_chart(fig, width="stretch")

        st.dataframe(cash, width="stretch", hide_index=True)

        st.download_button(
            "Download cash report (CSV)",
            cash.to_csv(index=False).encode("utf-8"),
            "cash_reconciliation_report.csv",
            "text/csv"
        )

    else:
        st.warning(
            "Cash reconciliation report not found in reports/cash_reconciliation_report.csv."
        )


# POSITION RECONCILIATION MODULE

elif page == "Position Reconciliation":
    st.markdown(
        '<div class="section-title">Position reconciliation</div>',
        unsafe_allow_html=True
    )

    if not positions.empty:

        if not position_status.empty:
            total = int(position_status["Count"].sum())
            matched_pct = (
                position_matched / total * 100
            ) if total else 0

            a, b, c = st.columns(3)
            a.metric("Position records", total)
            b.metric("Matched", position_matched)
            c.metric("Match rate", f"{matched_pct:.1f}%")

            fig = px.bar(
                position_status,
                x="Status",
                y="Count",
                color="Status",
                text="Count",
                title="Position reconciliation status"
            )

            fig.update_layout(
                showlegend=False,
                margin=dict(l=10, r=10, t=55, b=10),
                paper_bgcolor="white",
                plot_bgcolor="white"
            )

            st.plotly_chart(fig, width="stretch")

        st.dataframe(
            positions,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download position report (CSV)",
            positions.to_csv(index=False).encode("utf-8"),
            "position_reconciliation_report.csv",
            "text/csv"
        )

    else:
        st.warning(
            "Position reconciliation report not found in reports/position_reconciliation_report.csv."
        )

    # NAV & VALUATION MODULE
elif page == "NAV & Valuation":
    st.markdown(
        '<div class="section-title">NAV & valuation</div>',
        unsafe_allow_html=True
    )
    st.caption(
        "Fund valuation summary calculated from the project holdings and the demo fund-level assumptions."
    )

    if not nav_summary.empty:
        summary_row = nav_summary.iloc[0]

        def nav_number(field):
            value = pd.to_numeric(
                pd.Series([summary_row.get(field)]), errors="coerce"
            ).iloc[0]
            return float(value) if pd.notna(value) else 0.0

        fund_name = str(summary_row.get("fund_name", "Fund"))
        total_investment = nav_number("total_investment")
        cash_balance = nav_number("cash_balance")
        other_assets = nav_number("other_assets")
        total_assets = nav_number("total_assets")
        liabilities = nav_number("liabilities")
        net_asset_value = nav_number("net_asset_value")
        units_outstanding = nav_number("units_outstanding")
        nav_per_unit = nav_number("nav_per_unit")

        st.markdown(f"**Fund:** {fund_name}")

        row1 = st.columns(4)
        row1[0].metric("Investment value", money(total_investment))
        row1[1].metric("Total assets", money(total_assets))
        row1[2].metric("Total liabilities", money(liabilities))
        row1[3].metric("Net asset value", money(net_asset_value))

        row2 = st.columns(2)
        row2[0].metric("Units outstanding", f"{units_outstanding:,.2f}")
        row2[1].metric("NAV per unit", f"₹{nav_per_unit:,.4f}")

        st.markdown("**Asset composition**")
        asset_breakdown = pd.DataFrame(
            {
                "Asset class": ["Investment portfolio", "Cash", "Other assets"],
                "Amount": [total_investment, cash_balance, other_assets],
            }
        )
        asset_breakdown = asset_breakdown[asset_breakdown["Amount"] > 0]

        left, right = st.columns([1.1, 0.9], gap="large")
        with left:
            if not asset_breakdown.empty:
                fig_assets = px.pie(
                    asset_breakdown,
                    names="Asset class",
                    values="Amount",
                    hole=0.55,
                    title="Fund asset allocation"
                )
                fig_assets.update_layout(
                    margin=dict(l=10, r=10, t=55, b=10),
                    paper_bgcolor="white"
                )
                st.plotly_chart(fig_assets, width="stretch")
            else:
                st.info("No positive asset balances are available to chart.")

        with right:
            st.markdown("**NAV calculation breakdown**")
            breakdown = pd.DataFrame(
                [
                    {"Particulars": "Investment portfolio", "Amount": total_investment},
                    {"Particulars": "Cash balance", "Amount": cash_balance},
                    {"Particulars": "Other assets", "Amount": other_assets},
                    {"Particulars": "Total assets", "Amount": total_assets},
                    {"Particulars": "Less: liabilities", "Amount": -liabilities},
                    {"Particulars": "Net asset value", "Amount": net_asset_value},
                ]
            )
            st.dataframe(breakdown, width="stretch", hide_index=True)

        st.markdown("**Portfolio holdings valuation**")
        holdings_view = nav_holdings if not nav_holdings.empty else nav_inputs
        if not holdings_view.empty:
            st.dataframe(holdings_view, width="stretch", hide_index=True)
            st.download_button(
                "Download holdings valuation (CSV)",
                holdings_view.to_csv(index=False).encode("utf-8"),
                "nav_holdings_report.csv",
                "text/csv"
            )
        else:
            st.info("Holdings input/report was not found.")

        st.download_button(
            "Download NAV summary (CSV)",
            nav_summary.to_csv(index=False).encode("utf-8"),
            "nav_summary.csv",
            "text/csv"
        )

        st.info(
            "Learning-model note: this sample NAV uses the assumptions configured in nav_calculation.py. "
            "A production fund NAV would also require applicable accruals, valuation policies, pricing controls, "
            "FX, corporate actions and fund-specific adjustments."
        )

    else:
        st.warning(
            "NAV summary has not been generated yet. Run the NAV calculation script from the project root: "
            "python src/nav_calculation.py"
        )
        if not nav_inputs.empty:
            st.markdown("**Available portfolio input data**")
            st.dataframe(nav_inputs, width="stretch", hide_index=True)


elif page == "Exception Management":

    st.markdown(
        '<div class="section-title">Exception management</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Monitor, investigate and resolve fund accounting exceptions."
    )
    audit_path = REPORT_DIR / "exception_audit_log.csv"
    if not exceptions.empty:

        # ---------- SUMMARY METRICS ----------
        total = len(exceptions)

        high_count = (
            (exceptions["severity"] == "High").sum()
            if "severity" in exceptions.columns else 0
        )

        medium_count = (
            (exceptions["severity"] == "Medium").sum()
            if "severity" in exceptions.columns else 0
        )

        open_count = (
            (exceptions["status"] == "Open").sum()
            if "status" in exceptions.columns else 0
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total exceptions", total)
        c2.metric("High severity", int(high_count))
        c3.metric("Medium severity", int(medium_count))
        c4.metric("Open exceptions", int(open_count))

        st.divider()

        # ---------- EXCEPTION REGISTER ----------
        st.markdown("**Exception register**")

        st.caption(
            "Update the status and resolution notes directly in the table."
        )

        editable_columns = [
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

        # Keep only columns that exist in the report.
        available_columns = [
            col for col in editable_columns
            if col in exceptions.columns
        ]

        exception_view = exceptions[available_columns].copy()

        # Add resolution date if it does not exist
        if "resolution_date" not in exception_view.columns:
            exception_view["resolution_date"] = ""

        exception_view["resolution_date"] = (
            exception_view["resolution_date"]
            .fillna("")
            .astype(str)
        )
        # ---------- EXCEPTION FILTERS ----------

        st.markdown("**Filter exceptions**")

        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:
            severity_filter = st.selectbox(
                "Severity",
                ["All", "High", "Medium", "Low"],
                key="severity_filter"
            )

        with filter_col2:
            status_filter = st.selectbox(
                "Investigation Status",
                ["All", "Open", "Under Investigation", "Resolved"],
                key="status_filter"
            )

        with filter_col3:
            source_options = ["All"] + sorted(
                exceptions["source"].dropna().astype(str).unique().tolist()
            )

            source_filter = st.selectbox(
                "Exception Source",
                source_options,
                key="source_filter"
            )

        # Apply selected filters
        if severity_filter != "All":
            exception_view = exception_view[
                exception_view["severity"] == severity_filter
            ]

        if status_filter != "All":
            exception_view = exception_view[
                exception_view["status"] == status_filter
            ]

        if source_filter != "All":
            exception_view = exception_view[
                exception_view["source"] == source_filter
            ]

        st.caption(f"Showing {len(exception_view)} exception(s).")


        # Ensure editable text columns have the correct data type
        if "resolution_notes" in exception_view.columns:
            exception_view["resolution_notes"] = (
                exception_view["resolution_notes"]
                .fillna("")
                .astype(str)
            )

        if "status" in exception_view.columns:
            exception_view["status"] = (
                exception_view["status"]
                .fillna("Open")
                .astype(str)
            )

        edited_exceptions = st.data_editor(

            exception_view,
            hide_index=True,
            width="stretch",
            disabled=[
                col for col in exception_view.columns
                if col not in ["status", "resolution_notes"]
            ],
            column_config={
                "status": st.column_config.SelectboxColumn(
                    "Investigation Status",
                    options=["Open", "Under Investigation", "Resolved"],
                    required=True
                ),
                "resolution_notes": st.column_config.TextColumn(
                    "Investigation / Resolution Notes",
                    width="large"
                )
            },
            key="exception_editor"
        )

        st.download_button(
          "Download exception register (CSV)",
           edited_exceptions.to_csv(index=False).encode("utf-8"),
          "exception_register.csv",
          "text/csv"
        )
                # ---------- SAVE CHANGES ----------

        if st.button("Save exception updates", type="primary"):


            today = pd.Timestamp.now().strftime("%Y-%m-%d")
            timestamp = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")

            report_path = REPORT_DIR / "exception_report.csv"

            # Load the complete master exception register
            master_exceptions = pd.read_csv(report_path)

            # Ensure text columns can store blank values and text
            for column in ["status", "resolution_date", "resolution_notes"]:
                if column not in master_exceptions.columns:
                    master_exceptions[column] = ""

                master_exceptions[column] = (
                    master_exceptions[column].fillna("").astype("object")
                )

            audit_entries = []

            # Update only records displayed in the editor
            for _, row in edited_exceptions.iterrows():

                exception_id = str(row["exception_id"])

                mask = (
                    master_exceptions["exception_id"].astype(str)
                    == exception_id
                )

                if not mask.any():
                    continue

                master_index = master_exceptions.index[mask][0]

                old_status = str(master_exceptions.at[master_index, "status"])
                old_notes = str(master_exceptions.at[master_index, "resolution_notes"])
                old_date = str(master_exceptions.at[master_index, "resolution_date"])

                new_status = str(row["status"]).strip()
                new_notes = str(row.get("resolution_notes", "") or "")



                master_exceptions.at[master_index, "status"] = new_status
                master_exceptions.at[master_index, "resolution_notes"] = new_notes

                if new_status == "Resolved":
                    if old_date in ["nan", "None", ""]:
                        new_date = today
                    else:
                        new_date = old_date
                else:
                    new_date = ""

                master_exceptions.at[master_index, "resolution_date"] = new_date


                # Record changes in audit history

                if old_status != new_status:
                    audit_entries.append({
                        "timestamp": timestamp,
                        "exception_id": exception_id,
                        "field_changed": "status",
                        "old_value": old_status,
                        "new_value": new_status,
                        "action": "Status Updated",
                        "old_status": old_status,
                        "new_status": new_status,
                        "old_notes": old_notes,
                        "new_notes": new_notes
                    })

                if old_notes != new_notes:
                    audit_entries.append({
                        "timestamp": timestamp,
                        "exception_id": exception_id,
                        "field_changed": "resolution_notes",
                        "old_value": old_notes,
                        "new_value": new_notes,
                        "action": "Investigation Notes Updated",
                        "old_status": old_status,
                        "new_status": new_status,
                        "old_notes": old_notes,
                        "new_notes": new_notes
                    })

                if old_date != new_date:
                    audit_entries.append({
                        "timestamp": timestamp,
                        "exception_id": exception_id,
                        "field_changed": "resolution_date",
                        "old_value": old_date,
                        "new_value": new_date,
                        "action": "Resolution Date Updated",
                        "old_status": old_status,
                        "new_status": new_status,
                        "old_notes": old_notes,
                        "new_notes": new_notes
                    })




            # Save the complete exception register
            master_exceptions.to_csv(report_path, index=False)

            # Append audit history without deleting previous records
            if audit_entries:
                new_audit = pd.DataFrame(audit_entries)

                if audit_path.exists():
                    existing_audit = pd.read_csv(audit_path)
                    audit_log = pd.concat(
                        [existing_audit, new_audit],
                        ignore_index=True
                    )
                else:
                    audit_log = new_audit

                audit_log.to_csv(audit_path, index=False)

            st.success("Exception updates and audit history saved successfully.")
            st.rerun()

    # ---------- AUDIT HISTORY VIEWER ----------
    st.markdown(
        '<div class="section-title">Audit History Viewer</div>',
        unsafe_allow_html=True
    )
    st.caption("Review historical changes made to exception records.")

    if audit_path.exists():
        audit_history = pd.read_csv(audit_path)

        if not audit_history.empty:
            audit_history["timestamp"] = pd.to_datetime(
                audit_history["timestamp"],
                errors="coerce"
            )

            audit_history = audit_history.sort_values(
                "timestamp",
                ascending=False
            )

            total_changes = len(audit_history)
            status_updates = (
                audit_history["field_changed"].astype(str) == "status"
            ).sum()
            notes_updates = (
                audit_history["field_changed"].astype(str) == "resolution_notes"
            ).sum()
            resolution_updates = (
                audit_history["field_changed"].astype(str) == "resolution_date"
            ).sum()

            st.markdown("### Audit Summary")
            metric1, metric2, metric3, metric4 = st.columns(4)

            metric1.metric("Total Changes", total_changes)
            metric2.metric("Status Updates", int(status_updates))
            metric3.metric("Notes Updates", int(notes_updates))
            metric4.metric("Resolution Updates", int(resolution_updates))

            col1, col2 = st.columns(2)

            with col1:
                exception_options = ["All"] + sorted(
                    audit_history["exception_id"]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                selected_exception = st.selectbox(
                    "Filter by Exception ID",
                    exception_options,
                    key="audit_exception_filter"
                )

            with col2:
                action_options = ["All"] + sorted(
                    audit_history["field_changed"]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                selected_action = st.selectbox(
                    "Filter by Change Type",
                    action_options,
                    key="audit_action_filter"
                )

            filtered_audit = audit_history.copy()

            if selected_exception != "All":
                filtered_audit = filtered_audit[
                    filtered_audit["exception_id"].astype(str)
                    == selected_exception
                ]

            if selected_action != "All":
                filtered_audit = filtered_audit[
                    filtered_audit["field_changed"].astype(str)
                    == selected_action
                ]

            display_columns = [
                "timestamp",
                "exception_id",
                "action",
                "field_changed",
                "old_value",
                "new_value"
            ]

            display_columns = [
                column for column in display_columns
                if column in filtered_audit.columns
            ]

            st.dataframe(
                filtered_audit[display_columns],
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Showing {len(filtered_audit)} audit record(s)."
            )

        else:
            st.info("No audit history records are available yet.")

    else:
        st.info("Audit history file has not been created yet.")




elif page == "Data & Reports":
    st.markdown(
        '<div class="section-title">Data & report centre</div>',
        unsafe_allow_html=True
    )
    st.caption("A quick inventory of the CSV files used by this dashboard.")


    # ---------- CSV INVENTORY ----------
    inventory = []

    for label, folder, filename, frame in [
            ("Raw trades", "data", "trades.csv", trades),
            ("NAV inputs", "data", "nav_inputs.csv", nav_inputs),
            ("Bank statement", "data", "bank_statement.csv", bank_statement),
            ("Custodian positions", "data", "custodian_positions.csv", custodian_positions),
            ("Internal positions", "data", "internal_positions.csv", internal_positions),
            ("Processed trades", "reports", "processed_trades.csv", processed),
            ("Cash reconciliation", "reports", "cash_reconciliation_report.csv", cash),
            ("Position reconciliation", "reports", "position_reconciliation_report.csv", positions),
            ("Exception report", "reports", "exception_report.csv", exceptions),
            ("NAV summary", "reports", "nav_summary.csv", nav_summary),
            ("NAV holdings valuation", "reports", "nav_holdings_report.csv", nav_holdings),
        ]:
            path = BASE_DIR / folder / filename
            inventory.append({
                "Dataset": label,
                "File": f"{folder}/{filename}",
                "Status": "Available" if path.exists() and not frame.empty else "Missing or empty",
                "Rows": len(frame),
                "Columns": len(frame.columns),
            })

    st.dataframe(pd.DataFrame(inventory), width="stretch", hide_index=True)

        # ---------- DATA VALIDATION ----------
    st.divider()
    st.markdown("**Data quality & validation**")
    st.caption(
            "Automated checks for missing values, duplicate records, "
            "invalid numbers, dates and permitted transaction values."
        )

    validation_reports = [
            validate_trades(trades),
            validate_nav_inputs(nav_inputs),
            validate_positions(custodian_positions, "Custodian Positions"),
            validate_positions(internal_positions, "Internal Positions"),
            validate_bank_statement(bank_statement),
        ]

    validation_report = pd.concat(
            validation_reports,
            ignore_index=True
        )

    total_checks = len(validation_report)
    failed_checks = int(
            (validation_report["Status"] == "FAIL").sum()
        )
    warning_checks = int(
            (validation_report["Status"] == "WARNING").sum()
        )
    passed_checks = int(
            (validation_report["Status"] == "PASS").sum()
        )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total checks", total_checks)
    col2.metric("Passed", passed_checks)
    col3.metric("Failed", failed_checks)
    col4.metric("Warnings", warning_checks)

    if failed_checks > 0:
            st.error(f"{failed_checks} validation check(s) failed. Review the report below.")
    elif warning_checks > 0:
            st.warning("Some validation warnings require review.")
    else:
            st.success("All available validation checks passed.")

    st.dataframe(
            validation_report,
            width="stretch",
            hide_index=True
        )

    st.download_button(
            "Download validation report (CSV)",
            validation_report.to_csv(index=False).encode("utf-8"),
            "data_validation_report.csv",
            "text/csv"
        )

        # ---------- PROJECT STRUCTURE ----------
    st.markdown("**Project folders expected**")
    st.code(
            "fund-accounting-automation/\n"
            "├── data/\n"
            "│   ├── trades.csv\n"
            "│   ├── nav_inputs.csv\n"
            "│   ├── bank_statement.csv\n"
            "│   ├── custodian_positions.csv\n"
            "│   └── internal_positions.csv\n"
            "├── reports/\n"
            "│   ├── processed_trades.csv\n"
            "│   ├── cash_reconciliation_report.csv\n"
            "│   ├── position_reconciliation_report.csv\n"
            "│   ├── exception_report.csv\n"
            "│   ├── nav_summary.csv\n"
            "│   └── nav_holdings_report.csv\n"
            "├── src/\n"
            "│   └── data_validation.py\n"
            "└── dashboard.py",
            language="text"
        )


# ---------- Footer ----------
st.divider()
st.caption("Fund Accounting Automation | Institutional dashboard interface | Python · Pandas · Streamlit · Plotly")
