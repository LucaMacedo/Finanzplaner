from datetime import datetime, timedelta

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.sql import func

from . import db
from .models import Budget, Category, Transaction, User


main_bp = Blueprint('main', __name__)

# Endpunkt der Startseite (mehrfach für Weiterleitungen genutzt)
INDEX_VIEW = 'main.index'


def _credentials():
    """Liest username/password aus JSON-Body oder Formulardaten."""
    data = request.get_json(silent=True) or {}
    username = request.form.get('username') or data.get('username')
    password = request.form.get('password') or data.get('password')
    return username, password


@main_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for(INDEX_VIEW))
    if request.method == 'POST':
        username, password = _credentials()
        if not username or not password:
            flash('Bitte Benutzername und Passwort angeben', 'danger')
            return redirect(url_for('main.register'))
        if User.query.filter_by(username=username).first():
            flash('Benutzername bereits vergeben', 'danger')
            return redirect(url_for('main.register'))
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Konto erstellt. Willkommen, ' + user.username + '!', 'success')
        return redirect(url_for(INDEX_VIEW))
    return render_template('register.html')


@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for(INDEX_VIEW))
    if request.method == 'POST':
        username, password = _credentials()
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            flash('Ungültige Anmeldedaten', 'danger')
            return redirect(url_for('main.login'))
        login_user(user)
        # Nur lokale Weiterleitungen zulassen (kein Open-Redirect)
        next_page = request.args.get('next')
        if not next_page or not next_page.startswith('/'):
            next_page = url_for(INDEX_VIEW)
        return redirect(next_page)
    return render_template('login.html')


@main_bp.route('/logout', methods=['GET'])
@login_required
def logout():
    logout_user()
    flash('Erfolgreich abgemeldet', 'info')
    return redirect(url_for('main.login'))


def _get_month_range(month):
    start = datetime.strptime(month + '-01', '%Y-%m-%d').date()
    if start.month == 12:
        end = start.replace(year=start.year + 1, month=1, day=1)
    else:
        end = start.replace(month=start.month + 1, day=1)
    return start, end


@main_bp.route('/', methods=['GET'])
@login_required
def index():
    month = request.args.get('month') or datetime.now().strftime('%Y-%m')
    overall_budget = Budget.query.filter_by(user_id=current_user.id, category=None, month=month).first()
    overall_amount = overall_budget.amount if overall_budget else None
    start, end = _get_month_range(month)

    expenses = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == 'expense',
        Transaction.date >= start,
        Transaction.date < end,
    ).scalar() or 0.0

    remaining = None
    percent = None
    warning = None
    if overall_amount is not None:
        remaining = overall_amount - expenses
        percent = expenses / overall_amount if overall_amount > 0 else 0
        if percent >= 1.0:
            warning = 'over'
        elif percent >= 0.8:
            warning = 'warn'

    recent = Transaction.query.filter_by(user_id=current_user.id).order_by(
        Transaction.date.desc()).limit(10).all()
    return render_template(
        'index.html',
        month=month,
        overall_amount=overall_amount,
        expenses=expenses,
        remaining=remaining,
        percent=percent,
        warning=warning,
        recent=recent,
    )


def _parse_transaction_form(form):
    """Validiert das Buchungs-Formular; gibt (date, amount, type, error) zurück."""
    date_str = form.get('date')
    amount = form.get('amount')
    booking_type = form.get('type')
    if not date_str or not amount or not booking_type:
        return None, None, None, 'Bitte Datum, Betrag und Typ angeben'
    try:
        booking_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        parsed_amount = float(amount)
        if parsed_amount < 0:
            raise ValueError()
    except (ValueError, TypeError):
        return None, None, None, 'Ungültiges Datum oder Betrag'
    return booking_date, parsed_amount, booking_type, None


@main_bp.route('/transactions', methods=['GET', 'POST'])
@login_required
def transactions():
    categories = Category.query.order_by(Category.name).all()
    if request.method == 'POST':
        booking_date, parsed_amount, booking_type, error = _parse_transaction_form(request.form)
        if error:
            flash(error, 'danger')
            return redirect(url_for('main.transactions'))
        category_id = request.form.get('category') or None
        category = db.session.get(Category, int(category_id)) if category_id else None
        transaction = Transaction(
            date=booking_date,
            amount=parsed_amount,
            type=booking_type,
            category=category,
            description=request.form.get('description'),
            user=current_user,
        )
        db.session.add(transaction)
        db.session.commit()
        flash('Buchung hinzugefügt', 'success')
        return redirect(url_for('main.transactions'))

    month = request.args.get('month')
    category_id = request.args.get('category')
    query = Transaction.query.filter_by(user_id=current_user.id)
    if month:
        start, end = _get_month_range(month)
        query = query.filter(Transaction.date >= start, Transaction.date < end)
    if category_id:
        query = query.filter(Transaction.category_id == int(category_id))
    transactions_list = query.order_by(Transaction.date.desc()).all()
    return render_template(
        'transactions.html',
        transactions=transactions_list,
        categories=categories,
        month=month,
        selected_category=category_id,
    )


def _save_budget(category, month, amount):
    """Legt ein Budget an oder aktualisiert ein bestehendes (pro Benutzer)."""
    budget_item = Budget.query.filter_by(
        user_id=current_user.id, category=category, month=month).first()
    if budget_item:
        budget_item.amount = amount
    else:
        db.session.add(Budget(user=current_user, category=category, month=month, amount=amount))


@main_bp.route('/budget', methods=['GET', 'POST'])
@login_required
def budget():
    categories = Category.query.order_by(Category.name).all()
    month = request.args.get('month') or datetime.now().strftime('%Y-%m')
    if request.method == 'POST':
        category_id = request.form.get('category') or None
        amount = request.form.get('amount')
        try:
            parsed_amount = float(amount)
            if parsed_amount < 0:
                raise ValueError()
        except (ValueError, TypeError):
            flash('Ungültiger Betrag', 'danger')
            return redirect(url_for('main.budget'))
        category = None if category_id == 'overall' else db.session.get(Category, int(category_id))
        _save_budget(category, month, parsed_amount)
        db.session.commit()
        flash('Budget gespeichert', 'success')
        return redirect(url_for('main.budget'))

    budgets = {
        budget_item.category.name if budget_item.category else 'Overall': budget_item
        for budget_item in Budget.query.filter_by(user_id=current_user.id, month=month).all()
    }
    return render_template('budget.html', categories=categories, budgets=budgets, month=month)


@main_bp.route('/categories', methods=['POST'])
@login_required
def add_category():
    name = (request.form.get('name') or '').strip()
    if not name:
        return jsonify({'error': 'Name fehlt'}), 400
    if Category.query.filter_by(name=name).first():
        return jsonify({'error': 'Kategorie existiert bereits'}), 400
    category = Category(name=name)
    db.session.add(category)
    db.session.commit()
    return jsonify({'id': category.id, 'name': category.name})


@main_bp.route('/categories/delete', methods=['POST'])
@login_required
def delete_category():
    category_id = request.form.get('id')
    if not category_id or not category_id.isdigit():
        return jsonify({'error': 'Nicht gefunden'}), 404
    category = db.session.get(Category, int(category_id))
    if not category:
        return jsonify({'error': 'Nicht gefunden'}), 404
    if Transaction.query.filter_by(category=category).first():
        return jsonify({'error': 'Kategorie hat Buchungen'}), 400
    db.session.delete(category)
    db.session.commit()
    return jsonify({'ok': True})


@main_bp.route('/reports', methods=['GET'])
@login_required
def reports():
    month = request.args.get('month') or datetime.now().strftime('%Y-%m')
    start, end = _get_month_range(month)

    labels = []
    data = []
    for category in Category.query.all():
        expenses = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'expense',
            Transaction.category == category,
            Transaction.date >= start,
            Transaction.date < end,
        ).scalar() or 0
        labels.append(category.name)
        data.append(round(expenses, 2))

    days = []
    values = []
    day = start
    cumulative = 0.0
    while day < end:
        day_sum = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == 'expense',
            Transaction.date == day,
        ).scalar() or 0
        cumulative += day_sum
        days.append(day.strftime('%Y-%m-%d'))
        values.append(round(cumulative, 2))
        day = day + timedelta(days=1)

    return render_template('reports.html', labels=labels, data=data, days=days, values=values, month=month)
