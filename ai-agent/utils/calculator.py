"""
Financial calculation engine.
All formulas used for analysis are defined here.
"""


def calculate_disposable_income(income, expenses, loan_emi=0):
    """Monthly income minus expenses and loan EMIs."""
    return max(income - expenses - loan_emi, 0)


def calculate_monthly_savings_needed(target_amount, current_savings, timeline_months):
    """How much must be saved every month to reach the goal."""
    if timeline_months <= 0:
        return target_amount - current_savings
    remaining = max(target_amount - current_savings, 0)
    return round(remaining / timeline_months, 2)


def calculate_emergency_fund(monthly_expenses):
    """Recommended emergency fund = 6 months of expenses."""
    return monthly_expenses * 6


def check_emergency_fund_status(current_savings, monthly_expenses):
    """Check if emergency fund is adequate."""
    recommended = calculate_emergency_fund(monthly_expenses)
    if current_savings >= recommended:
        return "Excellent – covers 6+ months"
    elif current_savings >= monthly_expenses * 3:
        return "Fair – covers 3-6 months"
    elif current_savings >= monthly_expenses:
        return "Low – covers only 1-3 months"
    else:
        return "Critical – below 1 month of expenses"


def calculate_emi_affordability(monthly_income, existing_loans):
    """EMI should not exceed 40% of income."""
    safe_limit = monthly_income * 0.4
    if existing_loans <= safe_limit * 0.5:
        return "Safe"
    elif existing_loans <= safe_limit:
        return "Moderate"
    else:
        return "Risky – EMI exceeds 40% of income"


def calculate_risk_percentage(income, expenses, savings, loans, target, timeline):
    """
    Risk score 0-100 based on multiple factors.
    Higher = more risky.
    """
    risk = 0

    # Expense ratio risk (0-25)
    if income > 0:
        expense_ratio = expenses / income
        if expense_ratio > 0.8:
            risk += 25
        elif expense_ratio > 0.6:
            risk += 15
        elif expense_ratio > 0.4:
            risk += 8
        else:
            risk += 2

    # Savings adequacy risk (0-25)
    if target > 0:
        savings_ratio = savings / target
        if savings_ratio < 0.05:
            risk += 25
        elif savings_ratio < 0.15:
            risk += 18
        elif savings_ratio < 0.3:
            risk += 10
        else:
            risk += 3

    # Loan burden risk (0-25)
    if income > 0:
        loan_ratio = loans / income
        if loan_ratio > 0.5:
            risk += 25
        elif loan_ratio > 0.3:
            risk += 18
        elif loan_ratio > 0.15:
            risk += 10
        else:
            risk += 3

    # Timeline feasibility risk (0-25)
    disposable = max(income - expenses - loans, 0)
    if timeline > 0 and disposable > 0:
        needed_monthly = max(target - savings, 0) / timeline
        feasibility = needed_monthly / disposable if disposable else 999
        if feasibility > 1.5:
            risk += 25
        elif feasibility > 1:
            risk += 20
        elif feasibility > 0.7:
            risk += 12
        elif feasibility > 0.4:
            risk += 6
        else:
            risk += 2
    else:
        risk += 25

    return min(risk, 100)


def calculate_financial_health_score(income, expenses, savings, loans,
                                     target, timeline):
    """
    Financial health 0-100. Higher = healthier.
    Inverse of risk with some adjustments.
    """
    score = 0

    # Savings ratio component (0-25)
    if income > 0:
        savings_rate = (income - expenses) / income
        if savings_rate >= 0.3:
            score += 25
        elif savings_rate >= 0.2:
            score += 20
        elif savings_rate >= 0.1:
            score += 14
        elif savings_rate > 0:
            score += 7
        else:
            score += 0

    # Debt ratio component (0-25)
    if income > 0:
        debt_ratio = loans / income
        if debt_ratio == 0:
            score += 25
        elif debt_ratio < 0.15:
            score += 20
        elif debt_ratio < 0.3:
            score += 14
        elif debt_ratio < 0.5:
            score += 7
        else:
            score += 0

    # Emergency fund component (0-25)
    ef_needed = expenses * 6
    if ef_needed > 0:
        ef_ratio = savings / ef_needed
        if ef_ratio >= 1:
            score += 25
        elif ef_ratio >= 0.5:
            score += 18
        elif ef_ratio >= 0.25:
            score += 10
        else:
            score += 3

    # Goal feasibility component (0-25)
    disposable = max(income - expenses - loans, 0)
    if timeline > 0 and disposable > 0:
        needed = max(target - savings, 0) / timeline
        if needed <= disposable * 0.4:
            score += 25
        elif needed <= disposable * 0.7:
            score += 18
        elif needed <= disposable:
            score += 10
        elif needed <= disposable * 1.3:
            score += 5
        else:
            score += 0
    else:
        score += 0

    return min(score, 100)


def determine_affordability(monthly_savings_needed, disposable_income):
    """Determine if the goal is affordable."""
    if disposable_income <= 0:
        return "Not Affordable"
    ratio = monthly_savings_needed / disposable_income
    if ratio <= 0.5:
        return "Easily Affordable"
    elif ratio <= 0.7:
        return "Affordable"
    elif ratio <= 1.0:
        return "Tight but Possible"
    else:
        return "Not Affordable"


def determine_risk_level(risk_percentage):
    """Convert risk percentage to label."""
    if risk_percentage <= 30:
        return "Safe"
    elif risk_percentage <= 60:
        return "Moderate"
    else:
        return "Risky"


def calculate_suggested_sip(target_amount, current_savings, timeline_months,
                            annual_return=0.10):
    """
    Suggest monthly SIP amount assuming a rate of return.
    Uses future value of annuity formula.
    """
    remaining = max(target_amount - current_savings, 0)
    if timeline_months <= 0:
        return remaining
    monthly_rate = annual_return / 12
    if monthly_rate == 0:
        return round(remaining / timeline_months, 2)
    # FV of annuity: FV = P * [((1+r)^n - 1) / r]
    # P = FV * r / ((1+r)^n - 1)
    factor = ((1 + monthly_rate) ** timeline_months - 1) / monthly_rate
    sip = remaining / factor
    return round(sip, 2)


def run_full_analysis(income, expenses, savings, loans, target,
                      timeline_months, risk_tolerance='moderate'):
    """
    Run every calculation and return a results dictionary.
    This is called by the /analyze route.
    """
    disposable = calculate_disposable_income(income, expenses, loans)
    monthly_needed = calculate_monthly_savings_needed(target, savings,
                                                     timeline_months)
    health_score = calculate_financial_health_score(
        income, expenses, savings, loans, target, timeline_months)
    risk_pct = calculate_risk_percentage(
        income, expenses, savings, loans, target, timeline_months)
    affordability = determine_affordability(monthly_needed, disposable)
    risk_level = determine_risk_level(risk_pct)
    ef_status = check_emergency_fund_status(savings, expenses)
    emi_status = calculate_emi_affordability(income, loans)
    sip = calculate_suggested_sip(target, savings, timeline_months)
    emergency_fund_recommended = calculate_emergency_fund(expenses)

    # Generate warnings
    warnings = []
    if expenses > income * 0.7:
        warnings.append("Your expenses are over 70% of income – try to reduce discretionary spending.")
    if loans > income * 0.4:
        warnings.append("Your loan EMIs exceed the safe 40% threshold of your income.")
    if savings < expenses * 3:
        warnings.append("Your emergency fund is below 3 months of expenses – prioritize building it.")
    if monthly_needed > disposable:
        warnings.append("Required monthly savings exceed your disposable income – consider extending the timeline or increasing income.")
    if risk_pct > 70:
        warnings.append("Your financial plan has high risk – review and adjust your goals.")

    return {
        'disposable_income': round(disposable, 2),
        'monthly_savings_needed': round(monthly_needed, 2),
        'financial_health_score': round(health_score, 2),
        'risk_percentage': round(risk_pct, 2),
        'affordability_status': affordability,
        'risk_level': risk_level,
        'emergency_fund_status': ef_status,
        'emi_affordability': emi_status,
        'suggested_sip': sip,
        'emergency_fund_recommended': round(emergency_fund_recommended, 2),
        'warnings': warnings,
        'savings_gap': round(max(target - savings, 0), 2),
        'goal_completion_pct': round(min(savings / target * 100, 100), 1) if target > 0 else 0,
        'monthly_income': income,
        'monthly_expenses': expenses,
        'current_savings': savings,
        'existing_loans': loans,
        'target_amount': target,
        'timeline_months': timeline_months,
    }