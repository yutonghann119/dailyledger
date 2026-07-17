import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import date
import calendar
import sys
import os
from textwrap import dedent

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import (
    init_db,
    get_current_month_transactions,
    get_monthly_income,
    get_monthly_expense,
    get_recent_transactions,
    get_category_summary,
    get_daily_trend_data,
)
from config import CATEGORY_COLORS


SVG_ICONS = {
    "expense": """<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12V7H5a2 2 0 0 1-2-2c0-1.1.9-2 2-2h16v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0-2 2c0 1.1.9 2 2 2h4v-4h-4z"/></svg>""",
    "income": """<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/></svg>""",
    "balance": """<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2 2 6.477 2 12s4.477 10 10 10z"/><path d="M7 12h10"/><path d="M12 7v10"/></svg>""",
    "today": """<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>""",
}


def format_currency(amount):
    return f"{amount:,.2f}"


def get_today_summary():
    today = str(date.today())
    transactions = get_current_month_transactions()
    expense = sum(t[1] for t in transactions if t[3] == today and (len(t) < 6 or t[5] == "expense"))
    income = sum(t[1] for t in transactions if t[3] == today and len(t) >= 6 and t[5] == "income")
    return expense, income


def build_trend_data():
    today = date.today()
    return get_daily_trend_data(today.year, today.month)


def category_badge(category):
    color = CATEGORY_COLORS.get(category, "#6366f1")
    return f"""
    <div style="width: 36px; height: 36px; border-radius: 10px; background: {color}15; color: {color}; display: flex; align-items: center; justify-content: center; font-size: 0.85rem; font-weight: 700;">
        {category[0]}
    </div>
    """


def render_summary_card(col, icon, title, amount, subtitle, color_class="default"):
    color_styles = {
        "expense": "color: #ef4444;",
        "income": "color: #22c55e;",
        "balance": "color: #6366f1;",
        "today": "color: #f59e0b;",
        "default": "color: #1e293b;",
    }
    amount_color = color_styles.get(color_class, color_styles["default"])
    icon_color = {
        "expense": "#ef4444",
        "income": "#22c55e",
        "balance": "#6366f1",
        "today": "#f59e0b",
        "default": "#64748b",
    }.get(color_class, "#64748b")

    col.markdown(
        f"""
        <div class="card" style="padding: 1.25rem;">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.75rem;">
                <span style="color: #64748b; font-size: 0.9rem; font-weight: 500;">{title}</span>
                <span style="color: {icon_color};">{icon}</span>
            </div>
            <div style="font-size: 1.75rem; font-weight: 700; {amount_color} margin-bottom: 0.35rem;">¥{amount}</div>
            <div style="color: #94a3b8; font-size: 0.8rem;">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_trend_chart():
    df = build_trend_data()

    tick_text = df["tick_date"].tolist()
    tick_vals = [d for d, t in zip(df["date"], tick_text) if t]
    tick_labels = [t for t in tick_text if t]

    bar_colors = ["#6366f1" if v > 0 else "rgba(99, 102, 241, 0.12)" for v in df["expense"]]
    text_values = [f"¥{v:,.0f}" if v > 0 else "" for v in df["expense"]]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["date"],
            y=df["expense"],
            width=24 * 60 * 60 * 1000,
            marker=dict(
                color=bar_colors,
                line=dict(width=0),
            ),
            text=text_values,
            textposition="outside",
            textfont=dict(size=10, color="#6366f1"),
            name="支出",
            hovertemplate="%{x|%Y-%m-%d}<br>支出 ¥%{y:,.2f}<extra></extra>",
        )
    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=30),
        xaxis=dict(
            title="",
            showgrid=False,
            zeroline=False,
            tickfont=dict(size=11, color="#64748b"),
            tickmode="array",
            tickvals=tick_vals,
            ticktext=tick_labels,
            type="date",
        ),
        yaxis=dict(
            title="",
            showgrid=True,
            gridcolor="rgba(226, 232, 240, 0.6)",
            zeroline=False,
            tickfont=dict(size=11, color="#64748b"),
            tickprefix="¥",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        showlegend=False,
        height=300,
        bargap=0.25,
    )

    return fig


def render_donut_chart(category_summary):
    labels = [item[0] for item in category_summary]
    values = [item[1] for item in category_summary]
    total = sum(values)

    colors = [CATEGORY_COLORS.get(cat, "#6366f1") for cat in labels]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.75,
                marker=dict(colors=colors, line=dict(color="#ffffff", width=2)),
                textinfo="none",
                hovertemplate="%{label}: ¥%{value:.2f}<extra></extra>",
            )
        ]
    )

    fig.update_layout(
        annotations=[
            dict(
                text=f"本月支出\n¥{format_currency(total)}",
                showarrow=False,
                font=dict(size=13, color="#1e293b", family="Inter, PingFang SC, Microsoft YaHei"),
                x=0.5,
                y=0.5,
            )
        ],
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0),
        height=220,
    )

    return fig, total


def show():
    init_db()

    today = date.today()
    monthly_expense = get_monthly_expense()
    monthly_income = get_monthly_income()
    monthly_balance = monthly_income - monthly_expense
    today_expense, _ = get_today_summary()
    transactions = get_current_month_transactions()
    transactions_count = len(transactions)
    recent_transactions = get_recent_transactions(5)
    category_summary = get_category_summary(t_type="expense")

    # 顶部欢迎区域
    header_col1, header_col2 = st.columns([3, 1])
    with header_col1:
        st.title("财务概览")
        st.markdown(
            "<p style='color: #64748b; margin-top: -0.5rem;'>清楚掌握每一笔收支，让消费更有计划。</p>",
            unsafe_allow_html=True,
        )
    with header_col2:
        st.markdown("<div style='height: 1.1rem;'></div>", unsafe_allow_html=True)
        add_btn_col = st.container(key="add_btn_container")
        with add_btn_col:
            if st.button(
                "+ 记一笔",
                type="primary",
                use_container_width=False,
                key="dashboard_add_btn",
            ):
                st.query_params.page = "add"
                st.rerun()
        st.markdown(
            """
            <style>
            .st-key-add_btn_container div[data-testid="stButton"] > button {
                min-width: 140px !important;
                max-width: 160px !important;
                width: 100% !important;
                height: 48px !important;
                border-radius: 12px !important;
                font-size: 0.95rem !important;
                font-weight: 600 !important;
                white-space: nowrap !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                gap: 6px !important;
                background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
                box-shadow: 0 4px 14px rgba(99, 102, 241, 0.25) !important;
                float: right;
            }
            .st-key-add_btn_container div[data-testid="stButton"] > button:hover {
                transform: translateY(-1px) !important;
                box-shadow: 0 6px 20px rgba(99, 102, 241, 0.35) !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    # 如果没有任何账目，显示空状态
    if not transactions:
        st.markdown(
            """
            <div class="card" style="text-align: center; padding: 3rem 1.5rem;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">📝</div>
                <h3 style="margin-bottom: 0.5rem;">还没有账目</h3>
                <p style="color: #64748b; margin-bottom: 1.5rem;">还没有账目，先记录今天的第一笔吧</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("记一笔", use_container_width=False, type="primary"):
            st.query_params.page = "add"
            st.rerun()
        return

    # 核心数据卡片
    col1, col2, col3, col4 = st.columns(4)
    render_summary_card(col1, SVG_ICONS["expense"], "本月支出", format_currency(monthly_expense), f"本月共记录 {transactions_count} 笔", "expense")
    render_summary_card(col2, SVG_ICONS["income"], "本月收入", format_currency(monthly_income), "本月收入总额", "income")
    render_summary_card(col3, SVG_ICONS["balance"], "本月结余", format_currency(monthly_balance), "收入 - 支出", "balance")
    render_summary_card(col4, SVG_ICONS["today"], "今日支出", format_currency(today_expense), f"{today.month} 月 {today.day} 日", "today")

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # 趋势图 + 分类占比
    trend_col, donut_col = st.columns([2, 1])
    with trend_col:
        st.markdown(
            """
            <div class="card" style="padding: 1.5rem;">
                <div style="font-size: 1.05rem; font-weight: 600; color: #1e293b; margin-bottom: 0.5rem;">本月支出趋势</div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(render_trend_chart(), use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with donut_col:
        st.markdown(
            """
            <div class="card" style="padding: 1.5rem;">
                <div style="font-size: 1.05rem; font-weight: 600; color: #1e293b; margin-bottom: 0.5rem;">分类占比</div>
            """,
            unsafe_allow_html=True,
        )
        if category_summary:
            fig, total = render_donut_chart(category_summary)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            st.markdown("<div style='margin-top: 0.75rem; display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;'>", unsafe_allow_html=True)
            for cat, amount in category_summary:
                percentage = (amount / total * 100) if total else 0
                color = CATEGORY_COLORS.get(cat, "#6366f1")
                st.markdown(
                    f"""
                    <div style="display: flex; align-items: center; justify-content: space-between; font-size: 0.8rem;">
                        <div style="display: flex; align-items: center; gap: 0.4rem;">
                            <span style="width: 7px; height: 7px; border-radius: 50%; background: {color};"></span>
                            <span style="color: #1e293b;">{cat}</span>
                        </div>
                        <div style="color: #64748b;">{percentage:.1f}%</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown('<p style="color: #64748b;">暂无分类数据</p>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # 最近账单
    def _fmt_date(d_str):
        d = pd.to_datetime(d_str, errors="coerce")
        if pd.isna(d):
            return d_str
        return f"{d.month}月{d.day}日"

    recent_html = dedent("""
    <div class="card" style="padding: 1.5rem;">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem;">
            <h3 style="margin: 0; font-size: 1.05rem;">最近账单</h3>
            <a href="?page=list" style="color: #6366f1; font-size: 0.85rem; text-decoration: none; font-weight: 500;">查看全部 →</a>
        </div>
    """).strip()

    if recent_transactions:
        for t in recent_transactions:
            _, amount, category, t_date, note, t_type = t
            display_name = note if note else category
            color = CATEGORY_COLORS.get(category, "#6366f1")
            if t_type == "income":
                sign = "+"
                amount_color = "#22c55e"
            else:
                sign = "-"
                amount_color = "#ef4444"

            item_html = dedent(f"""
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 0.85rem 0; border-bottom: 1px solid #f1f5f9;">
                <div style="display: flex; align-items: center; gap: 0.75rem;">
                    <div style="width: 36px; height: 36px; border-radius: 10px; background: {color}15; color: {color}; display: flex; align-items: center; justify-content: center; font-size: 0.85rem; font-weight: 700;">
                        {category[0]}
                    </div>
                    <div>
                        <div style="font-weight: 600; color: #1e293b;">{display_name}</div>
                        <div style="font-size: 0.8rem; color: #94a3b8;">{category} · {_fmt_date(t_date)}</div>
                    </div>
                </div>
                <div style="font-weight: 700; color: {amount_color}; font-size: 1.05rem;">{sign}¥{format_currency(amount)}</div>
            </div>
            """).strip()

            recent_html += item_html
        recent_html += "</div>"
    else:
        recent_html += '<p style="color: #64748b;">暂无账单</p></div>'

    st.markdown(recent_html, unsafe_allow_html=True)
