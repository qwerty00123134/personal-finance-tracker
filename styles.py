"""Design system: colors, CSS, small HTML components and Plotly styling.

Every page imports from here, so the whole app shares one look.
"""

import html

import plotly.graph_objects as go
import streamlit as st

from utils import EXPENSE_CATEGORIES, format_money

# =========================
# PALETTE
# =========================

COLORS = {
    "bg": "#171C24",
    "sidebar": "#1D2430",
    "card": "#252E3B",
    "border": "#2E394A",
    "text": "#E2E6EC",
    "muted": "#929DAC",
    "income": "#78A890",
    "expense": "#C17E7E",
    "accent": "#6C9BD1",
    "warning": "#D4A762",
}

TONES = {
    "accent": COLORS["accent"],
    "income": COLORS["income"],
    "expense": COLORS["expense"],
    "warning": COLORS["warning"],
    "neutral": "#5A6676",
}

CATEGORY_PALETTE = [
    "#6C9BD1",
    "#78A890",
    "#D4A762",
    "#C17E7E",
    "#9B8AC4",
    "#5FB0B7",
    "#B58DB6",
    "#8A9BA8",
]


def category_color(name):
    if name in EXPENSE_CATEGORIES:
        index = EXPENSE_CATEGORIES.index(name)
    else:
        index = sum(ord(char) for char in str(name))
    return CATEGORY_PALETTE[index % len(CATEGORY_PALETTE)]


# =========================
# CSS
# =========================

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, .stApp {
    font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
}

#MainMenu, footer, .stDeployButton { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1360px;
}

/* ---------- sidebar ---------- */

[data-testid="stSidebar"] {
    background: #1D2430;
    border-right: 1px solid #2E394A;
}

[data-testid="stSidebarNav"]::before {
    content: "💼  Finance Tracker";
    display: block;
    padding: 1.5rem 1.25rem 0.5rem;
    font-size: 1.1rem;
    font-weight: 650;
    letter-spacing: -0.01em;
    color: #E2E6EC;
}

[data-testid="stSidebarNav"] a,
[data-testid="stSidebarNavLink"] {
    border-radius: 8px;
}

/* ---------- page header ---------- */

.page-title {
    font-size: 1.85rem;
    font-weight: 650;
    letter-spacing: -0.02em;
    line-height: 1.2;
    color: #E2E6EC;
}

.page-subtitle {
    margin-top: 0.3rem;
    font-size: 0.95rem;
    color: #929DAC;
}

.section-title {
    font-size: 1rem;
    font-weight: 600;
    color: #E2E6EC;
    line-height: 1.3;
}

.section-sub {
    font-size: 0.8rem;
    color: #929DAC;
    margin: 2px 0 6px;
}

/* ---------- metric cards ---------- */

.metric-card {
    position: relative;
    overflow: hidden;
    background: #252E3B;
    border: 1px solid #2E394A;
    border-radius: 12px;
    padding: 18px 20px;
    min-height: 116px;
}

.metric-card::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: var(--accent, #6C9BD1);
}

.metric-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #929DAC;
}

.metric-value {
    margin-top: 10px;
    font-size: 1.65rem;
    font-weight: 650;
    letter-spacing: -0.02em;
    color: #E2E6EC;
    font-variant-numeric: tabular-nums;
}

.metric-caption {
    margin-top: 4px;
    font-size: 12px;
    color: #929DAC;
}

/* any leftover native st.metric looks like the cards too */
[data-testid="stMetric"] {
    background: #252E3B;
    border: 1px solid #2E394A;
    border-radius: 12px;
    padding: 16px 18px;
}

/* ---------- callouts ---------- */

.callout {
    border: 1px solid;
    border-radius: 10px;
    padding: 12px 14px;
    margin: 0 0 10px;
    font-size: 0.9rem;
    line-height: 1.45;
}
.callout.success { background: rgba(120,168,144,.10); border-color: rgba(120,168,144,.35); color: #BFD8CA; }
.callout.warning { background: rgba(212,167,98,.10);  border-color: rgba(212,167,98,.35);  color: #E6CFA3; }
.callout.danger  { background: rgba(193,126,126,.10); border-color: rgba(193,126,126,.35); color: #E3B8B8; }
.callout.info    { background: rgba(108,155,209,.10); border-color: rgba(108,155,209,.35); color: #B7CFEA; }

/* ---------- budget bars ---------- */

.bbar { margin: 0 0 6px; }
.bbar-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
.bbar-label { font-size: 0.9rem; font-weight: 600; color: #E2E6EC; }
.bbar-amount { font-size: 0.8rem; color: #929DAC; font-variant-numeric: tabular-nums; }
.bbar-track { margin-top: 8px; height: 8px; background: #2E394A; border-radius: 99px; overflow: hidden; }
.bbar-fill { height: 100%; border-radius: 99px; }
.bbar-foot { margin-top: 6px; font-size: 0.78rem; color: #929DAC; }

/* ---------- transaction list ---------- */

.tx-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid #2E394A;
}
.tx-row:last-child { border-bottom: none; }
.tx-icon {
    width: 32px; height: 32px; flex: none;
    border-radius: 9px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700;
}
.tx-icon.income  { background: rgba(120,168,144,.15); color: #78A890; }
.tx-icon.expense { background: rgba(193,126,126,.15); color: #C17E7E; }
.tx-main { flex: 1; min-width: 0; }
.tx-title { font-size: 0.9rem; font-weight: 600; color: #E2E6EC; }
.tx-sub {
    font-size: 0.78rem; color: #929DAC;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.tx-amount { font-size: 0.9rem; font-weight: 600; font-variant-numeric: tabular-nums; }
.tx-amount.income  { color: #78A890; }
.tx-amount.expense { color: #C17E7E; }

/* ---------- stat rows ---------- */

.stat-row {
    display: flex; justify-content: space-between; align-items: center; gap: 16px;
    padding: 12px 0;
    border-bottom: 1px solid #2E394A;
}
.stat-row:last-child { border-bottom: none; }
.stat-label { font-size: 0.85rem; color: #929DAC; }
.stat-sub { font-size: 0.78rem; color: #6F7B8B; margin-top: 2px; }
.stat-value { font-size: 1rem; font-weight: 600; color: #E2E6EC; font-variant-numeric: tabular-nums; white-space: nowrap; }

/* ---------- native widgets ---------- */

[data-testid="stForm"] {
    background: #252E3B;
    border: 1px solid #2E394A;
    border-radius: 12px;
    padding: 20px;
}

[data-testid="stFormSubmitButton"] button { width: 100%; }

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    border-radius: 8px;
    font-weight: 550;
}

[data-testid="stDataFrame"] {
    border: 1px solid #2E394A;
    border-radius: 10px;
    overflow: hidden;
}

hr { border-color: #2E394A; }

/* ---------- motion ---------- */
/* "backwards" fill keeps hover transforms working after the intro ends */

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}

@keyframes growBar {
    from { transform: scaleX(0); }
    to   { transform: scaleX(1); }
}

.metric-card, .callout, .stat-row, .bbar, .tx-row,
[data-testid="stPlotlyChart"], [data-testid="stForm"] {
    animation: fadeUp 0.45s cubic-bezier(.2,.8,.2,1) backwards;
}

/* cards in a row appear one after another */
[data-testid="stColumn"]:nth-child(2) .metric-card,
[data-testid="column"]:nth-child(2) .metric-card { animation-delay: 0.06s; }
[data-testid="stColumn"]:nth-child(3) .metric-card,
[data-testid="column"]:nth-child(3) .metric-card { animation-delay: 0.12s; }
[data-testid="stColumn"]:nth-child(4) .metric-card,
[data-testid="column"]:nth-child(4) .metric-card { animation-delay: 0.18s; }

.tx-row:nth-child(2) { animation-delay: 0.04s; }
.tx-row:nth-child(3) { animation-delay: 0.08s; }
.tx-row:nth-child(4) { animation-delay: 0.12s; }
.tx-row:nth-child(5) { animation-delay: 0.16s; }
.tx-row:nth-child(6) { animation-delay: 0.20s; }

[data-testid="stPlotlyChart"] { animation-duration: 0.6s; animation-delay: 0.1s; }

/* progress bars fill from empty */
.bbar-fill {
    transform-origin: left center;
    animation: growBar 0.9s cubic-bezier(.2,.8,.2,1) 0.15s backwards;
}

/* hover feedback */
.metric-card {
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.metric-card:hover {
    transform: translateY(-3px);
    border-color: var(--accent, #6C9BD1);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
}

.tx-row { transition: background 0.15s ease; border-radius: 8px; }
.tx-row:hover { background: rgba(255, 255, 255, 0.03); }

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.25);
}

[data-testid="stSidebarNavLink"] { transition: background 0.15s ease, transform 0.15s ease; }
[data-testid="stSidebarNavLink"]:hover { transform: translateX(2px); }

/* sparkline inside metric cards */
.metric-spark { position: absolute; right: 16px; bottom: 16px; }

@keyframes drawLine {
    from { stroke-dashoffset: 1; }
    to   { stroke-dashoffset: 0; }
}
.spark-line {
    stroke-dasharray: 1;
    animation: drawLine 1s ease 0.3s backwards;
}

/* not enough room on narrow screens */
@media (max-width: 1100px) {
    .metric-spark { display: none; }
}

@media (prefers-reduced-motion: reduce) {
    * { animation: none !important; transition: none !important; }
}
"""


def inject_css():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


# =========================
# STREAMLIT VERSION COMPAT
# =========================

def _parse_version(text):
    parts = []
    for piece in text.split(".")[:2]:
        digits = "".join(ch for ch in piece if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


# Newer Streamlit replaced use_container_width=True with width="stretch".
_USE_WIDTH = _parse_version(st.__version__) >= (1, 52)

PLOT_CONFIG = {"displayModeBar": False}


def plot(fig, key=None):
    if _USE_WIDTH:
        st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG, key=key)
    else:
        st.plotly_chart(
            fig, use_container_width=True, config=PLOT_CONFIG, key=key
        )


def table(data, **kwargs):
    if _USE_WIDTH:
        return st.dataframe(data, width="stretch", **kwargs)
    return st.dataframe(data, use_container_width=True, **kwargs)


# =========================
# HTML COMPONENTS
# =========================

def esc(value):
    return html.escape(str(value))


def page_header(title, subtitle=""):
    st.markdown(
        '<div class="page-header">'
        f'<div class="page-title">{esc(title)}</div>'
        f'<div class="page-subtitle">{esc(subtitle)}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def section_title(title, subtitle=""):
    sub = f'<div class="section-sub">{esc(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f'<div class="section-title">{esc(title)}</div>{sub}',
        unsafe_allow_html=True,
    )


def sparkline(values, color, width=96, height=32):
    """Tiny inline SVG trend line. Returns '' when there is nothing to draw."""
    if not values or len(values) < 2:
        return ""

    low, high = min(values), max(values)
    pad = 3
    step = (width - 2 * pad) / (len(values) - 1)

    def y_for(value):
        if high == low:
            return height / 2
        return pad + (height - 2 * pad) * (1 - (value - low) / (high - low))

    points = [(pad + i * step, y_for(v)) for i, v in enumerate(values)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = f"{line} L{points[-1][0]:.1f},{height} L{points[0][0]:.1f},{height} Z"
    last_x, last_y = points[-1]

    return (
        f'<svg class="metric-spark" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">'
        f'<path d="{area}" fill="{color}" fill-opacity="0.12"/>'
        f'<path class="spark-line" d="{line}" pathLength="1" fill="none" '
        f'stroke="{color}" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"/>'
        f'<circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="2.6" fill="{color}"/>'
        "</svg>"
    )


def metric_card(label, value, caption="", tone="accent", spark=None):
    """spark: optional list of numbers drawn as a small trend line."""
    color = TONES.get(tone, tone)
    st.markdown(
        f'<div class="metric-card" style="--accent:{color}">'
        f'<div class="metric-label">{esc(label)}</div>'
        f'<div class="metric-value">{esc(value)}</div>'
        f'<div class="metric-caption">{esc(caption)}</div>'
        f"{sparkline(spark, color)}"
        "</div>",
        unsafe_allow_html=True,
    )


def callout(kind, text):
    """kind: success | warning | danger | info"""
    st.markdown(
        f'<div class="callout {kind}">{esc(text)}</div>',
        unsafe_allow_html=True,
    )


def budget_bar(label, spent, limit):
    ratio = spent / limit if limit > 0 else 0
    tone = "income" if ratio < 0.8 else ("warning" if ratio < 1 else "expense")
    left = limit - spent
    foot = (
        f"{format_money(left)} left"
        if left >= 0
        else f"Over by {format_money(-left)}"
    )
    st.markdown(
        '<div class="bbar">'
        '<div class="bbar-head">'
        f'<span class="bbar-label">{esc(label)}</span>'
        f'<span class="bbar-amount">{esc(format_money(spent))} / '
        f"{esc(format_money(limit))} · {ratio:.0%}</span>"
        "</div>"
        '<div class="bbar-track">'
        f'<div class="bbar-fill" style="width:{min(ratio, 1) * 100:.1f}%;'
        f'background:{TONES[tone]}"></div>'
        "</div>"
        f'<div class="bbar-foot">{esc(foot)}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def transaction_list(rows):
    """rows: iterable of (type, category, amount, description, date)."""
    items = []
    for tx_type, category, amount, description, tx_date in rows:
        is_income = tx_type == "Income"
        kind = "income" if is_income else "expense"
        sign = "+" if is_income else "-"
        icon = "+" if is_income else "−"
        sub = " · ".join(part for part in (tx_date, description) if part)
        items.append(
            '<div class="tx-row">'
            f'<div class="tx-icon {kind}">{icon}</div>'
            '<div class="tx-main">'
            f'<div class="tx-title">{esc(category)}</div>'
            f'<div class="tx-sub">{esc(sub)}</div>'
            "</div>"
            f'<div class="tx-amount {kind}">{sign}{esc(format_money(amount))}</div>'
            "</div>"
        )
    st.markdown("".join(items), unsafe_allow_html=True)


def stat_row(label, value, sub=""):
    sub_html = f'<div class="stat-sub">{esc(sub)}</div>' if sub else ""
    st.markdown(
        '<div class="stat-row">'
        f'<div><div class="stat-label">{esc(label)}</div>{sub_html}</div>'
        f'<div class="stat-value">{esc(value)}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


# =========================
# PLOTLY
# =========================

GRID = "#2E394A"


def style_fig(fig, height=320, legend=True, axes=True, horizontal=False):
    """Apply the shared dark style to a Plotly figure."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=4, r=8, t=36 if legend else 8, b=4),
        font=dict(
            family="Inter, Segoe UI, sans-serif",
            color=COLORS["muted"],
            size=12,
        ),
        showlegend=legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=COLORS["card"],
            bordercolor=COLORS["border"],
            font=dict(color=COLORS["text"], size=12),
        ),
    )

    if axes:
        money_axis = dict(
            showgrid=True,
            gridcolor=GRID,
            zeroline=False,
            showline=False,
            tickprefix="₸",
            tickformat="~s",
            tickfont=dict(size=11),
        )
        plain_axis = dict(
            showgrid=False,
            zeroline=False,
            showline=False,
            tickfont=dict(size=11),
        )
        fig.update_xaxes(**(money_axis if horizontal else plain_axis))
        fig.update_yaxes(**(plain_axis if horizontal else money_axis))

    return fig


def donut_chart(categories, amounts, height=300):
    total = sum(amounts)

    fig = go.Figure(
        go.Pie(
            labels=list(categories),
            values=list(amounts),
            hole=0.64,
            sort=False,
            textinfo="none",
            marker=dict(
                colors=[category_color(c) for c in categories],
                line=dict(color=COLORS["bg"], width=2),
            ),
            hovertemplate=(
                "<b>%{label}</b><br>₸%{value:,.0f} · %{percent}"
                "<extra></extra>"
            ),
        )
    )

    style_fig(fig, height=height, legend=True, axes=False)

    fig.update_layout(
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.02,
            bgcolor="rgba(0,0,0,0)",
        ),
        annotations=[
            dict(
                text=(
                    f"<span style='font-size:18px;color:{COLORS['text']}'>"
                    f"<b>{format_money(total)}</b></span><br>"
                    "<span style='font-size:11px'>spent</span>"
                ),
                x=0.36,
                y=0.5,
                xref="paper",
                yref="paper",
                showarrow=False,
            )
        ],
    )
    # keep the donut centered in the left part of the figure
    fig.update_traces(domain=dict(x=[0, 0.72]))

    return fig
