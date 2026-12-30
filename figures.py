"""Loading, filtering and comparing. No Streamlit in here, so it can be tested on its own."""
import numpy as np
import pandas as pd

import settings as S


class InputError(ValueError):
    """Something in the data or settings.py that has to be fixed. The message is shown to the user."""


def tidy(df):
    """Checks the query against settings.py. Returns the rows and notes for the Checks tab."""
    parts = sorted({m[k] for m in S.MEASURES for k in ("add", "over") if m.get(k)})
    need = [*([S.DATE] if S.DATE else []), *S.FILTERS, *parts]
    lost = [c for c in need if c not in df.columns]
    if lost:
        raise InputError(f"settings.py uses columns the query doesn't return: {', '.join(lost)}. It returns {', '.join(df.columns)}.")
    df, notes = df[need].copy(), []
    if df.empty:
        raise InputError("The query returned no rows.")
    for c in S.FILTERS:
        blank = df[c].isna()
        if blank.any():
            notes.append(f"{blank.sum():,} rows have no {S.FILTERS[c].lower()}. They are shown as Not given.")
        df[c] = df[c].astype(object).where(~blank, "Not given").astype(str).map(lambda x: S.NAMES.get(x, x))
        if df[c].nunique() > 200:
            notes.append(f"{S.FILTERS[c]} has {df[c].nunique():,} different values, which is too many to choose from. Group it in the SQL, or take it out of FILTERS.")
    for c in parts:
        df[c] = pd.to_numeric(df[c]).fillna(0).astype(float)
    if S.DATE:
        gone = df[S.DATE].isna()
        if gone.any():
            notes.append(f"{gone.sum():,} rows have no date and are left out.")
            df = df[~gone]
        df["period"] = pd.to_datetime(df[S.DATE]).dt.to_period("M").dt.to_timestamp()
        this_month = pd.Timestamp.today().to_period("M").to_timestamp()
        if (df["period"] >= this_month).any():
            df = df[df["period"] < this_month]
            notes.append("This month and anything later is left out, because it isn't finished.")
        if df.empty:
            raise InputError("The query returned no finished months.")
    return df, notes


def value(df, measure):
    """One measure over some rows. Rates are worked out from their totals, never averaged. NaN if there is nothing to divide by."""
    top = df[measure["add"]].sum()
    if not measure.get("over"):
        return float(top)
    bottom = df[measure["over"]].sum()
    return float(top / bottom) if bottom else float("nan")


def by(df, column, measure):
    g = df.groupby(column)
    top = g[measure["add"]].sum()
    return top if not measure.get("over") else top / g[measure["over"]].sum().replace(0, np.nan)


def pick(df, chosen):
    for column, wanted in chosen.items():
        if wanted:
            df = df[df[column].isin(wanted)]
    return df


def spans(df, choice):
    """The months a choice covers, and the same months a year earlier if the data goes back that far."""
    months = pd.date_range(df["period"].min(), df["period"].max(), freq="MS")
    last = months[-1]
    if choice == "This financial year":
        now = months[months >= pd.Timestamp(last.year - (last.month < 2), 2, 1)]
    elif choice == "Last 12 months":
        now = months[-12:]
    else:
        now = months
    before = now - pd.DateOffset(years=1)
    return now, before if before[0] >= months[0] and len(now) <= 12 else None


def text(x, measure, short=True):
    if pd.isna(x):
        return "n/a"
    if measure["show"] == "percent":
        return f"{x:.2%}" if abs(x) < .02 else f"{x:.1%}"
    if measure["show"] == "count":
        return f"{x:,.0f}"
    sign, a = "-" if x < 0 else "", abs(x)
    if short and a >= 999_500:
        return f"{sign}£{a / 1e6:,.2f}m"
    if short and a >= 99_950:
        return f"{sign}£{a / 1e3:,.0f}k"
    return f"{sign}£{a:,.0f}" if a >= 100 or a == 0 else f"{sign}£{a:,.2f}"
