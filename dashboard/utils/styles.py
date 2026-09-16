"""UI Styling, custom CSS, and reusable components for Streamlit dashboard."""

import streamlit as st

COLORS = {
    "primary": "#3B82F6",       # Bright Blue
    "secondary": "#60A5FA",     # Soft Blue
    "accent": "#10B981",        # Emerald Green
    "warning": "#F59E0B",       # Amber
    "danger": "#EF4444",        # Red
    "background": "#0E1117",    # Dark background
    "card": "#1A1F2E",          # Slate Card background
    "card_border": "#2E384D",   # Border color
    "text": "#F8FAFC",          # Bright text
    "muted": "#94A3B8",         # Muted grey text
    "gradient": "linear-gradient(135deg, #3B82F6, #8B5CF6)",
}

PALETTE = [
    "#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", 
    "#EC4899", "#06B6D4", "#F97316", "#6366F1"
]


def inject_css() -> None:
    """Inject modern CSS styling for cards, headers, and UI widgets."""
    custom_css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}

    /* Hide default Streamlit deploy button & padding tweaks */
    header[data-testid="stHeader"] {{
        background: rgba(14, 17, 23, 0.85);
        backdrop-filter: blur(10px);
    }}
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }}

    /* KPI Card styling */
    .kpi-card {{
        background: linear-gradient(145deg, rgba(26, 31, 46, 0.95), rgba(18, 22, 34, 0.85));
        border: 1px solid {COLORS['card_border']};
        border-radius: 12px;
        padding: 20px 22px;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }}
    .kpi-card:hover {{
        transform: translateY(-2px);
        border-color: {COLORS['primary']};
    }}
    .kpi-title {{
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: {COLORS['muted']};
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 6px;
    }}
    .kpi-value {{
        font-size: 1.85rem;
        font-weight: 800;
        color: {COLORS['text']};
        line-height: 1.2;
    }}
    .kpi-delta {{
        font-size: 0.8rem;
        font-weight: 500;
        margin-top: 6px;
        color: {COLORS['accent']};
    }}
    .kpi-note {{
        font-size: 0.72rem;
        color: {COLORS['muted']};
        margin-top: 4px;
    }}

    /* Section Header */
    .section-header {{
        margin-top: 1.8rem;
        margin-bottom: 1.2rem;
        padding-bottom: 0.6rem;
        border-bottom: 1px solid {COLORS['card_border']};
    }}
    .section-title {{
        font-size: 1.35rem;
        font-weight: 700;
        color: {COLORS['text']};
        display: flex;
        align-items: center;
        gap: 8px;
    }}
    .section-subtitle {{
        font-size: 0.85rem;
        color: {COLORS['muted']};
        margin-top: 3px;
    }}

    /* Callout & info banners */
    .insight-box {{
        background: rgba(59, 130, 246, 0.08);
        border-left: 4px solid {COLORS['primary']};
        border-radius: 0 8px 8px 0;
        padding: 12px 18px;
        margin: 15px 0;
        font-size: 0.9rem;
        color: #E2E8F0;
    }}
    .insight-title {{
        font-weight: 700;
        color: {COLORS['secondary']};
        margin-bottom: 4px;
    }}

    /* Custom pill badge */
    .badge {{
        display: inline-block;
        padding: 3px 9px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }}
    .badge-high {{
        background-color: rgba(16, 185, 129, 0.18);
        color: #34D399;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }}
    .badge-medium {{
        background-color: rgba(245, 158, 11, 0.18);
        color: #FBBF24;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }}
    .badge-low {{
        background-color: rgba(239, 68, 68, 0.18);
        color: #F87171;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }}

    /* Sidebar tweaks */
    section[data-testid="stSidebar"] {{
        background-color: #121622;
        border-right: 1px solid {COLORS['card_border']};
    }}
    .sidebar-header-box {{
        padding: 16px 8px;
        margin-bottom: 12px;
        border-bottom: 1px solid {COLORS['card_border']};
    }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def kpi_card(title: str, value: str, delta: str | None = None, icon: str = "", note: str | None = None) -> None:
    """Render a styled KPI metric card."""
    delta_html = f'<div class="kpi-delta">{delta}</div>' if delta else ""
    note_html = f'<div class="kpi-note">{note}</div>' if note else ""
    icon_html = f"<span>{icon}</span>" if icon else ""

    html = f"""
    <div class="kpi-card">
        <div class="kpi-title">{icon_html} {title}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
        {note_html}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def section_header(title: str, subtitle: str | None = None, icon: str = "") -> None:
    """Render a section header with title, subtitle, and divider."""
    icon_html = f"<span>{icon}</span>" if icon else ""
    sub_html = f'<div class="section-subtitle">{subtitle}</div>' if subtitle else ""
    html = f"""
    <div class="section-header">
        <div class="section-title">{icon_html} {title}</div>
        {sub_html}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def insight_box(title: str, content: str, icon: str = "💡") -> None:
    """Render an insight callout box."""
    html = f"""
    <div class="insight-box">
        <div class="insight-title">{icon} {title}</div>
        <div>{content}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
