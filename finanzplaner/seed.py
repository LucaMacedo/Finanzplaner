from datetime import datetime

from . import db
from .models import Budget, Category, Transaction, User


def init_db(app):
    with app.app_context():
        db.create_all()
        # Demo-Benutzer zum Testen (username: demo, passwort: demo123)
        if not User.query.filter_by(username='demo').first():
            demo = User(username='demo')
            demo.set_password('demo123')
            db.session.add(demo)
            db.session.commit()

        defaults = ['Miete', 'Essen', 'Transport', 'Freizeit', 'Studium', 'Sonstiges']
        for name in defaults:
            if not Category.query.filter_by(name=name).first():
                db.session.add(Category(name=name))
        db.session.commit()

        demo = User.query.first()
        cur_month = datetime.now().strftime('%Y-%m')
        if not Budget.query.filter_by(user=demo, month=cur_month).first():
            db.session.add(Budget(user=demo, category=None, month=cur_month, amount=800))
            cat_map = {category.name: category for category in Category.query.all()}
            db.session.add(Budget(user=demo, category=cat_map['Miete'], month=cur_month, amount=350))
            db.session.add(Budget(user=demo, category=cat_map['Essen'], month=cur_month, amount=150))
            db.session.add(Budget(user=demo, category=cat_map['Transport'], month=cur_month, amount=50))
            db.session.add(Budget(user=demo, category=cat_map['Freizeit'], month=cur_month, amount=100))
        db.session.commit()

        if not Transaction.query.first():
            cat_map = {category.name: category for category in Category.query.all()}
            demo = User.query.first()
            today = datetime.now().date()
            samples = [
                (today.replace(day=2), -350, 'expense', 'Miete', 'Miete bezahlt'),
                (today.replace(day=3), -25.5, 'expense', 'Essen', 'Pasta'),
                (today.replace(day=5), -12.0, 'expense', 'Transport', 'Bus-Ticket'),
                (today.replace(day=8), -30.0, 'expense', 'Freizeit', 'Kino'),
                (today.replace(day=10), 450.0, 'income', None, 'BAföG'),
                (today.replace(day=12), -60.0, 'expense', 'Studium', 'Bücher'),
            ]
            for booking_date, amount, booking_type, category_name, description in samples:
                category = cat_map.get(category_name) if category_name else None
                db.session.add(
                    Transaction(
                        date=booking_date,
                        amount=abs(amount),
                        type=booking_type,
                        category=category,
                        description=description,
                        user=demo,
                    )
                )
            db.session.commit()
