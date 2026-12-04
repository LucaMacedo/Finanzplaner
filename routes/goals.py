from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

# Dateiname ist anders als die KI vorgegeben hat
from finanzplaner.models import db
from finanzplaner.savings_goal import SavingsGoal
from finanzplaner.models import Transaction
from finanzplaner.models import Budget
from finanzplaner.models import Category

goals_bp = Blueprint("goals", __name__, url_prefix="/goals")
# Manually added constants for redirection of url. Prevents SonarLint warning.
REDIRECT_URL = "goals.list_goals"
REDIRECT_GOAL_FORM = "goals.edit_goal_form"

def get_month_key(target_date: date) -> str:
    return target_date.strftime("%Y-%m")


def get_or_create_savings_category():
    category = Category.query.filter_by(name="Sparziel").first()
    if not category:
        category = Category(name="Sparziel")
        db.session.add(category)
        db.session.flush()
    return category


def get_monthly_overall_budget(user_id: int, month_key: str):
    return Budget.query.filter_by(
        user_id=user_id,
        month=month_key,
        category_id=None
    ).first()


def get_spent_amount_for_month(user_id: int, month_key: str):
    transactions = Transaction.query.filter(
        Transaction.user_id == user_id,
        Transaction.type == "expense"
    ).all()

    spent = 0.0
    for tx in transactions:
        if tx.date.strftime("%Y-%m") == month_key:
            spent += tx.amount

    return round(spent, 2)


def can_book_goal_deposit(user_id: int, booking_date: date, deposit_amount: float):
    month_key = get_month_key(booking_date)
    budget = get_monthly_overall_budget(user_id, month_key)

    # Falls kein Gesamtbudget gepflegt ist, wird die Einzahlung zugelassen.
    if not budget:
        return True, None

    spent = get_spent_amount_for_month(user_id, month_key)
    remaining_budget = budget.amount - spent

    if deposit_amount > remaining_budget:
        return False, round(remaining_budget, 2)

    return True, round(remaining_budget, 2)


@goals_bp.route("/", methods=["GET"])
@login_required
def list_goals():
    goals = SavingsGoal.query.filter_by(user_id=current_user.id).order_by(SavingsGoal.deadline.asc()).all()
    return render_template("goals.html", goals=goals, edit_goal=None)


@goals_bp.route("/create", methods=["POST"])
@login_required
def create_goal():
    name = request.form.get("name", "").strip()
    target_amount_raw = request.form.get("target_amount", "").strip()
    deadline_raw = request.form.get("deadline", "").strip()
    contribution_frequency = request.form.get("contribution_frequency", "").strip()
    reason = request.form.get("reason", "").strip()

    if not name or not target_amount_raw or not deadline_raw or contribution_frequency not in ("weekly", "monthly"):
        flash("Bitte alle Pflichtfelder korrekt ausfüllen.", "danger")
        return redirect(url_for(REDIRECT_URL))

    try:
        target_amount = float(target_amount_raw)
        deadline = datetime.strptime(deadline_raw, "%Y-%m-%d").date()
    except ValueError:
        flash("Ungültige Eingabewerte.", "danger")
        return redirect(url_for(REDIRECT_URL))

    if target_amount <= 0:
        flash("Der Zielbetrag muss größer als 0 sein.", "danger")
        return redirect(url_for(REDIRECT_URL))

    if deadline <= date.today():
        flash("Das Zieldatum muss in der Zukunft liegen.", "danger")
        return redirect(url_for(REDIRECT_URL))

    goal = SavingsGoal(
        name=name,
        target_amount=target_amount,
        current_amount=0.0,
        deadline=deadline,
        contribution_frequency=contribution_frequency,
        reason=reason,
        user_id=current_user.id
    )

    db.session.add(goal)
    db.session.commit()

    flash("Sparziel erfolgreich angelegt.", "success")
    return redirect(url_for(REDIRECT_URL))


@goals_bp.route("/<int:goal_id>/edit", methods=["GET"])
@login_required
def edit_goal_form(goal_id):
    goals = SavingsGoal.query.filter_by(user_id=current_user.id).order_by(SavingsGoal.deadline.asc()).all()
    edit_goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()
    return render_template("goals.html", goals=goals, edit_goal=edit_goal)


@goals_bp.route("/<int:goal_id>/update", methods=["POST"])
@login_required
def update_goal(goal_id):
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()

    name = request.form.get("name", "").strip()
    target_amount_raw = request.form.get("target_amount", "").strip()
    deadline_raw = request.form.get("deadline", "").strip()
    contribution_frequency = request.form.get("contribution_frequency", "").strip()
    reason = request.form.get("reason", "").strip()

    if not name or not target_amount_raw or not deadline_raw or contribution_frequency not in ("weekly", "monthly"):
        flash("Bitte alle Pflichtfelder korrekt ausfüllen.", "danger")
        return redirect(url_for(REDIRECT_URL))

    try:
        target_amount = float(target_amount_raw)
        deadline = datetime.strptime(deadline_raw, "%Y-%m-%d").date()
    except ValueError:
        flash("Ungültige Eingabewerte.", "danger")
        return redirect(url_for(REDIRECT_GOAL_FORM, goal_id=goal.id))

    if target_amount <= 0:
        flash("Der Zielbetrag muss größer als 0 sein.", "danger")
        return redirect(url_for(REDIRECT_GOAL_FORM, goal_id=goal.id))

    if deadline <= date.today():
        flash("Das Zieldatum muss in der Zukunft liegen.", "danger")
        return redirect(url_for(REDIRECT_GOAL_FORM, goal_id=goal.id))

    if goal.current_amount > target_amount:
        flash("Der neue Zielbetrag darf nicht kleiner als der bereits gesparte Betrag sein.", "danger")
        return redirect(url_for(REDIRECT_GOAL_FORM, goal_id=goal.id))

    goal.name = name
    goal.target_amount = target_amount
    goal.deadline = deadline
    goal.contribution_frequency = contribution_frequency
    goal.reason = reason

    db.session.commit()

    flash("Sparziel erfolgreich aktualisiert.", "success")
    return redirect(url_for(REDIRECT_URL))


@goals_bp.route("/<int:goal_id>/delete", methods=["POST"])
@login_required
def delete_goal(goal_id):
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()
    db.session.delete(goal)
    db.session.commit()

    flash("Sparziel gelöscht.", "success")
    return redirect(url_for(REDIRECT_URL))


@goals_bp.route("/<int:goal_id>/deposit", methods=["POST"])
@login_required
def deposit_to_goal(goal_id):
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user.id).first_or_404()

    amount_raw = request.form.get("deposit_amount", "").strip()
    deposit_date_raw = request.form.get("deposit_date", "").strip()

    if not amount_raw:
        flash("Bitte einen Einzahlungsbetrag angeben.", "danger")
        return redirect(url_for(REDIRECT_URL))

    try:
        deposit_amount = float(amount_raw)
    except ValueError:
        flash("Ungültiger Einzahlungsbetrag.", "danger")
        return redirect(url_for(REDIRECT_URL))

    if deposit_amount <= 0:
        flash("Die Einzahlung muss größer als 0 sein.", "danger")
        return redirect(url_for(REDIRECT_URL))

    if deposit_date_raw:
        try:
            deposit_date = datetime.strptime(deposit_date_raw, "%Y-%m-%d").date()
        except ValueError:
            flash("Ungültiges Buchungsdatum.", "danger")
            return redirect(url_for(REDIRECT_URL))
    else:
        deposit_date = date.today()

    remaining_to_goal = goal.target_amount - goal.current_amount
    if deposit_amount > remaining_to_goal:
        flash(f"Die Einzahlung überschreitet das Sparziel. Maximal möglich: {remaining_to_goal:.2f} €.", "danger")
        return redirect(url_for(REDIRECT_URL))

    allowed, remaining_budget = can_book_goal_deposit(current_user.id, deposit_date, deposit_amount)
    if not allowed:
        flash(
            f"Einzahlung nicht möglich: Das vorhandene Monatsbudget würde überschritten. Verfügbar: {remaining_budget:.2f} €.",
            "danger"
        )
        return redirect(url_for(REDIRECT_URL))

    savings_category = get_or_create_savings_category()

    tx = Transaction(
        date=deposit_date,
        amount=deposit_amount,
        type="expense",
        description=f"Einzahlung Sparziel: {goal.name}",
        category_id=savings_category.id,
        user_id=current_user.id
    )

    goal.current_amount = round(goal.current_amount + deposit_amount, 2)

    db.session.add(tx)
    db.session.commit()

    flash("Einzahlung erfolgreich gebucht.", "success")
    return redirect(url_for(REDIRECT_URL))