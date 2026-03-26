from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from models.models import db, EventPlan, FinancialProfile
from utils.calculator import run_full_analysis
from utils.ai_helper import get_ai_response, build_analysis_prompt

events_bp = Blueprint('events', __name__)


@events_bp.route('/event/<event_name>')
@login_required
def event_form(event_name):
    events = current_app.config['LIFE_EVENTS']
    if event_name not in events:
        flash('Unknown event.', 'error')
        return redirect('/dashboard')
    event = events[event_name]
    profile = FinancialProfile.query.filter_by(user_id=current_user.id).first()
    return render_template('event_form.html', event_name=event_name, event=event, profile=profile)


@events_bp.route('/analyze', methods=['POST'])
@login_required
def analyze():
    event_name = request.form.get('event_type', '')
    events = current_app.config['LIFE_EVENTS']
    if event_name not in events:
        flash('Invalid event.', 'error')
        return redirect('/dashboard')

    try:
        income = float(request.form.get('monthly_income', 0))
        expenses = float(request.form.get('monthly_expenses', 0))
        savings = float(request.form.get('current_savings', 0))
        loans = float(request.form.get('existing_loans', 0))
        target = float(request.form.get('target_amount', 0))
        timeline = int(request.form.get('timeline_months', 1))
        risk_tol = request.form.get('risk_tolerance', 'moderate')
        notes = request.form.get('notes', '').strip()
    except (ValueError, TypeError):
        flash('Please enter valid numbers.', 'error')
        return redirect('/event/' + event_name)

    if income <= 0 or target <= 0 or timeline <= 0:
        flash('Income, target, and timeline must be positive.', 'error')
        return redirect('/event/' + event_name)

    results = run_full_analysis(income, expenses, savings, loans, target, timeline, risk_tol)

    ai_prompt = build_analysis_prompt(current_user.username, event_name, events[event_name]['name'], {**results, 'notes': notes, 'risk_tolerance': risk_tol})
    ai_recs = get_ai_response(ai_prompt)

    plan = EventPlan(
        user_id=current_user.id, event_type=event_name,
        monthly_income=income, monthly_expenses=expenses,
        current_savings=savings, existing_loans=loans,
        target_amount=target, timeline_months=timeline,
        risk_tolerance=risk_tol, notes=notes,
        disposable_income=results['disposable_income'],
        monthly_savings_needed=results['monthly_savings_needed'],
        financial_health_score=results['financial_health_score'],
        affordability_status=results['affordability_status'],
        risk_level=results['risk_level'],
        risk_percentage=results['risk_percentage'],
        emergency_fund_status=results['emergency_fund_status'],
        suggested_sip=results['suggested_sip'],
        ai_recommendations=ai_recs
    )
    db.session.add(plan)

    profile = FinancialProfile.query.filter_by(user_id=current_user.id).first()
    if profile:
        profile.monthly_income = income
        profile.monthly_expenses = expenses
        profile.current_savings = savings
        profile.existing_loans = loans
        profile.risk_tolerance = risk_tol
    db.session.commit()

    return redirect('/result/' + str(plan.id))


@events_bp.route('/result/<int:plan_id>')
@login_required
def result(plan_id):
    plan = EventPlan.query.get_or_404(plan_id)
    if plan.user_id != current_user.id:
        flash('Unauthorized.', 'error')
        return redirect('/dashboard')
    events = current_app.config['LIFE_EVENTS']
    event = events.get(plan.event_type, {})
    return render_template('result.html', plan=plan, event=event)


@events_bp.route('/history')
@login_required
def history():
    plans = EventPlan.query.filter_by(user_id=current_user.id).order_by(EventPlan.created_at.desc()).all()
    events = current_app.config['LIFE_EVENTS']
    return render_template('history.html', plans=plans, events=events)


@events_bp.route('/delete-plan/<int:plan_id>', methods=['POST'])
@login_required
def delete_plan(plan_id):
    plan = EventPlan.query.get_or_404(plan_id)
    if plan.user_id != current_user.id:
        flash('Unauthorized.', 'error')
        return redirect('/history')
    db.session.delete(plan)
    db.session.commit()
    flash('Plan deleted.', 'success')
    return redirect('/history')