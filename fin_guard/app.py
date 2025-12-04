from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    make_response,
)
import csv
import io
from datetime import datetime
from sqlalchemy import func, or_

from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)

from db import db, User, Transaction, Anomaly
from utils import save_transactions_from_csv
from anomaly_service import run_anomaly_detection

app = Flask(__name__)
app.config["SECRET_KEY"] = "change_this_secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///fin_guard.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# ---------- Flask-Login setup ----------
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Create tables at startup
def create_tables():
    with app.app_context():
        db.create_all()


create_tables()

# ===================== AUTH =====================


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("Email already registered. Please login.", "warning")
            return redirect(url_for("login"))

        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

        login_user(user)
        flash("Logged in successfully.", "success")
        next_page = request.args.get("next")
        return redirect(next_page or url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out.", "info")
    return redirect(url_for("login"))


# ===================== DASHBOARD =====================
@app.route("/")
@login_required
def dashboard():
    total_tx = Transaction.query.count()
    open_anomalies = Anomaly.query.filter_by(status="OPEN").count()
    resolved_anomalies = Anomaly.query.filter_by(status="RESOLVED").count()
    high_open = Anomaly.query.filter_by(severity="HIGH", status="OPEN").count()

    # Anomalies by type (for pie chart)
    by_type = db.session.query(
        Anomaly.anomaly_type,
        func.count(Anomaly.id),
    ).group_by(Anomaly.anomaly_type).all()
    anomalies_by_type = {t: c for t, c in by_type}

    # Anomalies per day (for line chart)
    anomalies_per_day = db.session.query(
        func.date(Anomaly.created_at),
        func.count(Anomaly.id),
    ).group_by(func.date(Anomaly.created_at)).all()
    anomalies_chart_data = {str(d): c for d, c in anomalies_per_day}

    # Overall risk score (0–100)
    raw_score = open_anomalies * 5 + high_open * 10
    risk_score = max(0, min(100, raw_score))

    return render_template(
        "dashboard.html",
        total_tx=total_tx,
        open_anomalies=open_anomalies,
        resolved_anomalies=resolved_anomalies,
        high_open=high_open,
        anomalies_by_type=anomalies_by_type,
        anomalies_chart_data=anomalies_chart_data,
        risk_score=risk_score,
    )


# ===================== UPLOAD =====================
@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        file = request.files.get("file")
        if not file:
            flash("Please upload a CSV file", "danger")
            return redirect(url_for("upload"))

        try:
            # NOTE: save_transactions_from_csv currently does not use user_id.
            # If you later modify it, you can pass current_user.id to link data to a user.
            save_transactions_from_csv(file)
            anomalies_count = run_anomaly_detection()
            flash(f"CSV uploaded! {anomalies_count} anomalies detected.", "success")
            return redirect(url_for("dashboard"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
            return redirect(url_for("upload"))

    return render_template("upload.html")


# ===================== ANOMALIES LIST + ACTIONS =====================
@app.route("/anomalies")
@login_required
def anomalies():
    status = request.args.get("status")
    severity = request.args.get("severity")
    search = request.args.get("search", "").strip()

    query = Anomaly.query.join(Transaction).order_by(Anomaly.created_at.desc())

    if status:
        query = query.filter(Anomaly.status == status)
    if severity:
        query = query.filter(Anomaly.severity == severity)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Transaction.description.ilike(search_term),
                Transaction.merchant.ilike(search_term),
                Transaction.category.ilike(search_term),
                Anomaly.anomaly_type.ilike(search_term),
                Anomaly.severity.ilike(search_term),
                Anomaly.details.ilike(search_term),
            )
        )

    anomalies_list = query.all()

    return render_template(
        "anomalies.html",
        anomalies=anomalies_list,
        status=status,
        severity=severity,
        search=search,
    )


@app.route("/anomalies/export")
@login_required
def export_anomalies():
    status = request.args.get("status")
    severity = request.args.get("severity")
    search = request.args.get("search", "").strip()

    query = Anomaly.query.join(Transaction).order_by(Anomaly.created_at.desc())

    if status:
        query = query.filter(Anomaly.status == status)
    if severity:
        query = query.filter(Anomaly.severity == severity)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Transaction.description.ilike(search_term),
                Transaction.merchant.ilike(search_term),
                Transaction.category.ilike(search_term),
                Anomaly.anomaly_type.ilike(search_term),
                Anomaly.severity.ilike(search_term),
                Anomaly.details.ilike(search_term),
            )
        )

    anomalies_list = query.all()

    # Build CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(
        [
            "Anomaly ID",
            "Created At",
            "Status",
            "Severity",
            "Type",
            "Score",
            "Details",
            "Tx Date",
            "Description",
            "Category",
            "Merchant",
            "Account",
            "Amount",
        ]
    )

    for a in anomalies_list:
        tx = a.transaction
        writer.writerow(
            [
                a.id,
                a.created_at.strftime("%Y-%m-%d %H:%M") if a.created_at else "",
                a.status,
                a.severity,
                a.anomaly_type,
                f"{a.score:.2f}" if a.score is not None else "",
                a.details,
                tx.tx_date.strftime("%Y-%m-%d") if tx and tx.tx_date else "",
                tx.description if tx else "",
                tx.category if tx else "",
                tx.merchant if tx else "",
                tx.account if tx else "",
                f"{tx.amount:.2f}" if tx else "",
            ]
        )

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=anomalies_report.csv"
    response.headers["Content-Type"] = "text/csv"
    return response


# ===================== TRANSACTIONS LIST =====================
@app.route("/transactions")
@login_required
def transactions():
    search = request.args.get("search", "")

    query = Transaction.query.order_by(Transaction.tx_date.desc())

    if search:
        query = query.filter(Transaction.description.ilike(f"%{search}%"))

    tx_list = query.all()

    return render_template("transactions.html", transactions=tx_list, search=search)


# ===================== ANOMALY STATUS ACTIONS =====================
@app.route("/anomalies/<int:anomaly_id>/resolve", methods=["POST"])
@login_required
def resolve_anomaly(anomaly_id):
    anomaly = Anomaly.query.get_or_404(anomaly_id)
    anomaly.status = "RESOLVED"
    db.session.commit()
    return redirect(url_for("anomalies"))


@app.route("/anomaly/<int:anomaly_id>/update", methods=["POST"])
@login_required
def update_anomaly(anomaly_id):
    status = request.form.get("status")
    anomaly = Anomaly.query.get_or_404(anomaly_id)
    anomaly.status = status
    db.session.commit()
    flash("Anomaly updated!", "success")
    return redirect(url_for("anomalies"))


if __name__ == "__main__":
    app.run(debug=True)
