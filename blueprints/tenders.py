from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from database import get_db_connection

tenders_bp = Blueprint('tenders', __name__)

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

@tenders_bp.route("/view_tenders")
def view_tenders():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    page = int(request.args.get("page", 1))
    tenders, total = get_paginated_results("government_tender", page)
    return render_template(
        "tenders/tenders.html",
        tenders=tenders,
        total=total,
        page=page,
        per_page=20
    )

@tenders_bp.route("/add_tender", methods=['GET', 'POST'])
def add_tender():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor()
        data = (
            request.form['tender_name'], request.form['region'], request.form['area'],
            request.form['budget'], request.form.get('buy_price') or None,
            request.form.get('contractor_id') or None, request.form.get('contractor_name') or None,
            request.form['expected_duration'], request.form.get('actual_time_required') or None,
            request.form['tender_procedure_type'], request.form['currency_type'],
            request.form['year_of_guarantee'], request.form.get('date_taken') or None,
            request.form.get('date_completed') or None
        )
        query = """
        INSERT INTO government_tender (
            tender_name, region, area, budget, buy_price, contractor_id, contractor_name,
            expected_duration, actual_time_required, tender_procedure_type, currency_type,
            year_of_guarantee, date_taken, date_completed
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, data)
        conn.commit()
        conn.close()
        flash('Tender added successfully!', 'success')
        return redirect(url_for('home'))
    return render_template("tenders/add_tender.html")

@tenders_bp.route("/delete_tender", methods=['GET', 'POST'])
def delete_tender():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        tender_id = request.form['tender_id']
        cursor.execute("DELETE FROM government_tender WHERE tender_id = %s", (tender_id,))
        conn.commit()
        conn.close()
        flash('Tender deleted successfully!', 'success')
        return redirect(url_for('tenders.delete_tender'))
    search_query = request.args.get('search', '')
    if search_query:
        cursor.execute(
            "SELECT tender_id, tender_name, region, area FROM government_tender WHERE tender_name LIKE %s OR tender_id LIKE %s ORDER BY tender_name",
            (f'%{search_query}%', f'%{search_query}%')
        )
    else:
        cursor.execute("SELECT tender_id, tender_name, region, area FROM government_tender ORDER BY tender_name")
    tenders = cursor.fetchall()
    conn.close()
    return render_template('tenders/delete_tender.html', tenders=tenders, search_query=search_query)

@tenders_bp.route("/update_tender", methods=['GET', 'POST'])
def update_tender():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        tender_id = request.form['tender_id']
        data = (
            request.form['tender_name'], request.form['region'], request.form['area'],
            request.form['budget'], request.form.get('buy_price') or None,
            request.form.get('contractor_id') or None, request.form.get('contractor_name') or None,
            request.form['expected_duration'], request.form.get('actual_time_required') or None,
            request.form['tender_procedure_type'], request.form['currency_type'],
            request.form['year_of_guarantee'], request.form.get('date_taken') or None,
            request.form.get('date_completed') or None, tender_id
        )
        query = """
            UPDATE government_tender SET
            tender_name = %s, region = %s, area = %s, budget = %s, buy_price = %s,
            contractor_id = %s, contractor_name = %s, expected_duration = %s,
            actual_time_required = %s, tender_procedure_type = %s, currency_type = %s,
            year_of_guarantee = %s, date_taken = %s, date_completed = %s
            WHERE tender_id = %s
        """
        cursor.execute(query, data)
        conn.commit()
        conn.close()
        flash('Tender updated successfully!', 'success')
        return redirect(url_for('tenders.update_tender'))
    search_query = request.args.get('search', '')
    if search_query:
        cursor.execute(
            "SELECT * FROM government_tender WHERE tender_name LIKE %s OR tender_id LIKE %s ORDER BY tender_name",
            (f'%{search_query}%', f'%{search_query}%')
        )
    else:
        cursor.execute("SELECT * FROM government_tender ORDER BY tender_name")
    tenders = cursor.fetchall()
    conn.close()
    for tender in tenders:
        if tender.get('date_taken'): tender['date_taken'] = tender['date_taken'].isoformat()
        if tender.get('date_completed'): tender['date_completed'] = tender['date_completed'].isoformat()
    return render_template('tenders/update_tender.html', tenders=tenders, search_query=search_query)

@tenders_bp.route("/manage_contractor", methods=['GET', 'POST'])
def manage_contractor():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        tender_id = request.form['tender_id']
        action = request.form.get('action')
        if action == 'update':
            cursor.execute("UPDATE government_tender SET contractor_id = %s, contractor_name = %s, buy_price = %s WHERE tender_id = %s",
                           (request.form['contractor_id'], request.form['contractor_name'], request.form['buy_price'], tender_id))
            flash('Contractor updated successfully!', 'success')
        elif action == 'remove':
            cursor.execute("UPDATE government_tender SET contractor_id = NULL, contractor_name = NULL, buy_price = NULL WHERE tender_id = %s", (tender_id,))
            flash('Contractor removed successfully!', 'success')
        conn.commit()
        conn.close()
        return redirect(url_for('tenders.manage_contractor'))
    search_query = request.args.get('search', '')
    if search_query:
        cursor.execute(
            "SELECT * FROM government_tender WHERE contractor_name IS NOT NULL AND (tender_name LIKE %s OR contractor_name LIKE %s OR tender_id LIKE %s)",
            (f'%{search_query}%', f'%{search_query}%', f'%{search_query}%')
        )
    else:
        cursor.execute("SELECT * FROM government_tender WHERE contractor_name IS NOT NULL")
    tenders = cursor.fetchall()
    conn.close()
    for tender in tenders:
        if tender.get('date_taken'): tender['date_taken'] = tender['date_taken'].isoformat()
        if tender.get('date_completed'): tender['date_completed'] = tender['date_completed'].isoformat()
    return render_template('tenders/manage_contractor.html', tenders=tenders, search_query=search_query)
