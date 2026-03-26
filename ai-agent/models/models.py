"""
Database models for the Life Event Advisor application.
Uses Flask-SQLAlchemy for ORM and Flask-Login for user sessions.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    """User account model."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    profiles = db.relationship('FinancialProfile', backref='user', lazy=True)
    event_plans = db.relationship('EventPlan', backref='user', lazy=True,
                                  order_by='EventPlan.created_at.desc()')
    chats = db.relationship('ChatHistory', backref='user', lazy=True,
                            order_by='ChatHistory.created_at.desc()')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class FinancialProfile(db.Model):
    """Stores the latest financial snapshot of a user."""
    __tablename__ = 'financial_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    monthly_income = db.Column(db.Float, default=0)
    monthly_expenses = db.Column(db.Float, default=0)
    current_savings = db.Column(db.Float, default=0)
    existing_loans = db.Column(db.Float, default=0)
    risk_tolerance = db.Column(db.String(20), default='moderate')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow)


class EventPlan(db.Model):
    """Stores each life-event analysis a user has run."""
    __tablename__ = 'event_plans'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    monthly_income = db.Column(db.Float, nullable=False)
    monthly_expenses = db.Column(db.Float, nullable=False)
    current_savings = db.Column(db.Float, default=0)
    existing_loans = db.Column(db.Float, default=0)
    target_amount = db.Column(db.Float, nullable=False)
    timeline_months = db.Column(db.Integer, nullable=False)
    risk_tolerance = db.Column(db.String(20), default='moderate')
    notes = db.Column(db.Text, default='')

    # Calculated results
    disposable_income = db.Column(db.Float, default=0)
    monthly_savings_needed = db.Column(db.Float, default=0)
    financial_health_score = db.Column(db.Float, default=0)
    affordability_status = db.Column(db.String(30), default='unknown')
    risk_level = db.Column(db.String(20), default='moderate')
    risk_percentage = db.Column(db.Float, default=0)
    emergency_fund_status = db.Column(db.String(50), default='')
    suggested_sip = db.Column(db.Float, default=0)
    ai_recommendations = db.Column(db.Text, default='')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ChatHistory(db.Model):
    """Stores chatbot conversations."""
    __tablename__ = 'chat_history'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user_message = db.Column(db.Text, nullable=False)
    ai_response = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)