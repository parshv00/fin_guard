# db.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    transactions = db.relationship("Transaction", backref="user", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Transaction(db.Model):
    __tablename__ = "transactions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    tx_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))
    merchant = db.Column(db.String(100))
    account = db.Column(db.String(50))
    amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime)

    anomalies = db.relationship("Anomaly", backref="transaction", lazy=True)


class Anomaly(db.Model):
    __tablename__ = "anomalies"
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.Integer, db.ForeignKey("transactions.id"), nullable=False)
    anomaly_type = db.Column(db.String(50), nullable=False)
    severity = db.Column(db.String(20))
    score = db.Column(db.Float)
    details = db.Column(db.Text)
    status = db.Column(db.String(20), default="OPEN")
    created_at = db.Column(db.DateTime)
