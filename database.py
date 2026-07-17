import sqlite3
from datetime import date
from collections import defaultdict
import pandas as pd
from config import DATABASE_FILE


def get_daily_trend_data(year=None, month=None):
    """获取指定月份每日收支趋势数据，返回 DataFrame（date, expense, income）。"""
    year = year or date.today().year
    month = month or date.today().month

    transactions = get_transactions(year, month)
    if not transactions:
        date_range = pd.date_range(
            start=f"{year}-{month:02d}-01",
            end=pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0),
            freq="D",
        )
        tick_dates = []
        last_day = len(date_range)
        for i, d in enumerate(date_range, start=1):
            if i == 1 or i == last_day or d.weekday() == 0:
                tick_dates.append(d)
        return pd.DataFrame({
            "date": date_range,
            "expense": [0.0] * len(date_range),
            "income": [0.0] * len(date_range),
            "tick_date": [d.strftime("%m-%d") if d in tick_dates else "" for d in date_range],
        })

    df = pd.DataFrame(transactions, columns=["id", "amount", "category", "date", "note", "type"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["amount"] = df["amount"].astype(float)

    month_df = df[
        (df["date"].dt.year == year) & (df["date"].dt.month == month)
    ].copy()

    daily = (
        month_df.groupby(["date", "type"])["amount"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )
    if "expense" not in daily.columns:
        daily["expense"] = 0.0
    if "income" not in daily.columns:
        daily["income"] = 0.0

    date_range = pd.date_range(
        start=f"{year}-{month:02d}-01",
        end=pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0),
        freq="D",
    )

    full_df = pd.DataFrame({"date": date_range})
    full_df = full_df.merge(daily, on="date", how="left")
    full_df["expense"] = full_df["expense"].fillna(0.0)
    full_df["income"] = full_df["income"].fillna(0.0)

    # 生成横轴刻度标签：1 号、每周一、以及月末最后一天
    tick_dates = []
    last_day = len(date_range)
    for i, d in enumerate(date_range, start=1):
        if i == 1 or i == last_day or d.weekday() == 0:
            tick_dates.append(d)
    full_df["tick_date"] = full_df["date"].apply(
        lambda d: d.strftime("%m-%d") if d in tick_dates else ""
    )

    return full_df


def init_db():
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    # 创建表（兼容旧表结构）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT
        )
    ''')

    # 添加 type 字段（支出 expense / 收入 income）
    try:
        cursor.execute("ALTER TABLE transactions ADD COLUMN type TEXT DEFAULT 'expense'")
    except sqlite3.OperationalError:
        pass

    # 旧数据默认为支出
    cursor.execute("UPDATE transactions SET type = 'expense' WHERE type IS NULL OR type = ''")

    conn.commit()
    conn.close()


def add_transaction(amount, category, date, note, t_type="expense"):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO transactions (amount, category, date, note, type)
        VALUES (?, ?, ?, ?, ?)
    ''', (amount, category, date, note, t_type))
    conn.commit()
    conn.close()


def get_transactions(year=None, month=None, category=None, t_type=None):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    query = "SELECT id, amount, category, date, note, type FROM transactions"
    params = []
    conditions = []

    if year and month:
        conditions.append("date LIKE ?")
        params.append(f"{year}-{month:02d}-%")
    if category:
        conditions.append("category = ?")
        params.append(category)
    if t_type:
        conditions.append("type = ?")
        params.append(t_type)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY date DESC"
    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()
    return results


def update_transaction(transaction_id, amount, category, date, note, t_type):
    """更新指定账目记录。"""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE transactions
        SET amount = ?, category = ?, date = ?, note = ?, type = ?
        WHERE id = ?
    ''', (amount, category, date, note, t_type, transaction_id))
    conn.commit()
    conn.close()


def delete_transaction(transaction_id):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    conn.commit()
    conn.close()


def get_statistics(year=None, month=None, t_type=None):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    query = '''
        SELECT category, SUM(amount) as total
        FROM transactions
    '''
    params = []
    conditions = []

    if year and month:
        conditions.append("date LIKE ?")
        params.append(f"{year}-{month:02d}-%")
    if t_type:
        conditions.append("type = ?")
        params.append(t_type)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " GROUP BY category"
    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()
    return results


# ==================== Dashboard 查询函数 ====================

def _today():
    return date.today()


def get_current_month_transactions(target_year=None, target_month=None):
    """获取指定月份的所有账目（默认本月）。"""
    today = _today()
    year = target_year or today.year
    month = target_month or today.month
    return get_transactions(year, month)


def get_monthly_total(year=None, month=None, t_type=None):
    """获取指定月份总支出或总收入（默认本月）。"""
    transactions = get_current_month_transactions(year, month)
    if t_type:
        return sum(t[1] for t in transactions if len(t) < 6 or t[5] == t_type)
    return sum(t[1] for t in transactions)


def get_monthly_income(year=None, month=None):
    """获取指定月份总收入。"""
    return get_monthly_total(year, month, "income")


def get_monthly_expense(year=None, month=None):
    """获取指定月份总支出。"""
    return get_monthly_total(year, month, "expense")


def get_daily_expense(year=None, month=None):
    """获取指定月份每日支出金额，返回 {日期: 金额}。"""
    transactions = get_current_month_transactions(year, month)
    daily = defaultdict(float)
    for t in transactions:
        amount = t[1]
        t_type = t[5] if len(t) > 5 else "expense"
        transaction_date = t[3]
        if t_type == "expense":
            daily[transaction_date] += amount
    return dict(daily)


def get_recent_transactions(limit=5):
    """获取最近 limit 条账目。"""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, amount, category, date, note, type
        FROM transactions
        ORDER BY date DESC, id DESC
        LIMIT ?
    ''', (limit,))
    results = cursor.fetchall()
    conn.close()
    return results


def get_category_summary(year=None, month=None, t_type=None):
    """获取指定月份分类汇总，返回 [(category, total), ...]。"""
    return get_statistics(year, month, t_type)


def get_monthly_transactions(year=None, month=None):
    """获取指定月份所有账目，返回 [(id, amount, category, date, note, type), ...]。"""
    return get_transactions(year, month)


def get_monthly_summary(year=None, month=None):
    """获取指定月份汇总数据，返回 (支出, 收入, 结余, 笔数, 日均支出, 最大单笔支出)。"""
    transactions = get_monthly_transactions(year, month)
    expense = sum(t[1] for t in transactions if t[5] == "expense")
    income = sum(t[1] for t in transactions if t[5] == "income")
    count = len(transactions)
    max_expense = max(
        (t[1] for t in transactions if t[5] == "expense"),
        default=0.0,
    )
    days_in_month = _days_in_month(year, month)
    avg_expense = expense / days_in_month if days_in_month else 0.0
    return expense, income, income - expense, count, avg_expense, max_expense


def get_daily_summary(year=None, month=None):
    """获取指定月份每日收支，返回 (expense_dict, income_dict)。"""
    transactions = get_monthly_transactions(year, month)
    expense_daily = defaultdict(float)
    income_daily = defaultdict(float)
    for t in transactions:
        amount = t[1]
        t_type = t[5] if len(t) > 5 else "expense"
        t_date = t[3]
        if t_type == "expense":
            expense_daily[t_date] += amount
        else:
            income_daily[t_date] += amount
    return dict(expense_daily), dict(income_daily)


def _days_in_month(year=None, month=None):
    """返回指定月份的天数。"""
    from calendar import monthrange
    today = _today()
    y = year or today.year
    m = month or today.month
    return monthrange(y, m)[1]


def _prev_month(year, month):
    """返回上个月的 (year, month)。"""
    if month == 1:
        return year - 1, 12
    return year, month - 1


def get_monthly_compare(year=None, month=None):
    """获取当前月与上月支出对比，返回 (上月支出, 差异金额, 差异百分比)。"""
    current_expense = get_monthly_expense(year, month)
    prev_year, prev_month = _prev_month(year or _today().year, month or _today().month)
    prev_expense = get_monthly_expense(prev_year, prev_month)
    diff = current_expense - prev_expense
    if prev_expense == 0:
        diff_percent = 100.0 if current_expense > 0 else 0.0
    else:
        diff_percent = (diff / prev_expense) * 100
    return prev_expense, diff, diff_percent
