"""
Authentication routes: signup, login, logout, profile.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models.models import db, User, FinancialProfile

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_bp.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('signup.html')

        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'error')
            return render_template('signup.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('signup.html')

        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html')

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('signup.html')

        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return render_template('signup.html')

        # Create user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)

        # Create empty financial profile
        profile = FinancialProfile(user=user)
        db.session.add(profile)

        db.session.commit()

        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_bp.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please enter both email and password.', 'error')
            return render_template('login.html')

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard_bp.dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    prof = FinancialProfile.query.filter_by(user_id=current_user.id).first()
    if not prof:
        prof = FinancialProfile(user_id=current_user.id)
        db.session.add(prof)
        db.session.commit()

    if request.method == 'POST':
        try:
            prof.monthly_income = float(request.form.get('monthly_income', 0))
            prof.monthly_expenses = float(request.form.get('monthly_expenses', 0))
            prof.current_savings = float(request.form.get('current_savings', 0))
            prof.existing_loans = float(request.form.get('existing_loans', 0))
            prof.risk_tolerance = request.form.get('risk_tolerance', 'moderate')
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        except ValueError:
            flash('Please enter valid numbers.', 'error')

        return redirect(url_for('auth.profile'))

    return render_template('profile.html', profile=prof)