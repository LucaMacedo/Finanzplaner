"""
recurring_transaction
=====================

Autonome Schnittstelle fuer wiederkehrende Buchungen (Dauerauftraege).

Kern (ohne externe Abhaengigkeiten):

    from recurring_transaction import create_recurring, process_all_due
    rec = create_recurring(
        user_id=1, amount=350.0, type='expense',
        description='Miete', interval='monthly',
        next_due_date='2025-01-01',
    )
    generated, updated = process_all_due([rec])

Optionaler Flask-Adapter:

    from recurring_transaction import init_recurring
    init_recurring(app, RecurringTransactionModel, TransactionModel, db)
    # registriert Routen unter /recurring
"""

from .recurring_transaction import (
    Interval,
    RecurringTransaction,
    GeneratedTransaction,
    create_recurring,
    compute_next_due_date,
    generate_due_transactions,
    advance_recurring,
    process_all_due,
    recurring_to_dict,
    create_recurring_blueprint,
    init_recurring,
)

__all__ = [
    'Interval',
    'RecurringTransaction',
    'GeneratedTransaction',
    'create_recurring',
    'compute_next_due_date',
    'generate_due_transactions',
    'advance_recurring',
    'process_all_due',
    'recurring_to_dict',
    'create_recurring_blueprint',
    'init_recurring',
]
