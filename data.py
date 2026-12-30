"""Loads queries/<name>.sql from Snowflake, or sample data when SAGA_APP_DEMO=1."""
import os
import re
from decimal import Decimal
from pathlib import Path

import pandas as pd
import streamlit as st

QUERIES = Path(__file__).resolve().parent / "queries"

# Strings, quoted names, $$ blocks and comments are matched first so a colon inside them is left
# alone. A bind is :name with no word character, colon, bracket or quote before it, which leaves
# ::casts and semi-structured paths (payload:channel) untouched.
_TOKENS = re.compile(
    r"('(?:[^'\\]|\\.|'')*'|\"[^\"]*\"|\$\$.*?\$\$|--[^\n]*|//[^\n]*|/\*.*?\*/)"
    r"|(?<![\w:\])\"]):([A-Za-z_]\w*)", re.S)


def is_demo() -> bool:
    return os.environ.get("SAGA_APP_DEMO") == "1"


def bind(sql: str, params: dict):
    """Turn :name binds into ? markers with an ordered value list. Values never enter the SQL text."""
    values = []

    def swap(m):
        if m.group(1):
            return m.group(1)
        if m.group(2) not in params:
            raise KeyError(f"SQL needs a value for :{m.group(2)}")
        values.append(params[m.group(2)])
        return "?"

    return _TOKENS.sub(swap, sql), values


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    """Lower-case names, real dates, and floats in place of Snowflake Decimals."""
    df = df.copy()
    df.columns = [str(c).strip('"').lower() for c in df.columns]
    for c in df.columns:
        if df[c].dtype != object:
            continue
        seen = df[c].dropna()
        if seen.empty:
            continue
        first = seen.iloc[0]
        if isinstance(first, Decimal):
            df[c] = pd.to_numeric(df[c])
        elif hasattr(first, "isoformat") and hasattr(first, "year"):
            df[c] = pd.to_datetime(df[c])
    return df


@st.cache_data(ttl="1h", show_spinner="Fetching the latest figures…")
def _live(sql: str, values: tuple) -> pd.DataFrame:
    session = st.connection("snowflake").session()
    return tidy(session.sql(sql, params=list(values)).to_pandas())


@st.cache_data(show_spinner=False)
def _demo(name: str, params: tuple) -> pd.DataFrame:
    import demo_data
    return tidy(getattr(demo_data, name)(**dict(params)))


def run_query(name: str, **params) -> pd.DataFrame:
    """Run queries/<name>.sql. Live by default: a failed connection raises, it never swaps in samples."""
    if is_demo():
        return _demo(name, tuple(sorted(params.items())))
    sql = (QUERIES / f"{name}.sql").read_text(encoding="utf-8").strip().rstrip(";")
    text, values = bind(sql, params)
    return _live(text, tuple(values))


def has_query(name: str) -> bool:
    """Whether an optional query has been supplied."""
    if is_demo():
        import demo_data
        return hasattr(demo_data, name)
    return (QUERIES / f"{name}.sql").exists()


def fiscal_year(dates: pd.Series) -> pd.Series:
    """Saga year runs February to January, labelled by both years: Feb 2026 and Jan 2027 are FY26/27."""
    d = pd.to_datetime(dates)
    start = d.dt.year - (d.dt.month < 2).astype(int)
    return "FY" + (start % 100).astype(str).str.zfill(2) + "/" + ((start + 1) % 100).astype(str).str.zfill(2)
