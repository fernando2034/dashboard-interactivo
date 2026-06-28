import textwrap
import streamlit as st

COUNTRY_TO_ISO3 = {
    "Argentina": "ARG",
    "Austria": "AUT",
    "Belgium": "BEL",
    "Brazil": "BRA",
    "Canada": "CAN",
    "Denmark": "DNK",
    "Finland": "FIN",
    "France": "FRA",
    "Germany": "DEU",
    "Ireland": "IRL",
    "Italy": "ITA",
    "Mexico": "MEX",
    "Norway": "NOR",
    "Poland": "POL",
    "Portugal": "PRT",
    "Spain": "ESP",
    "Sweden": "SWE",
    "Switzerland": "CHE",
    "UK": "GBR",
    "USA": "USA",
    "Venezuela": "VEN",
}

COUNTRY_DISPLAY_NAME = {
    "UK": "Reino Unido",
    "USA": "Estados Unidos",
}


def to_iso3(country: str):
    return COUNTRY_TO_ISO3.get(country)


def display_country(country: str):
    return COUNTRY_DISPLAY_NAME.get(country, country)


def fmt_currency(value: float, decimals: int = 0) -> str:
    if value is None:
        return "$0"
    return f"${value:,.{decimals}f}"


def fmt_number(value, decimals: int = 0) -> str:
    if value is None:
        return "0"
    return f"{value:,.{decimals}f}"


def pct_change(current: float, previous: float):
    if previous in (0, None) or current is None:
        return None
    return (current - previous) / previous * 100


PALETTE = {
    "primary": "#6366F1",
    "primary_light": "#818CF8",
    "secondary": "#EC4899",
    "accent": "#FBBF24",
    "success": "#22D3EE",
    "danger": "#FB7185",
    "neutral": "#94A3B8",
    "bg_card": "#0B1020",
}

SEQUENTIAL_SCALE = [
    [0.0, "#1E1B4B"],
    [0.25, "#4338CA"],
    [0.5, "#6366F1"],
    [0.75, "#A855F7"],
    [1.0, "#F472B6"],
]

CATEGORICAL_SEQUENCE = [
    "#6366F1", "#EC4899", "#FBBF24", "#22D3EE",
    "#A855F7", "#34D399", "#FB7185", "#60A5FA",
]

GRADIENT_TEXT = "linear-gradient(135deg, #818CF8 0%, #EC4899 50%, #FBBF24 100%)"


ICONS = {
    "home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20z"/></svg>',
    "box": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="M3.3 7 12 12l8.7-5"/><path d="M12 22V12"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "user-tie": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M6 21v-2a6 6 0 0 1 12 0v2"/><path d="M12 12v4"/></svg>',
    "file-text": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5z"/><path d="M14 2v6h6"/><path d="M9 13h6"/><path d="M9 17h6"/></svg>',
    "dollar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "cart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/></svg>',
    "tag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1.5"/></svg>',
    "layers": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>',
    "compass": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>',
    "calendar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4"/><path d="M8 2v4"/><path d="M3 10h18"/></svg>',
    "package": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16.5 9.4 7.55 4.24"/><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg>',
    "trending-up": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
    "sparkles": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.9 4.4L6 9l4.4 1.9L12 15l1.6-4.1L18 9l-4.1-1.6Z"/><path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/></svg>',
    "target": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "download": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    "map-pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
}


def icon(name: str, size: int = 16, color: str = "currentColor", stroke_width: float = 2):
    svg = ICONS.get(name, "")
    svg = svg.replace('stroke-width="2"', f'stroke-width="{stroke_width}"')
    return f'<span style="display:inline-flex;vertical-align:middle;width:{size}px;height:{size}px;color:{color};">{svg}</span>'


def icon_title(name: str, text: str, size: int = 20, color: str = "#E2E8F0"):
    return f'<div style="display:flex;align-items:center;gap:9px;">{icon(name, size, color)}<span>{text}</span></div>'


def _flatten_html(html: str) -> str:
    return "\n".join(line.strip() for line in html.strip().splitlines() if line.strip())


def md(html: str):
    st.markdown(_flatten_html(html), unsafe_allow_html=True)


def inject_css():
    md(
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">'
    )

    css = textwrap.dedent("""
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, sans-serif;
    }
    h1, h2, h3 {
        font-family: 'Sora', sans-serif !important;
        letter-spacing: -0.01em;
    }
    #MainMenu, footer, header { visibility: hidden; }
    .stApp {
        background:
            radial-gradient(circle at 8% 8%, rgba(99,102,241,0.16), transparent 38%),
            radial-gradient(circle at 92% 18%, rgba(236,72,153,0.13), transparent 42%),
            radial-gradient(circle at 50% 100%, rgba(34,211,238,0.08), transparent 50%),
            #05070F;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0A0E1A 0%, #070A14 100%);
        border-right: 1px solid rgba(99,102,241,0.15);
    }
    .hero-title {
        font-family: 'Sora', sans-serif;
        font-weight: 800;
        font-size: 2.4rem;
        line-height: 1.15;
        background: linear-gradient(135deg, #FFFFFF 0%, #C7D2FE 55%, #F0ABFC 100%);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        margin-bottom: 2px;
    }
    .hero-sub {
        font-size: 0.95rem;
        color: #8B93A7;
        font-weight: 450;
        max-width: 720px;
        line-height: 1.5;
        margin-bottom: 6px;
    }
    .badge-row { display:flex; gap:8px; margin: 10px 0 4px 0; flex-wrap: wrap; }
    .badge {
        display:inline-flex; align-items:center; gap:6px;
        padding: 5px 12px; border-radius: 100px;
        background: rgba(99,102,241,0.10);
        border: 1px solid rgba(99,102,241,0.30);
        color: #C7D2FE; font-size: 0.74rem; font-weight: 600;
        letter-spacing: 0.02em;
    }
    .kpi-card {
        position: relative;
        background: linear-gradient(155deg, rgba(20,24,40,0.95) 0%, rgba(10,13,24,0.95) 100%);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 18px;
        padding: 20px 22px;
        box-shadow: 0 10px 30px -10px rgba(0,0,0,0.5);
        overflow: hidden;
        transition: border-color 0.2s ease;
    }
    .kpi-card::before {
        content: "";
        position: absolute; inset: 0;
        background: var(--kpi-glow, radial-gradient(circle at 100% 0%, rgba(99,102,241,0.18), transparent 60%));
        pointer-events: none;
    }
    .kpi-card:hover { border-color: rgba(255,255,255,0.16); }
    .kpi-icon-wrap {
        width: 38px; height: 38px;
        border-radius: 11px;
        display:flex; align-items:center; justify-content:center;
        margin-bottom: 14px;
        position: relative; z-index: 1;
    }
    .kpi-label {
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #7C879E;
        margin-bottom: 5px;
        font-weight: 650;
        position: relative; z-index: 1;
    }
    .kpi-value {
        font-family: 'Sora', sans-serif;
        font-size: 1.85rem;
        font-weight: 750;
        color: #F4F6FB;
        line-height: 1.15;
        position: relative; z-index: 1;
    }
    .kpi-delta-up { color: #34D399; font-size: 0.82rem; font-weight: 650; margin-top: 4px; position: relative; z-index: 1; }
    .kpi-delta-down { color: #FB7185; font-size: 0.82rem; font-weight: 650; margin-top: 4px; position: relative; z-index: 1; }
    .kpi-delta-neutral { color: #7C879E; font-size: 0.82rem; font-weight: 650; margin-top: 4px; position: relative; z-index: 1; }
    .section-title {
        font-family: 'Sora', sans-serif;
        font-size: 1.08rem;
        font-weight: 700;
        color: #EEF1F8;
        margin-top: 6px;
        margin-bottom: 1px;
        display: flex; align-items: center; gap: 9px;
    }
    .section-sub {
        font-size: 0.84rem;
        color: #75809A;
        margin-bottom: 12px;
        margin-left: 1px;
    }
    div[data-testid="stMetric"] { display: none; }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: transparent;
        padding: 0 0 12px 0;
        border-bottom: 1px solid rgba(255,255,255,0.07);
    }
    .stTabs [data-baseweb="tab"] {
        height: 38px;
        border-radius: 999px;
        color: #6B7590;
        font-weight: 600;
        font-size: 0.82rem;
        letter-spacing: 0.02em;
        padding: 0 18px;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.07);
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(99,102,241,0.12);
        color: #A5B4FC;
        border-color: rgba(99,102,241,0.3);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 60%, #EC4899 100%) !important;
        color: #FFFFFF !important;
        border-color: transparent !important;
        box-shadow: 0 4px 15px -3px rgba(99,102,241,0.55), 0 0 0 1px rgba(99,102,241,0.2);
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }
    .stButton > button {
        background: linear-gradient(135deg, #6366F1 0%, #A855F7 60%, #EC4899 100%);
        border: none;
        border-radius: 11px;
        font-weight: 650;
        padding: 0.6rem 1.3rem;
        box-shadow: 0 6px 18px -6px rgba(99,102,241,0.55);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 22px -6px rgba(168,85,247,0.55);
    }
    .stDownloadButton > button {
        background: linear-gradient(135deg, #22D3EE 0%, #6366F1 100%);
        border: none; border-radius: 11px; font-weight: 650;
    }
    div[data-testid="stDataFrame"] {
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.07);
    }
    hr { border-color: rgba(255,255,255,0.08); }
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.35); border-radius: 10px; }
    """)
    css = "\n".join(line.strip() for line in css.splitlines() if line.strip())

    md(f"<style>{css}</style>")


_KPI_GLOWS = [
    "radial-gradient(circle at 100% 0%, rgba(99,102,241,0.25), transparent 60%)",
    "radial-gradient(circle at 100% 0%, rgba(236,72,153,0.22), transparent 60%)",
    "radial-gradient(circle at 100% 0%, rgba(34,211,238,0.22), transparent 60%)",
    "radial-gradient(circle at 100% 0%, rgba(251,191,36,0.22), transparent 60%)",
]

_KPI_ICON_BG = [
    "linear-gradient(135deg, #6366F1, #4338CA)",
    "linear-gradient(135deg, #EC4899, #BE185D)",
    "linear-gradient(135deg, #22D3EE, #0E7490)",
    "linear-gradient(135deg, #FBBF24, #B45309)",
]


def kpi_card(label: str, value: str, icon_name: str = "sparkles", delta: str = None,
             delta_kind: str = "neutral", variant: int = 0):
    glow = _KPI_GLOWS[variant % len(_KPI_GLOWS)]
    icon_bg = _KPI_ICON_BG[variant % len(_KPI_ICON_BG)]
    delta_html = ""
    if delta:
        cls = {"up": "kpi-delta-up", "down": "kpi-delta-down"}.get(delta_kind, "kpi-delta-neutral")
        arrow = {"up": "&#9650;", "down": "&#9660;"}.get(delta_kind, "&#8226;")
        delta_html = f'<div class="{cls}">{arrow} {delta}</div>'
    md(f"""
        <div class="kpi-card" style="--kpi-glow: {glow};">
            <div class="kpi-icon-wrap" style="background:{icon_bg};">
                {icon(icon_name, 19, "#FFFFFF")}
            </div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {delta_html}
        </div>
    """)


def section(icon_name: str, title: str, subtitle: str = None):
    sub_html = f'<div class="section-sub">{subtitle}</div>' if subtitle else ""
    md(f'<div class="section-title">{icon(icon_name, 18, "#A5B4FC")}<span>{title}</span></div>{sub_html}')
