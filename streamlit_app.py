"""Search and results app fed by SQL.  Run with: streamlit run streamlit_app.py

What it shows is in settings.py and the data comes from queries/rows.sql.
Set SAGA_APP_DEMO=1 to run on the invented figures in demo_data.py.
"""
import io
import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import figures as fg
import look as ui
import settings as S
from data import fiscal_year, is_demo, run_query

NAVY, GREY, INK = ui.BRAND["navy"], ui.OTHER, ui.SUPPORT["ink"]
M = {m["name"]: m for m in S.MEASURES}
LEAD = S.MEASURES[0]
ONE = S.FILTERS[S.ITEM]
BOXES = [c for c in S.FILTERS if c not in (S.ITEM, S.KIND)][:3]
PAGE = 8
PERIODS = ["This financial year", "Last 12 months", "Everything"]
ui.setup_page(S.APP)


def change(now, then):
    return now / then - 1 if pd.notna(now) and pd.notna(then) and then > 0 else None


def ticks(top, measure):
    raw = max(top, 1e-9) / 5
    size = 10 ** math.floor(math.log10(raw))
    gap = min((k * size for k in (1, 2, 5, 10)), key=lambda g: abs(g - raw))
    at = [i * gap for i in range(int(top / gap) + 2)]
    if measure["show"] == "money" and gap >= 1000:
        div, unit = (1e6, "m") if gap >= 1e5 else (1e3, "k")
        return dict(tickvals=at, ticktext=[f"£{t / div:g}{unit}" if t else "£0" for t in at])
    return dict(tickvals=at, ticktext=[f"{t:.0%}" if measure["show"] == "percent" and gap >= .01 else fg.text(t, measure) for t in at])


def show_chart(fig, key):
    st.plotly_chart(fig, key=key, config={"displayModeBar": False}, **ui.full_width(st.plotly_chart))


def show_table(table, most=16, **more):
    st.dataframe(table, height=(min(len(table), most) + 1) * 35 + 3, **more, **ui.full_width(st.dataframe))


def excel(sheets):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xl:
        for name, table in sheets.items():
            table.to_excel(xl, sheet_name=name)
    return buf.getvalue()


def low(name):
    return name.lower() if name[1:2].islower() else name


def trend(now, before, span, earlier, key):
    """Monthly bars with the year before, and a heading worked out from the figures."""
    name = ui.tab_choice("Show over time", list(M), key=f"{key}_measure")
    m = M[name]
    this = fg.by(now, "period", m).reindex(span)
    last = fg.by(before, "period", m).reindex(earlier) if before is not None and len(before) else None
    peak = this.idxmax() if this.notna().any() else None
    ui.card_head(f"{name} peaked in {peak:%B %Y} at {fg.text(this[peak], m)}" if peak is not None and len(span) > 2 else name, f"{name} by month" + (", with the same month a year earlier" if last is not None else ""))
    fig, labels = go.Figure(), [f"{d:%b %y}" for d in span]
    if last is not None:
        fig.add_bar(x=labels, y=last.to_numpy(), name="Year before", marker_color=GREY, customdata=[fg.text(k, m) for k in last], hovertemplate="%{x}<br>Year before: %{customdata}<extra></extra>")
    fig.add_bar(x=labels, y=this.to_numpy(), name="This period", marker_color=NAVY, customdata=[fg.text(k, m) for k in this], hovertemplate="%{x}<br>%{customdata}<extra></extra>")
    ui.style(fig, 340, legend=last is not None)
    fig.update_layout(bargap=0.3, bargroupgap=0.06, legend_traceorder="normal")
    fig.update_xaxes(type="category", nticks=18)
    high = np.nanmax([this.max(), last.max() if last is not None else 0, 0])
    fig.update_yaxes(tickmode="array", **ticks(float(high) * 1.02 or 1, m))
    show_chart(fig, f"{key}_chart")


def bars(values, measure, key):
    labels = list(values.index)[::-1]
    fig = go.Figure(go.Bar(y=labels, x=[0 if pd.isna(values[c]) else values[c] for c in labels], orientation="h", marker_color=NAVY, text=[fg.text(values[c], measure) for c in labels],
                           textposition="outside", cliponaxis=False, textfont=dict(color=INK, size=13), hovertemplate="%{y}: %{text}<extra></extra>"))
    ui.style(fig, 40 + 42 * len(labels))
    fig.update_layout(bargap=0.32, margin=dict(r=76))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(type="category", showgrid=False, ticksuffix="  ", tickfont=dict(color=INK, size=14))
    show_chart(fig, key)


def tiles(now, before, covers):
    out = []
    for name, m in M.items():
        x = fg.value(now, m)
        old = fg.value(before, m) if before is not None and len(before) else None
        move = change(x, old) if old is not None else None
        if move is None:
            out.append(dict(label=name, value=fg.text(x, m), note=covers))
        elif m["show"] == "percent":   # a percentage change of a percentage reads badly
            out.append(dict(label=name, value=fg.text(x, m), note=f"{(x - old) * 100:+.{2 if x < .05 else 1}f} points on a year earlier"))
        else:
            out.append(dict(label=name, value=fg.text(x, m), change=move, note=f"vs {fg.text(old, m)}", good_when=m["good"]))
    ui.kpi_row(out)


@st.cache_data(ttl=3600, show_spinner="Fetching the latest figures…")
def load():
    return fg.tidy(run_query("rows", **S.PARAMS))


ui.header(S.APP)
try:
    rows, notes = load()
except fg.InputError as e:
    st.error(str(e))
    st.stop()
latest = f"Data to {rows['period'].max():%B %Y}" if S.DATE else "All dates together"
ui.crumbs([S.EYEBROW, S.APP], [f"{rows[S.ITEM].nunique():,} {S.ITEMS}", latest])
if is_demo():
    ui.strip("Sample data. These figures are invented and are only here to show how the app works.")
ui.banner(S.QUESTION, S.SCOPE)

# ---------- Search panel ----------
state = st.session_state
turn = state.setdefault("resets", 0)


def reset():
    state.resets += 1
    state.page = 0
    state.open = None


def first_page():
    state.page = 0
    state.open = None


state.setdefault("page", 0)
state.setdefault("open", None)
with ui.search_panel():
    kinds = rows[S.KIND].value_counts().index[:6].tolist() if S.KIND else []
    kind = ui.kind_tabs(S.FILTERS[S.KIND], ["All", *sorted(kinds)], key=f"kind_{turn}") if S.KIND else "All"
    cols = st.columns([3] * (len(BOXES) + bool(S.DATE)) + [2], vertical_alignment="bottom")
    chosen = {S.KIND: [] if kind == "All" else [kind]} if S.KIND else {}
    for box, column in zip(cols, BOXES):
        pick = box.selectbox(S.FILTERS[column], [f"Any {S.FILTERS[column].lower()}", *sorted(rows[column].unique())], key=f"box_{column}_{turn}")
        chosen[column] = [] if pick.startswith("Any ") else [pick]
    period = cols[len(BOXES)].selectbox("When", PERIODS, key=f"when_{turn}") if S.DATE else "Everything"
    wanted = fg.pick(rows, chosen)
    span, earlier = fg.spans(rows, period) if S.DATE else (None, None)
    now = wanted[wanted["period"].isin(span)] if S.DATE else wanted
    before = wanted[wanted["period"].isin(earlier)] if earlier is not None else None
    with cols[-1]:
        ui.go_button(f"Search {now[S.ITEM].nunique():,} {S.ITEMS}", "results")
if state.get("last_search") != (kind, period, str(chosen)):   # a new search starts at the top of the list
    state.last_search = (kind, period, str(chosen))
    first_page()
covers = "Everything in the data" if not S.DATE else f"{span[0]:%b %Y} to {span[-1]:%b %Y}" if len(span) > 1 else f"{span[0]:%b %Y}"
compared = before is not None and len(before) > 0

tab_results, tab_total, tab_compare, tab_table, tab_checks = st.tabs(["Results", "Totals and trend", "Compare", "Table", "Checks"])
scores = pd.DataFrame({n: fg.by(now, S.ITEM, m) for n, m in M.items()})
old = pd.DataFrame({n: fg.by(before, S.ITEM, m) for n, m in M.items()}) if compared else pd.DataFrame(columns=list(M))
moves = pd.Series({i: change(scores.at[i, LEAD["name"]], old[LEAD["name"]].get(i, np.nan)) for i in scores.index}, dtype=float)
new = pd.Series({i: compared and i not in old.index for i in scores.index}, dtype=bool)
kind_of = now.groupby(S.ITEM)[S.KIND].agg(lambda x: x.mode().iat[0]) if S.KIND and len(now) else pd.Series(dtype=object)
tone_of = {k: i for i, k in enumerate(sorted(rows[S.KIND].unique()))} if S.KIND else {}


def chips(item):
    out = []
    if new[item]:
        out.append(("New", "new"))
    if S.FEW and scores.at[item, LEAD["name"]] < S.FEW and not LEAD.get("over"):
        out.append((f"Too few {low(LEAD['name'])} to judge", "quiet"))
    elif pd.notna(moves[item]) and abs(moves[item]) >= .005:
        tone = "quiet" if LEAD["good"] is None else "good" if (moves[item] > 0) == (LEAD["good"] == "up") else "bad"
        out.append((f"{'Up' if moves[item] > 0 else 'Down'} {abs(moves[item]):.0%} on a year earlier", tone))
    return out


# ---------- One item ----------
def detail(item):
    mine, past = now[now[S.ITEM] == item], before[before[S.ITEM] == item] if compared else None
    st.button(f"← Back to all {S.ITEMS}", key="back", on_click=lambda: state.update(open=None))
    ui.section(item, "results", f"{kind_of.get(item, '')}{', ' if S.KIND else ''}{covers}." + (" Compared with the same months a year earlier." if past is not None and len(past) else ""))
    tiles(mine, past, covers)
    if S.DATE:
        with ui.card("item_trend"):
            trend(mine, past, span, earlier, "item")
    split = [c for c in BOXES if mine[c].nunique() > 1]
    if split:
        with ui.card("item_split"):
            column = st.selectbox("Break down by", split, format_func=S.FILTERS.get, key="item_column")
            got = fg.by(mine, column, LEAD).sort_values(ascending=False).head(12)
            share = f", {got.iloc[0] / got.sum():.0%} of the total" if not LEAD.get("over") and got.sum() > 0 else ""
            ui.card_head(f"{got.index[0]} brings in the most: {fg.text(got.iloc[0], LEAD)}{share}" if LEAD["good"] != "down" else f"{LEAD['name']} by {S.FILTERS[column].lower()}", f"{LEAD['name']} by {S.FILTERS[column].lower()}")
            bars(got, LEAD, "item_bars")


# ---------- Results ----------
with tab_results:
    if scores.empty:
        ui.found(f"No {S.ITEMS} found")
        st.info("Nothing matches this search. Choose a longer period, or press Reset search.")
        st.button("Reset search", type="primary", on_click=reset, key="reset_empty")
    elif state.open in scores.index:
        detail(state.open)
    else:
        side, main = st.columns([1, 3], gap="medium")
        with side, st.container(key="sgfilters"):
            ui.filter_head("Filter by")
            text = st.text_input("Name", placeholder="Type part of a name", key=f"name_{turn}", on_change=first_page)
            keep = scores[[text.strip().lower() in str(i).lower() for i in scores.index]] if text.strip() else scores
            if compared:
                groups = {"All": keep.index, "Up on a year earlier": keep.index[moves[keep.index] > 0], "Down on a year earlier": keep.index[moves[keep.index] < 0], "New": keep.index[new[keep.index]]}
                pick = st.radio(f"{LEAD['name']}", list(groups), format_func=lambda g: f"{g} ({len(groups[g])})", key=f"move_{turn}", on_change=first_page)
                keep = keep.loc[groups[pick]]
            if not LEAD.get("over"):
                least = st.number_input(f"At least this many {low(LEAD['name'])}" if LEAD["show"] != "money" else f"{LEAD['name']} of at least", min_value=0, value=0, step=10, key=f"least_{turn}", on_change=first_page)
                keep = keep[keep[LEAD["name"]] >= least]
            st.button("Reset search", on_click=reset, key="reset_side", **ui.full_width(st.button))
        with main:
            a, b = st.columns([3, 2], vertical_alignment="center")
            with a:
                ui.found(f"{len(keep):,} {S.ITEMS if len(keep) != 1 else ONE.lower()} found")
            orders = {f"Sort: {n} ({'lowest' if m['good'] == 'down' else 'highest'})": (n, m["good"] == "down") for n, m in M.items()} | {"Sort: Name (A to Z)": (None, True)}
            order = b.selectbox("Sort", list(orders), label_visibility="collapsed", key=f"sort_{turn}", on_change=first_page)
            by, rising = orders[order]
            keep = keep.sort_index() if by is None else keep.sort_values(by, ascending=rising, na_position="last", kind="stable")
            pages = max(math.ceil(len(keep) / PAGE), 1)
            state.page = min(state.page, pages - 1)
            if keep.empty:
                st.info("Nothing matches these filters. Loosen one, or press Reset search.")
            for n, item in enumerate(keep.index[state.page * PAGE:(state.page + 1) * PAGE]):
                mine = now[now[S.ITEM] == item]
                few = S.FEW and not LEAD.get("over") and scores.at[item, LEAD["name"]] < S.FEW
                facts = [f"{k}: {fg.text(scores.at[item, k], m)}" + (" (small numbers)" if few and m.get("over") else "") for k, m in M.items() if k != LEAD["name"]]
                where = [f"{S.FILTERS[c]}: {', '.join(sorted(mine[c].unique())[:3])}{' and more' if mine[c].nunique() > 3 else ''}" for c in BOXES[:1]]
                with ui.result_card(n):
                    left, right = st.columns([2, 3])
                    with left:
                        line = fg.by(mine, "period", LEAD).reindex(span).fillna(0) if S.DATE else [1, 1]
                        ui.result_art(line, kind_of.get(item, ONE), f"{LEAD['name']} by month" if S.DATE else LEAD["name"], tone_of.get(kind_of.get(item), 0))
                    with right:
                        ui.result_text(item, where[0] if where else "", facts, fg.text(scores.at[item, LEAD["name"]], LEAD), low(LEAD["name"]), covers, chips(item))
                        st.button("See details", key=f"open_{n}_{state.page}", type="primary", on_click=lambda i=item: state.update(open=i))
            if pages > 1:
                a, b, c = st.columns([1, 2, 1], vertical_alignment="center")
                a.button("← Previous", disabled=state.page == 0, key="page_back", on_click=lambda: state.update(page=state.page - 1), **ui.full_width(st.button))
                b.markdown(f"<p style='text-align:center'>Page {state.page + 1} of {pages}</p>", unsafe_allow_html=True)
                c.button("Next →", disabled=state.page >= pages - 1, key="page_next", on_click=lambda: state.update(page=state.page + 1), **ui.full_width(st.button))
        ui.info_note("Important information", S.DEFINITIONS + [f"Results follow the search panel. {covers}."])

# ---------- Everything found, together ----------
with tab_total:
    ui.section("Totals and trend", "totals", f"All {scores.shape[0]:,} {S.ITEMS} in this search, {covers}." + (" Compared with the same months a year earlier." if compared else ""))
    if scores.empty:
        st.info("Nothing matches this search.")
    else:
        tiles(now, before, covers)
        total = fg.value(now, LEAD)
        if not LEAD.get("over") and total > 0 and len(scores) >= 5:
            top = scores[LEAD["name"]].nlargest(3)
            ui.insight(f"The top three {S.ITEMS} bring in {top.sum() / total:.0%} of {low(LEAD['name'])}", f"{', '.join(map(str, top.index[:2]))} and {top.index[2]}. This shows where they are credited, not what caused them.")
        if S.DATE:
            with ui.card("trend"):
                trend(now, before, span, earlier, "total")

with tab_compare:
    ui.section("Compare", "compare", f"Put up to six {S.ITEMS} side by side.")
    if scores.empty:
        st.info("Nothing matches this search.")
    else:
        with ui.card("scenario_compare"):
            some = st.multiselect(S.ITEMS.capitalize(), sorted(scores.index), default=scores[LEAD["name"]].nlargest(3).index.tolist(), max_selections=6, key=f"compare_{turn}_{kind}_{period}_{len(scores)}")
            name = ui.tab_choice("Compare on", list(M), key="compare_measure")
            if some:
                line = scores.loc[some, name].sort_values(ascending=False)
                ui.card_head(f"{line.index[0]} is highest on {low(name)}: {fg.text(line.iloc[0], M[name])}" if len(line) > 1 and pd.notna(line.iloc[0]) else name, covers)
                bars(line, M[name], "compare_bars")
                show_table(pd.DataFrame({n: [fg.text(scores.at[i, n], m, short=False) for i in some] for n, m in M.items()}, index=pd.Index(some, name=ONE)))
            else:
                st.info(f"Choose at least one {ONE.lower()}.")

with tab_table:
    ui.section("Table", "table", f"Every {ONE.lower()} in this search, {covers}.")
    if scores.empty:
        st.info("Nothing matches this search.")
    else:
        with ui.card("table"):
            full = scores.sort_values(LEAD["name"], ascending=False)
            view = pd.DataFrame({n: [fg.text(x, m, short=False) for x in full[n]] for n, m in M.items()}, index=full.index.rename(ONE))
            if S.KIND:
                view.insert(0, S.FILTERS[S.KIND], kind_of.reindex(full.index))
            if compared:
                view[f"{LEAD['name']}, change on a year earlier"] = ["New" if new[i] else "n/a" if pd.isna(moves[i]) else f"{moves[i]:+.1%}" for i in full.index]
            show_table(view)
            sheets = {"Results": full.rename_axis(ONE)}
            if S.DATE:
                wide = now.pivot_table(index=S.ITEM, columns="period", values=LEAD["add"], aggfunc="sum")
                wide.columns = [f"{d:%b %Y} ({y})" for d, y in zip(wide.columns, fiscal_year(pd.Series(wide.columns)))]
                sheets["By month"] = wide.rename_axis(ONE)
            st.download_button("Download these figures (Excel)", excel(sheets), "results.xlsx", type="primary")

with tab_checks:
    ui.section("Checks", "checks", "Where the figures come from and what to watch for.")
    with ui.card("source"):
        ui.card_head("The data", S.SOURCE)
        facts = [f"{len(rows):,} rows and {rows[S.ITEM].nunique():,} {S.ITEMS}, once anything unfinished is left out."]
        if S.DATE:
            every = pd.date_range(rows["period"].min(), rows["period"].max(), freq="MS")
            gaps = [f"{d:%b %Y}" for d in every if d not in set(rows["period"])]
            facts += [f"Finished months from {every[0]:%B %Y} to {every[-1]:%B %Y}.", f"No rows at all for {', '.join(gaps)}." if gaps else "No months are missing in between.",
                      "The financial year runs from February to January. Comparisons use the same months a year earlier."]
        if S.KIND and (many := int((rows.groupby(S.ITEM)[S.KIND].nunique() > 1).sum())):
            facts.append(f"{many:,} {S.ITEMS} sit under more than one {S.FILTERS[S.KIND].lower()}. Their card shows the most common one, and the tabs only count the matching part.")
        st.markdown("\n".join(f"- {f}" for f in facts + notes))
        show_table(pd.DataFrame({"Everything in the data": {n: fg.text(fg.value(rows, m), m, short=False) for n, m in M.items()}}).rename_axis("Measure"))
        st.caption("Check these totals against a report people already trust before sharing the app.")
    with ui.card("meaning"):
        ui.card_head("What the figures mean", "Agree these before anyone quotes a number")
        st.markdown("\n".join(f"- {d}" for d in S.DEFINITIONS) + "".join(
            f"\n- **{n}** is total {m['add'].replace('_', ' ')} divided by total {m['over'].replace('_', ' ')}, not an average of averages." for n, m in M.items() if m.get("over")))

ui.footer(S.APP, [
    ("Where it comes from", [S.SOURCE, latest + "."]),
    ("Definitions", S.DEFINITIONS),
    ("For analysts", ["Rates are worked out from totals after filtering, never averaged.", "The financial year runs from February to January." if S.DATE else "Totals cover every row the query returns."]),
])
