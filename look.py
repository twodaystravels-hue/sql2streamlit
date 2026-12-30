"""The look of the app: colours, chart style and page building blocks."""
import base64
import inspect
import mimetypes
from functools import lru_cache
from html import escape
from pathlib import Path

import streamlit as st

HERE = Path(__file__).parent

BRAND = {"navy": "#1D3281", "aqua": "#AAD8D8", "aqua-pale": "#D3EBEB", "mist": "#F6FCFC", "lilac": "#D7C0DC", "teal": "#42A2B4"}
SUPPORT = {"ink": "#22263A", "muted": "#565D78", "line": "#DDE3EE",
           "good": "#1B7A4B", "good-bg": "#E3F4EB", "bad": "#B3261E", "bad-bg": "#FBE9E7"}
OTHER = "#A3A9BC"  # comparisons such as last year


@lru_cache
def css() -> str:
    font = base64.b64encode((HERE / "figtree.woff2").read_bytes()).decode()
    tokens = "".join(f"--{k}:{v};" for k, v in {**BRAND, **SUPPORT}.items())
    face = ("@font-face{font-family:'Figtree';font-weight:300 900;font-display:swap;"
            f"src:url(data:font/woff2;base64,{font}) format('woff2');}}")
    return f"<style>{face}:root{{{tokens}}}{(HERE / 'style.css').read_text()}</style>"


FONT = "Figtree, 'Segoe UI', system-ui, sans-serif"


def style(fig, height, legend=False):
    fig.update_layout(
        height=height, margin=dict(l=4, r=12, t=36 if legend else 8, b=4), paper_bgcolor="#fff", plot_bgcolor="#fff",
        font=dict(family=FONT, size=14, color=SUPPORT["muted"]),
        hoverlabel=dict(bgcolor=BRAND["navy"], bordercolor=BRAND["navy"], align="left", font=dict(family=FONT, size=14, color="#fff")),
        showlegend=legend, barcornerradius=4, separators=".,",
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title=None, traceorder="reversed",
                    font=dict(size=14, color=SUPPORT["ink"])))
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=SUPPORT["line"], automargin=True)
    fig.update_yaxes(gridcolor="#EBEFF6", zeroline=False, automargin=True)
    return fig


ASSETS = HERE


def _html(markup):
    st.markdown("".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


def full_width(fn):
    """Streamlit renamed use_container_width to width part-way through 2025; support both."""
    return {"width": "stretch"} if "width" in inspect.signature(fn).parameters else {"use_container_width": True}


def _data_uri(path):
    kind = mimetypes.guess_type(str(path))[0] or "image/png"
    return f"data:{kind};base64,{base64.b64encode(Path(path).read_bytes()).decode()}"


def setup_page(title):
    """First call in the app."""
    st.set_page_config(page_title=title, layout="wide", initial_sidebar_state="collapsed")
    st.markdown(css(), unsafe_allow_html=True)


def header(name, links=(), action=None):
    """Top bar. links: [(label, section anchor)]. action: one (label, anchor) shown as the aqua button.
    An official logo saved as logo.svg or .png is used in place of the text name."""
    logo = next((p for p in (ASSETS / "logo.svg", ASSETS / "logo.png") if p.exists()), None)
    mark = (f'<img src="{_data_uri(logo)}" alt=""><span class="sg-app">{escape(name)}</span>' if logo
            else f'<span class="sg-word">{escape(name)}</span>')
    nav = "".join(f'<a href="#{escape(a)}" target="_self">{escape(t)}</a>' for t, a in links)
    btn = f'<a class="sg-btn" href="#{escape(action[1])}" target="_self">{escape(action[0])}</a>' if action else ""
    _html(f'<div class="sg-bleed sg-top"><div class="sg-in"><div class="sg-mark">{mark}</div>'
          f'<nav aria-label="Sections">{nav}</nav>{btn}</div></div>')


HERO_ART = """<svg viewBox="0 0 1440 480" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">
<defs><linearGradient id="sgsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B3F93"/>
<stop offset=".38" stop-color="#8A5C9E"/><stop offset=".62" stop-color="#DD7280"/><stop offset=".8" stop-color="#F5A772"/></linearGradient>
<radialGradient id="sgsun"><stop offset="0" stop-color="#FFF3D6"/><stop offset=".34" stop-color="#FFDFA8"/>
<stop offset=".36" stop-color="#FFC98C" stop-opacity=".55"/><stop offset="1" stop-color="#FFC98C" stop-opacity="0"/></radialGradient>
<linearGradient id="sgshade" x1="0" x2="1"><stop offset="0" stop-color="#1D3281" stop-opacity=".94"/>
<stop offset=".42" stop-color="#1D3281" stop-opacity=".66"/><stop offset=".78" stop-color="#1D3281" stop-opacity="0"/></linearGradient></defs>
<rect width="1440" height="480" fill="url(#sgsky)"/><circle cx="1090" cy="262" r="150" fill="url(#sgsun)"/>
<g fill="#fff" opacity=".13"><path d="M620 120q170-34 330-6t390-20v13q-200 40-390 22t-330 3z"/><path d="M820 186q160-24 300-4t320-14v9q-170 30-320 15t-300 4z"/></g>
<path d="M640 306Q760 262 850 280T1010 300L1040 306z" fill="#5C4A8E"/><path d="M1190 306q80-44 140-30t110-22v52z" fill="#5C4A8E"/>
<path d="M0 304H1440V480H0z" fill="#42A2B4"/><path d="M1000 304h180l-34 16h40l-60 14h34l-60 16h-50l-26-14h28l-44-14h36z" fill="#FFDFA8" opacity=".6"/>
<path d="M0 338Q240 314 480 336T960 334T1440 330V480H0z" fill="#2F7FA6"/><path d="M0 372Q200 350 420 370T900 366T1440 372V480H0z" fill="#27589A"/>
<path d="M0 412Q260 388 520 408T1040 404T1440 410V480H0z" fill="#1D3281"/><rect width="1440" height="480" fill="url(#sgshade)"/></svg>"""


def hero(title, text, eyebrow=None):
    chip = f'<span class="sg-chip">{escape(eyebrow)}</span>' if eyebrow else ""
    _html(f'<div class="sg-bleed sg-hero">{HERO_ART}<div class="sg-in"><div class="sg-hero-text">{chip}'
          f'<h1>{escape(title)}</h1><p>{escape(text)}</p></div></div></div>')


def search_panel():
    """The white input panel that overlaps the hero. Use as: with search_panel(): ..."""
    return st.container(key="search_panel")


def tab_choice(label, choices, key="tab_choice"):
    """Underlined tabs. Returns the chosen label."""
    with st.container(key=f"sgtabs_{key}"):
        return st.radio(label, choices, horizontal=True, label_visibility="collapsed", key=key)


def notice(text):
    """Full-width strip for a caveat everyone must see."""
    _html(f'<div class="sg-notice" role="status">{escape(text)}</div>')


def section(title, anchor, intro=None):
    sub = f"<p>{escape(intro)}</p>" if intro else ""
    _html(f'<div class="sg-section" id="{escape(anchor)}"><h2>{escape(title)}</h2>{sub}</div>')


def _delta(change, note, good_when):
    if change is None:
        return f'<span class="sg-note">{escape(note)}</span>' if note else ""
    flat = abs(change) < 0.0005
    tone = "flat" if flat or good_when is None else ("good" if (change > 0) == (good_when == "up") else "bad")
    arrow = "→" if flat else ("▲" if change > 0 else "▼")
    return (f'<span class="sg-delta {tone}">{arrow} {abs(change) * 100:.1f}%</span>'
            f'<span class="sg-note">{escape(note or "")}</span>')


def kpi_row(items):
    """items: dicts with label, value (formatted text) and optional change (0.12 = +12%), note,
    good_when ("up", "down", or None where neither direction is good)."""
    tiles = "".join(
        f'<div class="sg-kpi"><div class="sg-kpi-label">{escape(i["label"])}</div>'
        f'<div class="sg-kpi-value">{escape(i["value"])}</div>'
        f'<div class="sg-kpi-foot">{_delta(i.get("change"), i.get("note"), i.get("good_when", "up"))}</div></div>'
        for i in items)
    _html(f'<div class="sg-kpis">{tiles}</div>')


def card(key):
    """White bordered card. Use as: with card("split"): ..."""
    return st.container(key=f"sgcard_{key}")


def card_head(title, subtitle):
    _html(f'<div class="sg-card-head"><h3>{escape(title)}</h3><p>{escape(subtitle)}</p></div>')


def insight(title, text):
    _html(f'<div class="sg-insight"><h3>{escape(title)}</h3><p>{escape(text)}</p></div>')


def footer(name, columns):
    """columns: [(heading, [lines])]"""
    cols = "".join(f'<div><h4>{escape(h)}</h4>{"".join(f"<p>{escape(t)}</p>" for t in lines)}</div>' for h, lines in columns)
    _html(f'<div class="sg-bleed sg-foot"><div class="sg-in"><div class="sg-word">{escape(name)}</div>'
          f'<div class="sg-foot-cols">{cols}</div></div></div>')


# ---------- Blocks that follow the public site's search and results pages ----------
ART = [("#1D3281", "#42A2B4"), ("#5C4A8E", "#D7819A"), ("#1F6E8C", "#8CCBC6"), ("#7A4B8C", "#F0A27A"), ("#274B7A", "#A9B8DE"), ("#2C6E63", "#B5D69A")]


def crumbs(trail, right=()):
    """Pale strip under the header: where you are on the left, short facts on the right."""
    path = '<span class="sg-sep" aria-hidden="true">›</span>'.join(f"<span>{escape(t)}</span>" for t in trail)
    facts = "".join(f"<b>{escape(t)}</b>" for t in right)
    _html(f'<div class="sg-crumbs"><div>{path}</div><div class="sg-facts">{facts}</div></div>')


def strip(text):
    """Full-width lilac bar above the banner, where the public site puts its offers."""
    _html(f'<div class="sg-bleed sg-strip" role="status">{escape(text)}</div>')


def banner(title, text, eyebrow=None):
    """The banner with a short capital-letters headline. Six words at most, or use hero()."""
    small = f'<div class="sg-eyebrow">{escape(eyebrow)}</div>' if eyebrow else ""
    _html(f'<div class="sg-bleed sg-hero sg-banner">{HERO_ART}<div class="sg-in"><div class="sg-hero-text">{small}'
          f'<h1>{escape(title)}</h1><p>{escape(text)}</p></div></div></div>')


def kind_tabs(label, choices, key="kind"):
    """Tabs along the top of the search panel, with a tinted background on the one chosen."""
    with st.container(key=f"sgtabs_sgkind_{key}"):
        return st.radio(label, choices, horizontal=True, label_visibility="collapsed", key=key)


def go_button(text, anchor):
    """Navy search button. It jumps down to the results, which have already updated."""
    _html(f'<a class="sg-go" href="#{escape(anchor)}" target="_self">{escape(text)}</a>')


def found(text, anchor="results"):
    _html(f'<div class="sg-found" id="{escape(anchor)}"><h2>{escape(text)}</h2></div>')


def filter_head(text):
    _html(f'<div class="sg-filter-head">{escape(text)}</div>')


def result_card(key):
    """Bordered card, picture on the left. Use as: with result_card(k): a, b = st.columns([2, 3])"""
    return st.container(key=f"sgresult_{key}")


def result_art(values, label, caption, tone=0):
    """The picture side of a card: the item's own trend, drawn large. No photos, so nothing to license."""
    vals = [max(float(v), 0) if v == v else 0 for v in values] or [0]
    top, n = max(vals) or 1, max(len(vals) - 1, 1)
    pts = [(i / n * 400, 250 - v / top * 150) for i, v in enumerate(vals)]
    if len(pts) == 1:
        pts = [(0, pts[0][1]), (400, pts[0][1])]
    line = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    a, b = ART[tone % len(ART)]
    _html(f'<div class="sg-art"><svg viewBox="0 0 400 320" preserveAspectRatio="none" role="img" aria-label="{escape(caption)}">'
          f'<defs><linearGradient id="sga{tone % len(ART)}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
          f'<rect width="400" height="320" fill="url(#sga{tone % len(ART)})"/><polygon points="0,320 {line} 400,320" fill="#fff" opacity=".22"/>'
          f'<polyline points="{line}" fill="none" stroke="#fff" stroke-width="3" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>'
          f'<span class="sg-tag">{escape(label)}</span><span class="sg-cap">{escape(caption)}</span></div>')


def result_text(title, where, facts, value, unit, detail, chips=()):
    """The words side. chips: [(text, tone)] with tone new, good, bad or quiet."""
    chip = "".join(f'<span class="sg-c {t}">{escape(x)}</span>' for x, t in chips)
    items = "".join(f"<li>{escape(f)}</li>" for f in facts)
    place = f'<p class="sg-where">{escape(where)}</p>' if where else ""
    _html(f'<div class="sg-res"><h3>{escape(title)}</h3>{place}<ul>{items}</ul><div class="sg-chips">{chip}</div>'
          f'<p class="sg-price"><b>{escape(value)}</b> {escape(unit)}</p><p class="sg-small">{escape(detail)}</p></div>')


def info_note(title, lines):
    """Pale box for definitions and limits, as the public site uses for important information."""
    _html(f'<div class="sg-info"><h4>{escape(title)}</h4>{"".join(f"<p>{escape(t)}</p>" for t in lines)}</div>')
