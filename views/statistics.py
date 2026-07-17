import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import date
import calendar
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CATEGORY_COLORS
from database import (
    init_db,
    get_monthly_summary,
    get_statistics,
    get_monthly_compare,
    get_daily_trend_data,
    get_transactions,
)


def format_currency(amount):
    return f"{amount:,.2f}"


def category_icon(category):
    return category[0] if category else "?"


def _prev_month(year, month):
    if month == 1:
        return year - 1, 12
    return year, month - 1


def render_metric_card(col, label, value, subtitle="", color="#1e293b"):
    col.markdown(
        f"""
        <div class="card" style="padding: 1.25rem;">
            <div style="color: #64748b; font-size: 0.85rem; margin-bottom: 0.5rem;">{label}</div>
            <div style="font-size: 1.6rem; font-weight: 700; color: {color}; margin-bottom: 0.25rem;">¥{value}</div>
            <div style="color: #94a3b8; font-size: 0.75rem;">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_donut_chart(df, total, selected_type):
    colors = [CATEGORY_COLORS.get(c, "#94a3b8") for c in df["分类"]]
    center_label = "总支出" if selected_type == "expense" else "总收入"

    fig = go.Figure(
        data=go.Pie(
            labels=df["分类"],
            values=df["总金额"],
            hole=0.75,
            marker=dict(colors=colors, line=dict(color="#ffffff", width=2)),
            textinfo="none",
            hovertemplate="%{label}<br>¥%{value:,.2f}<br>占比 %{percent}<extra></extra>",
        )
    )
    fig.update_layout(
        annotations=[
            dict(
                text=f"{center_label}<br>¥{format_currency(total)}",
                showarrow=False,
                font=dict(size=13, color="#1e293b"),
                x=0.5,
                y=0.5,
            )
        ],
        showlegend=False,
        margin=dict(t=0, b=0, l=0, r=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=240,
    )
    return fig


def render_trend_chart(daily_df, selected_type):
    tick_text = daily_df["tick_date"].tolist()
    tick_vals = [d for d, t in zip(daily_df["date"], tick_text) if t]
    tick_labels = [t for t in tick_text if t]

    fig = go.Figure()

    if selected_type == "expense":
        fig.add_trace(
            go.Scatter(
                x=daily_df["date"],
                y=daily_df["expense"],
                mode="lines+markers",
                name="支出",
                line=dict(color="#ef4444", width=2.5),
                marker=dict(size=[6 if v > 0 else 0 for v in daily_df["expense"]], color="#ef4444"),
                fill="tozeroy",
                fillcolor="rgba(239, 68, 68, 0.08)",
                hovertemplate="%{x|%Y-%m-%d}<br>支出 ¥%{y:,.2f}<extra></extra>",
            )
        )
    elif selected_type == "income":
        fig.add_trace(
            go.Scatter(
                x=daily_df["date"],
                y=daily_df["income"],
                mode="lines+markers",
                name="收入",
                line=dict(color="#22c55e", width=2.5),
                marker=dict(size=[6 if v > 0 else 0 for v in daily_df["income"]], color="#22c55e"),
                fill="tozeroy",
                fillcolor="rgba(34, 197, 94, 0.08)",
                hovertemplate="%{x|%Y-%m-%d}<br>收入 ¥%{y:,.2f}<extra></extra>",
            )
        )
    else:
        fig.add_trace(
            go.Scatter(
                x=daily_df["date"],
                y=daily_df["expense"],
                mode="lines+markers",
                name="支出",
                line=dict(color="#ef4444", width=2.5),
                marker=dict(size=[6 if v > 0 else 0 for v in daily_df["expense"]], color="#ef4444"),
                fill="tozeroy",
                fillcolor="rgba(239, 68, 68, 0.08)",
                hovertemplate="%{x|%Y-%m-%d}<br>支出 ¥%{y:,.2f}<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=daily_df["date"],
                y=daily_df["income"],
                mode="lines+markers",
                name="收入",
                line=dict(color="#22c55e", width=2.5),
                marker=dict(size=[6 if v > 0 else 0 for v in daily_df["income"]], color="#22c55e"),
                fill="tozeroy",
                fillcolor="rgba(34, 197, 94, 0.08)",
                hovertemplate="%{x|%Y-%m-%d}<br>收入 ¥%{y:,.2f}<extra></extra>",
            )
        )

    fig.update_layout(
        margin=dict(t=10, b=30, l=0, r=0),
        xaxis=dict(
            title="",
            showgrid=False,
            tickfont=dict(size=10, color="#64748b"),
            tickmode="array",
            tickvals=tick_vals,
            ticktext=tick_labels,
            type="date",
        ),
        yaxis=dict(
            title="",
            showgrid=True,
            gridcolor="rgba(226, 232, 240, 0.6)",
            tickfont=dict(size=10, color="#64748b"),
            tickprefix="¥",
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        hovermode="x unified",
    )
    return fig


def build_compare_text(selected_type, current_total, prev_total, diff):
    """根据当前/上月金额生成环比文案。"""
    type_label = "支出" if selected_type == "expense" else "收入"
    if prev_total > 0:
        percent = abs(diff / prev_total * 100)
        if diff > 0:
            return f"较上月{type_label}增加 ¥{format_currency(diff)}（+{percent:.1f}%）", "#ef4444"
        elif diff < 0:
            return f"较上月{type_label}减少 ¥{format_currency(abs(diff))}（-{percent:.1f}%）", "#22c55e"
        else:
            return f"与上月{type_label}持平", "#64748b"
    elif current_total > 0:
        return f"上月暂无{type_label}记录，本月{type_label} ¥{format_currency(current_total)}", "#64748b"
    else:
        return f"本月与上月均暂无{type_label}记录", "#64748b"


def show():
    init_db()

    st.title("消费分析")
    st.markdown(
        "<p style='color: #64748b; margin-top: -0.5rem;'>多维度了解您的收支结构与趋势。</p>",
        unsafe_allow_html=True,
    )

    today = date.today()

    # 顶部筛选
    with st.container():
        st.subheader("筛选条件")
        col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
        with col1:
            year = st.selectbox(
                "年份",
                range(2020, today.year + 2),
                index=today.year - 2020,
            )
        with col2:
            month = st.selectbox(
                "月份",
                range(1, 13),
                index=today.month - 1,
            )
        with col3:
            t_type = st.selectbox(
                "收支类型",
                ["支出", "收入", "全部"],
                index=0,
            )
        with col4:
            show_compare = st.toggle("与上月对比", value=True)

    selected_type = None if t_type == "全部" else ("expense" if t_type == "支出" else "income")

    # 数据查询
    daily_df = get_daily_trend_data(year, month)
    total_expense = daily_df["expense"].sum()
    total_income = daily_df["income"].sum()
    transactions = get_transactions(year, month, None, selected_type)
    count = len(transactions)

    if selected_type == "expense":
        current_total = total_expense
        avg = current_total / calendar.monthrange(year, month)[1]
        max_single = daily_df["expense"].max()
        max_single = max_single if max_single > 0 else 0.0
    elif selected_type == "income":
        current_total = total_income
        avg = current_total / calendar.monthrange(year, month)[1]
        max_single = daily_df["income"].max()
        max_single = max_single if max_single > 0 else 0.0
    else:
        current_total = total_expense + total_income
        avg = total_expense / calendar.monthrange(year, month)[1]
        max_single = daily_df["expense"].max() if total_expense > 0 else daily_df["income"].max()

    # 数据概览
    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)
    if selected_type == "expense":
        m1, m2, m3 = st.columns(3)
        render_metric_card(m1, "本月总支出", format_currency(total_expense), "", "#ef4444")
        render_metric_card(m2, "日均支出", format_currency(avg), "按当月天数计算")
        render_metric_card(m3, "最大单笔支出", format_currency(max_single), "")
    elif selected_type == "income":
        m1, m2, m3 = st.columns(3)
        render_metric_card(m1, "本月总收入", format_currency(total_income), "", "#22c55e")
        render_metric_card(m2, "日均收入", format_currency(avg), "按当月天数计算")
        render_metric_card(m3, "最大单笔收入", format_currency(max_single), "")
    else:
        m1, m2, m3, m4 = st.columns(4)
        render_metric_card(m1, "本月总支出", format_currency(total_expense), "", "#ef4444")
        render_metric_card(m2, "本月总收入", format_currency(total_income), "", "#22c55e")
        render_metric_card(m3, "本月结余", format_currency(total_income - total_expense), "", "#6366f1")
        render_metric_card(m4, "记账笔数", str(count), "")

    # 上月对比
    if show_compare:
        prev_year, prev_month = _prev_month(year, month)
        if selected_type == "expense":
            prev_total = get_daily_trend_data(prev_year, prev_month)["expense"].sum()
        elif selected_type == "income":
            prev_total = get_daily_trend_data(prev_year, prev_month)["income"].sum()
        else:
            prev_df = get_daily_trend_data(prev_year, prev_month)
            prev_total = prev_df["expense"].sum() + prev_df["income"].sum()
        diff = current_total - prev_total
        compare_text, compare_color = build_compare_text(selected_type, current_total, prev_total, diff)

        st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="card" style="padding: 1rem 1.25rem;">
                <div style="display: flex; align-items: center; gap: 0.5rem; font-size: 0.95rem; color: {compare_color}; font-weight: 500;">
                    <span>{compare_text}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    # 分类占比 + 排行榜
    statistics = get_statistics(year, month, selected_type)
    if statistics:
        df = pd.DataFrame(statistics, columns=["分类", "总金额"])
        df["总金额"] = df["总金额"].astype(float)
        df = df.sort_values("总金额", ascending=False).reset_index(drop=True)
        total = df["总金额"].sum()

        chart_col, list_col = st.columns([1, 1])
        with chart_col:
            with st.container(key="stats_donut_card"):
                st.markdown(
                    '<div style="font-weight: 600; margin-bottom: 0.75rem; font-size: 1.05rem;">分类占比</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    render_donut_chart(df, total, selected_type),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

        with list_col:
            with st.container(key="stats_rank_card"):
                st.markdown(
                    '<div style="font-weight: 600; margin-bottom: 0.75rem; font-size: 1.05rem;">分类排行榜</div>',
                    unsafe_allow_html=True,
                )
                for _, row in df.iterrows():
                    cat = row["分类"]
                    amount = row["总金额"]
                    percentage = (amount / total * 100) if total else 0
                    color = CATEGORY_COLORS.get(cat, "#94a3b8")
                    st.markdown(
                        f"""
                        <div style="margin-bottom: 0.75rem;">
                            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.35rem;">
                                <div style="display: flex; align-items: center; gap: 0.5rem;">
                                    <div style="width: 28px; height: 28px; border-radius: 50%; background: {color}15; color: {color}; display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 700;">
                                        {category_icon(cat)}
                                    </div>
                                    <span style="font-size: 0.9rem; color: #1e293b;">{cat}</span>
                                </div>
                                <div style="font-size: 0.85rem; color: #64748b;">
                                    ¥{format_currency(amount)} · {percentage:.1f}%
                                </div>
                            </div>
                            <div style="width: 100%; height: 5px; background: #f1f5f9; border-radius: 3px; overflow: hidden;">
                                <div style="width: {percentage:.1f}%; height: 100%; background: {color}; border-radius: 3px;"></div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
    else:
        st.info("暂无分类数据，快去添加一笔吧！")

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    # 每日趋势
    with st.container(key="stats_trend_card"):
        st.markdown(
            '<div style="font-weight: 600; margin-bottom: 0.75rem; font-size: 1.05rem;">每日趋势</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            render_trend_chart(daily_df, selected_type),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    # 消费洞察
    with st.container(key="stats_insights_card"):
        st.markdown(
            '<div style="font-weight: 600; margin-bottom: 0.75rem; font-size: 1.05rem;">消费洞察</div>',
            unsafe_allow_html=True,
        )

        insights = []
        if current_total > 0:
            stats = get_statistics(year, month, selected_type)
            if stats:
                stat_df = pd.DataFrame(stats, columns=["分类", "总金额"])
                stat_df["总金额"] = stat_df["总金额"].astype(float)
                top_cat = stat_df.loc[stat_df["总金额"].idxmax()]
                insights.append((
                    "最高支出分类" if selected_type == "expense" else "最高收入分类",
                    f"{top_cat['分类']}占本月{('支出' if selected_type == 'expense' else '收入')}的 {(top_cat['总金额']/total*100):.1f}%",
                    CATEGORY_COLORS.get(top_cat['分类'], "#6366f1"),
                ))

            if selected_type == "expense" and total_expense > 0:
                top_row = daily_df.loc[daily_df["expense"].idxmax()]
                day_display = top_row["date"].strftime("%m月%d日")
                insights.append((
                    "支出高峰",
                    f"{day_display}支出最高，共 ¥{format_currency(top_row['expense'])}",
                    "#ef4444",
                ))
            elif selected_type == "income" and total_income > 0:
                top_row = daily_df.loc[daily_df["income"].idxmax()]
                day_display = top_row["date"].strftime("%m月%d日")
                insights.append((
                    "收入高峰",
                    f"{day_display}收入最高，共 ¥{format_currency(top_row['income'])}",
                    "#22c55e",
                ))
            elif selected_type is None:
                if total_expense > 0:
                    top_row = daily_df.loc[daily_df["expense"].idxmax()]
                    day_display = top_row["date"].strftime("%m月%d日")
                    insights.append((
                        "支出高峰",
                        f"{day_display}支出最高，共 ¥{format_currency(top_row['expense'])}",
                        "#ef4444",
                    ))
                if total_income > 0:
                    top_row = daily_df.loc[daily_df["income"].idxmax()]
                    day_display = top_row["date"].strftime("%m月%d日")
                    insights.append((
                        "收入高峰",
                        f"{day_display}收入最高，共 ¥{format_currency(top_row['income'])}",
                        "#22c55e",
                    ))

            type_label = "支出" if selected_type == "expense" else ("收入" if selected_type == "income" else "账目")
            insights.append((
                "记账频率",
                f"本月共记录 {count} 笔{type_label}",
                "#6366f1",
            ))

            if show_compare:
                compare_text, _ = build_compare_text(selected_type, current_total, prev_total, diff)
                insights.append((
                    "环比变化",
                    compare_text,
                    "#f59e0b",
                ))

        if insights:
            cols = st.columns(4)
            for i, (title, desc, icon_color) in enumerate(insights):
                with cols[i % 4]:
                    st.markdown(
                        f"""
                        <div style="padding: 1rem; background: #f8fafc; border-radius: 10px; height: 100%;">
                            <div style="display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.5rem;">
                                <span style="width: 8px; height: 8px; border-radius: 50%; background: {icon_color};"></span>
                                <div style="font-size: 0.85rem; color: #64748b; font-weight: 500;">{title}</div>
                            </div>
                            <div style="font-size: 0.95rem; color: #1e293b; font-weight: 600; line-height: 1.4;">{desc}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            st.markdown(
                """
                <div style="text-align: center; padding: 2rem; color: #64748b;">
                    继续记账后，这里会生成更多消费洞察。
                </div>
                """,
                unsafe_allow_html=True,
            )
