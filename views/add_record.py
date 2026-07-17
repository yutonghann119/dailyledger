import streamlit as st
from datetime import date
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import EXPENSE_CATEGORIES, INCOME_CATEGORIES, CATEGORY_COLORS
from database import add_transaction, init_db



def category_picker(current_type, current_category):
    categories = INCOME_CATEGORIES if current_type == "income" else EXPENSE_CATEGORIES
    st.markdown(
        '<p style="color: #64748b; margin-bottom: 1rem;">请选择一个分类</p>',
        unsafe_allow_html=True,
    )

    cols = st.columns(3)
    for i, cat in enumerate(categories):
        with cols[i % 3]:
            is_selected = current_category == cat
            btn_type = "primary" if is_selected else "secondary"
            if st.button(cat, key=f"pick_cat_{cat}", use_container_width=True, type=btn_type):
                st.session_state.selected_category = cat
                st.rerun()

    if st.button("取消", key="cancel_category", use_container_width=True):
        st.rerun()


def show():
    init_db()

    if "transaction_type" not in st.session_state:
        st.session_state.transaction_type = "expense"
    if "selected_category" not in st.session_state:
        st.session_state.selected_category = EXPENSE_CATEGORIES[0]
    if "amount_input" not in st.session_state:
        st.session_state.amount_input = ""
    if "note_input" not in st.session_state:
        st.session_state.note_input = ""

    # 页面顶部安全间距
    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)
    st.title("记一笔")
    st.markdown(
        "<p style='color: #64748b; margin-top: 0.25rem; margin-bottom: 2rem;'>记录当下的每一笔收支。</p>",
        unsafe_allow_html=True,
    )

    # 表单容器：单列居中，最大宽度 640px
    left_spacer, center_col, right_spacer = st.columns([1, 2, 1])
    with center_col:
        with st.container(key="add_record_form"):
            # 支出/收入切换
            tcol1, tcol2 = st.columns(2)
            with tcol1:
                expense_type = (
                    "primary" if st.session_state.transaction_type == "expense" else "secondary"
                )
                if st.button(
                    "支出", key="type_expense", use_container_width=True, type=expense_type
                ):
                    st.session_state.transaction_type = "expense"
                    if st.session_state.selected_category not in EXPENSE_CATEGORIES:
                        st.session_state.selected_category = EXPENSE_CATEGORIES[0]
                    st.rerun()
            with tcol2:
                income_type = (
                    "primary" if st.session_state.transaction_type == "income" else "secondary"
                )
                if st.button(
                    "收入", key="type_income", use_container_width=True, type=income_type
                ):
                    st.session_state.transaction_type = "income"
                    if st.session_state.selected_category not in INCOME_CATEGORIES:
                        st.session_state.selected_category = INCOME_CATEGORIES[0]
                    st.rerun()

            st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

            # 金额输入
            st.markdown(
                '<p style="color: #64748b; font-size: 0.85rem; margin-bottom: 0.35rem; font-weight: 500;">金额</p>',
                unsafe_allow_html=True,
            )
            amount = st.text_input(
                "金额",
                value=st.session_state.amount_input,
                placeholder="0.00",
                key="amount_input",
                label_visibility="collapsed",
            )

            st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

            # 分类选择
            current_cat = st.session_state.selected_category
            st.markdown(
                '<p style="color: #64748b; font-size: 0.85rem; margin-bottom: 0.35rem; font-weight: 500;">分类</p>',
                unsafe_allow_html=True,
            )
            if st.button(
                f"{current_cat}  ›",
                key="open_category",
                use_container_width=True,
                type="secondary",
            ):
                category_picker(st.session_state.transaction_type, current_cat)

            st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

            # 日期
            st.markdown(
                '<p style="color: #64748b; font-size: 0.85rem; margin-bottom: 0.35rem; font-weight: 500;">日期</p>',
                unsafe_allow_html=True,
            )
            t_date = st.date_input("日期", value=date.today(), label_visibility="collapsed")

            st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

            # 备注
            st.markdown(
                '<p style="color: #64748b; font-size: 0.85rem; margin-bottom: 0.35rem; font-weight: 500;">备注</p>',
                unsafe_allow_html=True,
            )
            note = st.text_input(
                "备注",
                value=st.session_state.note_input,
                placeholder="例如：午餐、地铁月卡、生日礼物……",
                key="note_input",
                label_visibility="collapsed",
            )

            st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

            # 保存
            save_label = (
                "保存支出" if st.session_state.transaction_type == "expense" else "保存收入"
            )
            if st.button(save_label, key="save_transaction", use_container_width=True, type="primary"):
                amount_str = amount.strip()
                try:
                    amount_value = float(amount_str)
                except ValueError:
                    amount_value = 0.0

                if not amount_str or amount_value <= 0:
                    st.error("请输入大于 0 的金额")
                elif not st.session_state.selected_category:
                    st.error("请选择分类")
                else:
                    add_transaction(
                        amount_value,
                        st.session_state.selected_category,
                        str(t_date),
                        note,
                        st.session_state.transaction_type,
                    )
                    st.toast("记录已成功保存", icon="✅")
                    # 重置表单
                    for key in ("amount_input", "note_input"):
                        if key in st.session_state:
                            del st.session_state[key]
                    st.session_state.selected_category = (
                        EXPENSE_CATEGORIES[0]
                        if st.session_state.transaction_type == "expense"
                        else INCOME_CATEGORIES[0]
                    )
                    st.rerun()

    # 底部安全间距，确保保存按钮不会被遮挡
    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)
