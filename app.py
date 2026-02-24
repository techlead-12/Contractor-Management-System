from flask import Flask, render_template, session, redirect, url_for
from flask_mail import Mail
from config import Config
from database import get_db_connection

mail = Mail()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    mail.init_app(app)

    # Register Blueprints
    from blueprints.auth import auth_bp
    from blueprints.tenders import tenders_bp
    from blueprints.feedback import feedback_bp
    from blueprints.budgets import budgets_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(tenders_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(budgets_bp)

    @app.route("/")
    def home():
        if 'loggedin' in session:
            # Fetch some stats for the dashboard
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT COUNT(*) as count FROM government_tender")
            tender_count = cursor.fetchone()['count']
            
            cursor.execute("SELECT SUM(budget) as total_budget FROM government_tender")
            total_budget = cursor.fetchone()['total_budget'] or 0
            
            cursor.execute("SELECT COUNT(*) as count FROM citizen_feedback")
            feedback_count = cursor.fetchone()['count']
            
            conn.close()
            
            stats = {
                'tenders': tender_count,
                'budget': total_budget,
                'feedback': feedback_count
            }
            return render_template("dashboard.html", stats=stats)
        return redirect(url_for('auth.login'))

    @app.route("/test_db")
    def test_db():
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            conn.close()
            return f"✅ Database Connected!<br>Available Tables: {tables}"
        except Exception as e:
            return f"❌ Database Connection Failed: {e}"

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)