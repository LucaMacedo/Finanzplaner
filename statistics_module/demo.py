"""Kleines Demo-Skript fuer das Statistik-Modul.

Zeigt die Kern-Auswertung mit Beispieldaten - ohne Flask und ohne Datenbank.

Ausfuehren:
    python statistics_module/demo.py
"""

import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from statistics_module import (   # noqa: E402
    StatTransaction, build_statistics, compare_months, to_chart_data,
)


def main() -> None:
    transactions = [
        StatTransaction(date(2026, 5, 10), 900.0, 'income', 'Gehalt'),
        StatTransaction(date(2026, 5, 1), 350.0, 'expense', 'Miete'),
        StatTransaction(date(2026, 5, 3), 90.0, 'expense', 'Essen'),

        StatTransaction(date(2026, 6, 10), 950.0, 'income', 'Gehalt'),
        StatTransaction(date(2026, 6, 1), 350.0, 'expense', 'Miete'),
        StatTransaction(date(2026, 6, 4), 120.0, 'expense', 'Essen'),
        StatTransaction(date(2026, 6, 9), 40.0, 'expense', 'Transport'),
    ]

    result = build_statistics(transactions)

    print('--- Monatlicher Trend ---')
    for m in result.months:
        print('  %s: Einnahmen %.2f, Ausgaben %.2f, Saldo %.2f'
              % (m.month, m.income, m.expense, m.net))

    print('\n--- Durchschnitt pro Monat ---')
    print('  Einnahmen %.2f | Ausgaben %.2f | Saldo %.2f'
          % (result.avg_income, result.avg_expense, result.avg_net))

    print('\n--- Kategorien-Ranking (Ausgaben) ---')
    for c in result.category_ranking:
        print('  %-12s Summe %.2f | Ø/Monat %.2f | Anteil %.1f%%'
              % (c.category, c.total, c.average, c.share * 100))

    print('\n--- Vergleich Mai vs. Juni ---')
    print(json.dumps(compare_months(transactions, '2026-05', '2026-06'),
                     indent=2, ensure_ascii=False))

    print('\n--- Chart.js-Daten ---')
    print(json.dumps(to_chart_data(result), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
