import streamlit as st
from views import (
    add_record,
    list_records,
    statistics,
    dashboard,
)


ICONS = {
    "dashboard": """
    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/>
        <rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>
    </svg>
    """,
    "add": """
    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/>
    </svg>
    """,
    "list": """
    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/>
        <line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/>
    </svg>
    """,
    "chart": """
    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>
    </svg>
    """,
    "wallet": """
    <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M20 12V8H6a2 2 0 0 1-2-2c0-1.1.9-2 2-2h12v4"/><path d="M4 6v12a2 2 0 0 0 2 2h14v-4"/><path d="M18 12a2 2 0 0 0-2 2c0 1.1.9 2 2 2h4v-4h-4z"/>
    </svg>
    """,
}

CUSTOM_CSS = """
    <style>
        :root {
            --primary: #6366f1;
            --primary-light: #818cf8;
            --primary-fade: rgba(99, 102, 241, 0.12);
            --background: #F6F8FC;
            --card: #ffffff;
            --text: #1e293b;
            --text-muted: #64748b;
            --border: #e2e8f0;
            --success: #22c55e;
            --danger: #ef4444;
        }

        html, body, [class*="css-"] {
            font-family: "Inter", "PingFang SC", "Microsoft YaHei", sans-serif;
        }

        .stApp {
            background: var(--background) !important;
        }

        .main > .block-container {
            max-width: 1200px;
            padding: 2rem 2.5rem;
        }

        section[data-testid="stSidebar"] {
            width: 240px !important;
            min-width: 240px !important;
            max-width: 240px !important;
            border-right: 1px solid var(--border);
            background: var(--card) !important;
        }

        section[data-testid="stSidebar"] > div {
            background: var(--card) !important;
            padding: 1.5rem 1rem !important;
        }

        .sidebar-brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.5rem 0.75rem 1.5rem 0.75rem;
            border-bottom: 1px solid var(--border);
            margin-bottom: 1rem;
        }

        .sidebar-brand-icon {
            color: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            width: 56px;
            height: 56px;
            background: linear-gradient(135deg, var(--primary), #8b5cf6);
            border-radius: 50%;
            box-shadow: 0 4px 12px rgba(99, 102, 241, 0.25);
            border: 2px solid rgba(255, 255, 255, 0.35);
            flex-shrink: 0;
            transition: all 0.2s ease;
        }

        .sidebar-brand-icon:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 18px rgba(99, 102, 241, 0.35);
        }

        .sidebar-brand-icon svg {
            width: 28px;
            height: 28px;
            stroke-width: 2.2;
        }

        .sidebar-brand-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: var(--text);
            letter-spacing: -0.02em;
        }

        .sidebar-brand-subtitle {
            font-size: 0.75rem;
            color: var(--text-muted);
            margin-top: 0.15rem;
        }

        .sidebar-nav {
            display: flex;
            flex-direction: column;
            gap: 0.4rem;
        }

        .sidebar-nav-item {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.65rem 0.75rem;
            border-radius: 10px;
            color: var(--text-muted);
            font-size: 0.95rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            text-decoration: none;
            border: none;
            background: transparent;
            width: 100%;
            text-align: left;
        }

        .sidebar-nav-item:hover {
            background: #f8fafc;
            color: var(--text);
        }

        .sidebar-nav-item.active {
            background: var(--primary-fade);
            color: var(--primary);
            font-weight: 600;
        }

        .sidebar-nav-item svg {
            flex-shrink: 0;
        }

        .card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1.5rem;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
        }

        .st-key-add_record_form {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 2rem;
            max-width: 640px;
            margin: 0 auto;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
        }

        .st-key-add_record_form div[data-testid="stTextInput"]:has(> div input[aria-label="金额"]) input,
        .st-key-add_record_form div[data-testid="stDateInput"] input,
        .st-key-add_record_form div[data-testid="stTextInput"]:has(> div input[aria-label="备注"]) input {
            background: #ffffff !important;
            border: 1px solid #e2e8f0 !important;
            border-radius: 10px !important;
            height: 44px !important;
            padding-left: 0.875rem !important;
            padding-right: 0.875rem !important;
            color: #1e293b !important;
            font-size: 0.95rem !important;
        }

        .st-key-add_record_form div[data-testid="stTextInput"]:has(> div input[aria-label="金额"]) input {
            font-size: 1.75rem !important;
            font-weight: 700 !important;
            padding-left: 2rem !important;
        }

        .st-key-add_record_form div[data-testid="stDateInput"] > div {
            border-radius: 10px !important;
            border: 1px solid #e2e8f0 !important;
            background: #ffffff !important;
        }

        .st-key-add_record_form div[data-testid="stButton"] > button {
            border-radius: 10px !important;
            height: 44px !important;
            font-size: 0.95rem !important;
            font-weight: 600 !important;
        }

        .st-key-stats_donut_card,
        .st-key-stats_rank_card,
        .st-key-stats_trend_card,
        .st-key-stats_insights_card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1.5rem;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
        }

        .st-key-stats_rank_card > div:last-child,
        .st-key-stats_insights_card > div:last-child {
            margin-bottom: 0 !important;
        }

        h1 {
            color: var(--text);
            font-weight: 700;
            letter-spacing: -0.025em;
            margin-bottom: 0.25rem;
        }

        h2, h3 {
            color: var(--text);
            font-weight: 600;
        }

        div[data-testid="stForm"] {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1.5rem;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
        }

        div[data-testid="stForm"] [data-testid="stFormSubmitButton"] button {
            background: linear-gradient(135deg, var(--primary), #8b5cf6);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 0.65rem 1.2rem;
            font-weight: 600;
            box-shadow: 0 4px 14px rgba(99, 102, 241, 0.25);
            transition: all 0.2s ease;
        }

        div[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.35);
        }

        div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] {
            background: linear-gradient(135deg, var(--primary), #8b5cf6);
            color: white;
            border: none;
            border-radius: 10px;
            box-shadow: 0 4px 14px rgba(99, 102, 241, 0.25);
        }

        div[data-testid="stButton"] button[data-testid="stBaseButton-primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.35);
        }

        div[data-testid="stButton"] button[data-testid="stBaseButton-secondary"] {
            background: white;
            border: 1px solid var(--border);
            color: var(--text);
            border-radius: 10px;
        }

        div[data-testid="stMetric"] {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1.25rem;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
        }

        div[data-testid="stMetric"] label {
            color: var(--text-muted) !important;
            font-size: 0.85rem;
        }

        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: var(--text) !important;
            font-weight: 700;
            font-size: 1.5rem;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid var(--border);
            border-radius: 14px;
            overflow: hidden;
        }
    </style>
"""


def apply_global_styles():
    st.set_page_config(
        page_title="DailyLedger | 个人财务管理",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_sidebar(active_page):
    nav_items = [
        ("dashboard", "首页概览"),
        ("add", "记一笔"),
        ("list", "账单明细"),
        ("chart", "统计分析"),
    ]

    nav_html = ""
    for key, label in nav_items:
        active_class = "active" if active_page == key else ""
        icon = ICONS[key]
        nav_html += f'<a href="?page={key}" target="_self" class="sidebar-nav-item {active_class}">{icon}<span>{label}</span></a>'

    brand_icon = ICONS["wallet"]
    sidebar_html = f"""
    <div class="sidebar-brand">
        <div class="sidebar-brand-icon">{brand_icon}</div>
        <div>
            <div class="sidebar-brand-title">DailyLedger</div>
            <div class="sidebar-brand-subtitle">个人财务管理</div>
        </div>
    </div>
    <div class="sidebar-nav">
        {nav_html}
    </div>
    """
    st.sidebar.html(sidebar_html)


def main():
    apply_global_styles()

    params = st.query_params
    current_page = params.get("page", "dashboard")
    if isinstance(current_page, list):
        current_page = current_page[0]

    # 兼容已删除的旧页面，自动回到首页
    if current_page not in ("dashboard", "add", "list", "chart"):
        current_page = "dashboard"
        st.query_params.page = "dashboard"

    render_sidebar(current_page)

    if current_page == "dashboard":
        dashboard.show()
    elif current_page == "add":
        add_record.show()
    elif current_page == "list":
        list_records.show()
    elif current_page == "chart":
        statistics.show()
    else:
        dashboard.show()


if __name__ == "__main__":
    main()
