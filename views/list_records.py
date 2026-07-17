import streamlit as st
import pandas as pd
from datetime import date, datetime
from textwrap import dedent
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import EXPENSE_CATEGORIES, INCOME_CATEGORIES, CATEGORY_COLORS
from database import get_transactions, delete_transaction, update_transaction, init_db

ALL_CATEGORIES = EXPENSE_CATEGORIES + INCOME_CATEGORIES


TYPE_OPTIONS = ["全部", "支出", "收入"]
CATEGORY_OPTIONS = ["全部"] + ALL_CATEGORIES


def format_currency(amount):
    return f"{amount:,.2f}"


def format_date(d_str):
    d = pd.to_datetime(d_str, errors="coerce")
    if pd.isna(d):
        return d_str
    return f"{d.month}月{d.day}日"


def category_icon(category):
    return category[0] if category else "?"


@st.dialog("编辑账目")
def edit_dialog(record):
    rec_id, rec_amount, rec_category, rec_date, rec_note, rec_type = record

    if "edit_type" not in st.session_state:
        st.session_state.edit_type = rec_type
    if "edit_category" not in st.session_state:
        st.session_state.edit_category = rec_category

    tcol1, tcol2 = st.columns(2)
    with tcol1:
        expense_btn = st.button(
            "支出",
            key="edit_type_expense",
            use_container_width=True,
            type="primary" if st.session_state.edit_type == "expense" else "secondary",
        )
    with tcol2:
        income_btn = st.button(
            "收入",
            key="edit_type_income",
            use_container_width=True,
            type="primary" if st.session_state.edit_type == "income" else "secondary",
        )

    if expense_btn:
        st.session_state.edit_type = "expense"
        if st.session_state.edit_category not in EXPENSE_CATEGORIES:
            st.session_state.edit_category = EXPENSE_CATEGORIES[0]
        st.rerun()
    if income_btn:
        st.session_state.edit_type = "income"
        if st.session_state.edit_category not in INCOME_CATEGORIES:
            st.session_state.edit_category = INCOME_CATEGORIES[0]
        st.rerun()

    categories = INCOME_CATEGORIES if st.session_state.edit_type == "income" else EXPENSE_CATEGORIES
    new_category = st.selectbox(
        "分类",
        categories,
        index=categories.index(st.session_state.edit_category)
        if st.session_state.edit_category in categories
        else 0,
    )
    st.session_state.edit_category = new_category

    new_amount = st.number_input(
        "金额",
        min_value=0.01,
        value=float(rec_amount),
        step=0.01,
        format="%.2f",
    )
    new_date = st.date_input("日期", value=pd.to_datetime(rec_date).date())
    new_note = st.text_input("备注", value=rec_note or "")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("取消", use_container_width=True):
            for k in ("edit_type", "edit_category", "editing_id"):
                st.session_state.pop(k, None)
            st.rerun()
    with col2:
        if st.button("保存", type="primary", use_container_width=True):
            update_transaction(
                rec_id,
                new_amount,
                new_category,
                str(new_date),
                new_note,
                st.session_state.edit_type,
            )
            for k in ("edit_type", "edit_category", "editing_id"):
                st.session_state.pop(k, None)
            st.toast("账目已更新", icon="✅")
            st.rerun()


@st.dialog("确认删除")
def delete_dialog(record):
    rec_id, rec_amount, rec_category, rec_date, rec_note, rec_type = record
    sign = "+" if rec_type == "income" else "-"
    color = "#22c55e" if rec_type == "income" else "#ef4444"
    st.markdown(
        f"""
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <p style="color: #64748b;">确定要删除这条账目吗？</p>
            <div style="font-size: 1.25rem; font-weight: 700; color: {color};">
                {sign}¥{format_currency(rec_amount)}
            </div>
            <div style="color: #94a3b8; font-size: 0.85rem; margin-top: 0.5rem;">
                {rec_category} · {format_date(rec_date)} · {rec_note or '无备注'}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("取消", use_container_width=True):
            st.session_state.pop("deleting_id", None)
            st.rerun()
    with col2:
        if st.button("删除", type="primary", use_container_width=True):
            delete_transaction(rec_id)
            st.session_state.pop("deleting_id", None)
            st.toast("账目已删除", icon="🗑️")
            st.rerun()


def show():
    init_db()

    st.title("账单明细")
    st.markdown(
        "<p style='color: #64748b; margin-top: -0.5rem;'>按月份和分类筛选，管理您的收支记录。</p>",
        unsafe_allow_html=True,
    )

    # 初始化筛选状态
    if "list_year" not in st.session_state:
        st.session_state.list_year = date.today().year
    if "list_month" not in st.session_state:
        st.session_state.list_month = date.today().month
    if "list_type" not in st.session_state:
        st.session_state.list_type = "全部"
    if "list_category" not in st.session_state:
        st.session_state.list_category = "全部"
    if "list_keyword" not in st.session_state:
        st.session_state.list_keyword = ""

    # 筛选条件
    with st.container():
        st.markdown('<div style="font-weight: 600; margin-bottom: 0.75rem;">筛选条件</div>', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
        with col1:
            year = st.selectbox(
                "年份",
                range(2020, date.today().year + 2),
                index=date.today().year - 2020,
                key="list_year",
            )
        with col2:
            month = st.selectbox(
                "月份",
                range(1, 13),
                index=date.today().month - 1,
                key="list_month",
            )
        with col3:
            t_type = st.selectbox(
                "类型",
                TYPE_OPTIONS,
                index=0,
                key="list_type",
            )
        with col4:
            category = st.selectbox(
                "分类",
                CATEGORY_OPTIONS,
                index=0,
                key="list_category",
            )

        kcol1, kcol2 = st.columns([3, 1])
        with kcol1:
            keyword = st.text_input(
                "关键词搜索",
                placeholder="搜索备注或分类...",
                key="list_keyword",
            )
        with kcol2:
            st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
            if st.button("重置筛选", use_container_width=True, type="secondary"):
                st.session_state.list_year = date.today().year
                st.session_state.list_month = date.today().month
                st.session_state.list_type = "全部"
                st.session_state.list_category = "全部"
                st.session_state.list_keyword = ""
                st.rerun()

    selected_type = None
    if t_type == "支出":
        selected_type = "expense"
    elif t_type == "收入":
        selected_type = "income"

    selected_category = category if category != "全部" else None

    transactions = get_transactions(year, month, selected_category, selected_type)

    # 关键词过滤
    if keyword.strip():
        kw = keyword.strip().lower()
        transactions = [
            t for t in transactions
            if (t[4] and kw in t[4].lower()) or (t[2] and kw in t[2].lower())
        ]

    if transactions:
        incomes = sum(t[1] for t in transactions if t[5] == "income")
        expenses = sum(t[1] for t in transactions if t[5] == "expense")
        balance = incomes - expenses

        # 汇总区
        st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)
        total_col1, total_col2, total_col3, total_col4 = st.columns(4)
        with total_col1:
            st.markdown(
                f"""
                <div style="padding: 1rem; border-radius: 12px; background: #ffffff; border: 1px solid #e2e8f0;">
                    <div style="font-size: 0.85rem; color: #64748b;">当前筛选结果</div>
                    <div style="font-size: 1.25rem; font-weight: 700; color: #1e293b; margin-top: 0.25rem;">{len(transactions)} 笔</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with total_col2:
            st.markdown(
                f"""
                <div style="padding: 1rem; border-radius: 12px; background: #ffffff; border: 1px solid #e2e8f0;">
                    <div style="font-size: 0.85rem; color: #64748b;">当月收入</div>
                    <div style="font-size: 1.25rem; font-weight: 700; color: #22c55e; margin-top: 0.25rem;">+¥{format_currency(incomes)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with total_col3:
            st.markdown(
                f"""
                <div style="padding: 1rem; border-radius: 12px; background: #ffffff; border: 1px solid #e2e8f0;">
                    <div style="font-size: 0.85rem; color: #64748b;">当月支出</div>
                    <div style="font-size: 1.25rem; font-weight: 700; color: #ef4444; margin-top: 0.25rem;">-¥{format_currency(expenses)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with total_col4:
            st.markdown(
                f"""
                <div style="padding: 1rem; border-radius: 12px; background: #ffffff; border: 1px solid #e2e8f0;">
                    <div style="font-size: 0.85rem; color: #64748b;">当月结余</div>
                    <div style="font-size: 1.25rem; font-weight: 700; color: #6366f1; margin-top: 0.25rem;">¥{format_currency(balance)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)
        st.markdown('<div style="font-weight: 600; margin-bottom: 0.75rem;">账目列表</div>', unsafe_allow_html=True)

        # 账单列表
        for t in transactions:
            rec_id, rec_amount, rec_category, rec_date, rec_note, rec_type = t
            display_name = rec_note if rec_note else rec_category
            color = CATEGORY_COLORS.get(rec_category, "#6366f1")
            if rec_type == "income":
                sign = "+"
                amount_color = "#22c55e"
                type_label = "收入"
                type_bg = "rgba(34, 197, 94, 0.08)"
                type_color = "#22c55e"
            else:
                sign = "-"
                amount_color = "#ef4444"
                type_label = "支出"
                type_bg = "rgba(239, 68, 68, 0.08)"
                type_color = "#ef4444"

            item_html = dedent(f"""
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 1rem; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; margin-bottom: 0.75rem;">
                <div style="display: flex; align-items: center; gap: 0.75rem;">
                    <div style="width: 40px; height: 40px; border-radius: 10px; background: {color}15; color: {color}; display: flex; align-items: center; justify-content: center; font-size: 0.9rem; font-weight: 700;">
                        {category_icon(rec_category)}
                    </div>
                    <div>
                        <div style="font-weight: 600; color: #1e293b;">{display_name}</div>
                        <div style="font-size: 0.8rem; color: #94a3b8;">{rec_category} · {format_date(rec_date)} · <span style="padding: 1px 6px; border-radius: 4px; background: {type_bg}; color: {type_color}; font-weight: 500;">{type_label}</span></div>
                    </div>
                </div>
                <div style="display: flex; align-items: center; gap: 0.75rem;">
                    <div style="font-weight: 700; color: {amount_color}; font-size: 1.1rem;">{sign}¥{format_currency(rec_amount)}</div>
                </div>
            </div>
            """).strip()

            st.markdown(item_html, unsafe_allow_html=True)

            # 编辑/删除按钮
            ecol1, ecol2 = st.columns([1, 1])
            with ecol1:
                if st.button("编辑", key=f"edit_{rec_id}", use_container_width=True):
                    st.session_state.editing_id = rec_id
                    st.rerun()
            with ecol2:
                if st.button("删除", key=f"delete_{rec_id}", use_container_width=True, type="secondary"):
                    st.session_state.deleting_id = rec_id
                    st.rerun()
    else:
        # 空状态
        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style="text-align: center; padding: 3rem 1.5rem; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">📝</div>
                <h3 style="margin-bottom: 0.5rem; color: #1e293b;">没有找到账目</h3>
                <p style="color: #64748b; margin-bottom: 1.5rem;">当前筛选条件下没有记录，试着清除筛选或新增一笔。</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("清除筛选", use_container_width=True, type="secondary"):
                st.session_state.list_year = date.today().year
                st.session_state.list_month = date.today().month
                st.session_state.list_type = "全部"
                st.session_state.list_category = "全部"
                st.session_state.list_keyword = ""
                st.rerun()
        with col2:
            if st.button("记一笔", use_container_width=True, type="primary"):
                st.query_params.page = "add"
                st.rerun()

    # 触发编辑/删除弹窗
    if "editing_id" in st.session_state and st.session_state.editing_id:
        record = next((t for t in transactions if t[0] == st.session_state.editing_id), None)
        if record:
            edit_dialog(record)

    if "deleting_id" in st.session_state and st.session_state.deleting_id:
        record = next((t for t in transactions if t[0] == st.session_state.deleting_id), None)
        if record:
            delete_dialog(record)
