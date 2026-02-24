from flask import Blueprint, render_template, request, session, redirect, url_for
from database import get_db_connection

budgets_bp = Blueprint('budgets', __name__)

def get_paginated_results(table_name, page, per_page=20):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(f"SELECT COUNT(*) as total FROM {table_name}")
    total = cursor.fetchone()["total"]
    offset = (page - 1) * per_page
    cursor.execute(f"SELECT * FROM {table_name} LIMIT %s OFFSET %s", (per_page, offset))
    rows = cursor.fetchall()
    conn.close()
    return rows, total

@budgets_bp.route("/view_budget")
def view_budget():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    page = int(request.args.get("page", 1))
    budgets, total = get_paginated_results("project_budget_distribution", page)
    return render_template(
        "budgets/budgets.html",
        budgets=budgets,
        total=total,
        page=page,
        per_page=20
    )
