"""
Dashboard and landing page routes.
"""
from flask import Blueprint, render_template, current_app
from flask_login import login_required, current_user
from models.models import FinancialProfile, EventPlan
from utils.calculator import (calculate_disposable_income,
                              calculate_financial_health_score,
                              calculate_risk_percentage,
                              determine_risk_level,
                              calculate_suggested_sip)

dashboard_bp = Blueprint('dashboard_bp', __name__)


@dashboard_bp.route('/')
def index():
    """Landing page."""
    if current_user.is_authenticated:
        return render_template('index.html', logged_in=True)
    return render_template('index.html', logged_in=False)


@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard with summary cards and event options."""
    profile = FinancialProfile.query.filter_by(
        user_id=current_user.id).first()

    # Defaults
    income = profile.monthly_income if profile else 0
    expenses = profile.monthly_expenses if profile else 0
    savings = profile.current_savings if profile else 0
    loans = profile.existing_loans if profile else 0

    disposable = calculate_disposable_income(income, expenses, loans)

    health_score = calculate_financial_health_score(
        income, expenses, savings, loans, savings * 2, 12
    ) if income > 0 else 0

    risk_pct = calculate_risk_percentage(
        income, expenses, savings, loans, savings * 2, 12
    ) if income > 0 else 0

    risk_level = determine_risk_level(risk_pct)
    sip = calculate_suggested_sip(savings * 2, savings, 12) if savings > 0 else 0

    recent_plans = EventPlan.query.filter_by(
        user_id=current_user.id
    ).order_by(EventPlan.created_at.desc()).limit(5).all()

    events = current_app.config['LIFE_EVENTS']

    # Quick tips
    tips = []
    if income > 0 and expenses / income > 0.7:
        tips.append("💡 Your expenses are high relative to income. Look for ways to cut discretionary spending.")
    if savings < expenses * 3:
        tips.append("🛡️ Your emergency fund is low. Aim to save at least 3-6 months of expenses.")
    if loans > income * 0.4:
        tips.append("⚠️ Your loan burden is heavy. Consider paying off high-interest debt first.")
    if income > 0 and (income - expenses - loans) / income > 0.3:
        tips.append("🌟 Great savings potential! Consider starting a monthly SIP.")
    if not tips:
        tips.append("👋 Welcome! Update your financial profile to get personalized tips.")

    return render_template('dashboard.html',
                           profile=profile,
                           income=income,
                           expenses=expenses,
                           savings=savings,
                           loans=loans,
                           disposable=disposable,
                           health_score=health_score,
                           risk_pct=risk_pct,
                           risk_level=risk_level,
                           sip=sip,
                           recent_plans=recent_plans,
                           events=events,
                           tips=tips)