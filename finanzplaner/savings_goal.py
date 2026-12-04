from datetime import date
from flask_sqlalchemy import SQLAlchemy

# Not necessary because DB is already defined in __init__.py, but kept for clarity
# db = SQLAlchemy()
from . import db # import from init file

class SavingsGoal(db.Model):
    __tablename__ = "savings_goals"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, nullable=False, default=0.0)
    deadline = db.Column(db.Date, nullable=False)

    # Erweiterung für die Fachanforderung
    contribution_frequency = db.Column(db.String(20), nullable=False)  # "weekly" | "monthly"
    reason = db.Column(db.Text, nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def progress_percentage(self):
        if self.target_amount <= 0:
            return 0.0
        progress = (self.current_amount / self.target_amount) * 100
        return round(min(progress, 100.0), 2)

    def remaining_amount(self):
        return round(max(self.target_amount - self.current_amount, 0.0), 2)

    def recommended_installment(self):
        today = date.today()

        if self.deadline <= today:
            return self.remaining_amount()

        days_left = (self.deadline - today).days
        remaining = self.remaining_amount()

        if remaining <= 0:
            return 0.0

        if self.contribution_frequency == "weekly":
            weeks_left = max(days_left / 7, 1)
            return round(remaining / weeks_left, 2)

        # Standard: monthly
        months_left = max(days_left / 30, 1)
        return round(remaining / months_left, 2)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "target_amount": self.target_amount,
            "current_amount": self.current_amount,
            "deadline": self.deadline.isoformat(),
            "contribution_frequency": self.contribution_frequency,
            "reason": self.reason,
            "user_id": self.user_id,
            "progress_percentage": self.progress_percentage(),
            "remaining_amount": self.remaining_amount(),
            "recommended_installment": self.recommended_installment(),
        }