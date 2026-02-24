from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from database import get_db_connection

feedback_bp = Blueprint('feedback', __name__)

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

@feedback_bp.route("/view_feedback")
def view_feedback():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    page = int(request.args.get("page", 1))
    feedback, total = get_paginated_results("citizen_feedback", page)
    return render_template(
        "feedback/feedbacks.html",
        feedback=feedback,
        total=total,
        page=page,
        per_page=20
    )

@feedback_bp.route("/add_review", methods=['GET', 'POST'])
def add_review():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        data = (
            request.form['person_id'], request.form['area'], request.form['region'],
            request.form['name'], request.form.get('birth_date') or None,
            request.form['reviews_on_project'], request.form['experience_with_project']
        )
        query = """
        INSERT INTO citizen_feedback (person_id, area, region, name, birth_date, reviews_on_project, experience_with_project)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, data)
        conn.commit()
        conn.close()
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('feedback.add_review'))
    return render_template('feedback/add_review.html')

@feedback_bp.route("/manage_reviews", methods=['GET', 'POST'])
def manage_reviews():
    if 'loggedin' not in session:
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        person_id = request.form['person_id']
        action = request.form.get('action')
        if action == 'update':
            data = (
                request.form['area'], request.form['region'], request.form['name'],
                request.form.get('birth_date') or None, request.form['reviews_on_project'],
                request.form['experience_with_project'], person_id
            )
            query = "UPDATE citizen_feedback SET area=%s, region=%s, name=%s, birth_date=%s, reviews_on_project=%s, experience_with_project=%s WHERE person_id=%s"
            cursor.execute(query, data)
            flash('Review updated successfully!', 'success')
        elif action == 'delete':
            cursor.execute("DELETE FROM citizen_feedback WHERE person_id = %s", (person_id,))
            flash('Review deleted successfully!', 'success')
        conn.commit()
        conn.close()
        return redirect(url_for('feedback.manage_reviews'))
    
    search_query = request.args.get('search', '')
    if search_query:
        cursor.execute("SELECT * FROM citizen_feedback WHERE name LIKE %s OR person_id LIKE %s", (f'%{search_query}%', f'%{search_query}%'))
    else:
        cursor.execute("SELECT * FROM citizen_feedback")
    reviews = cursor.fetchall()
    conn.close()
    for review in reviews:
        if review.get('birth_date'): review['birth_date'] = review['birth_date'].isoformat()
    return render_template('feedback/manage_reviews.html', reviews=reviews, search_query=search_query)
