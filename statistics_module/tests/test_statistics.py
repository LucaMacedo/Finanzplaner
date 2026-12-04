"""Unit-Tests fuer den framework-unabhaengigen Kern des Statistik-Moduls.

Die Tests kommen ohne Flask und ohne Datenbank aus - es werden nur
Beispiel-Buchungen erzeugt und die Berechnungen geprueft.
"""

import os
import sys
import unittest
from datetime import date

# Modul-Wurzel importierbar machen (statistics_module/tests/ -> statistics_module/..)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from statistics_module import (          # noqa: E402
    StatTransaction,
    build_statistics,
    category_ranking,
    compare_months,
    monthly_trend,
    month_key,
    overall_averages,
    to_chart_data,
)


def sample_transactions():
    """Drei Monate mit Einnahmen und Ausgaben in mehreren Kategorien."""
    return [
        StatTransaction(date(2026, 1, 10), 1000.0, 'income', 'Gehalt'),
        StatTransaction(date(2026, 1, 2), 350.0, 'expense', 'Miete'),
        StatTransaction(date(2026, 1, 5), 100.0, 'expense', 'Essen'),

        StatTransaction(date(2026, 2, 10), 1000.0, 'income', 'Gehalt'),
        StatTransaction(date(2026, 2, 2), 350.0, 'expense', 'Miete'),
        StatTransaction(date(2026, 2, 5), 150.0, 'expense', 'Essen'),
        StatTransaction(date(2026, 2, 8), 50.0, 'expense', 'Transport'),

        StatTransaction(date(2026, 3, 10), 1200.0, 'income', 'Gehalt'),
        StatTransaction(date(2026, 3, 2), 350.0, 'expense', 'Miete'),
        StatTransaction(date(2026, 3, 8), 200.0, 'expense', 'Freizeit'),
    ]


class MonthKeyTests(unittest.TestCase):
    def test_month_key_from_date(self):
        self.assertEqual(month_key(date(2026, 3, 9)), '2026-03')

    def test_month_key_from_iso_string(self):
        self.assertEqual(month_key('2026-12-24'), '2026-12')


class MonthlyTrendTests(unittest.TestCase):
    def test_trend_is_sorted_and_correct(self):
        trend = monthly_trend(sample_transactions())
        self.assertEqual([m.month for m in trend], ['2026-01', '2026-02', '2026-03'])
        jan = trend[0]
        self.assertEqual(jan.income, 1000.0)
        self.assertEqual(jan.expense, 450.0)
        self.assertEqual(jan.net, 550.0)

    def test_trend_fills_requested_months_with_zero(self):
        trend = monthly_trend(sample_transactions(), months=['2026-01', '2025-12'])
        by_month = {m.month: m for m in trend}
        self.assertEqual(by_month['2025-12'].income, 0.0)
        self.assertEqual(by_month['2025-12'].expense, 0.0)

    def test_empty_input(self):
        self.assertEqual(monthly_trend([]), [])


class CategoryRankingTests(unittest.TestCase):
    def test_ranking_order_and_values(self):
        ranking = category_ranking(sample_transactions())
        self.assertEqual([c.category for c in ranking],
                         ['Miete', 'Essen', 'Freizeit', 'Transport'])
        miete = ranking[0]
        self.assertAlmostEqual(miete.total, 1050.0)
        self.assertAlmostEqual(miete.average, 350.0)      # 1050 / 3 Monate
        self.assertAlmostEqual(miete.share, 1050.0 / 1550.0, places=4)

    def test_missing_category_is_grouped(self):
        txns = [StatTransaction(date(2026, 1, 1), 20.0, 'expense', None)]
        ranking = category_ranking(txns)
        self.assertEqual(ranking[0].category, 'Ohne Kategorie')


class AverageTests(unittest.TestCase):
    def test_overall_averages(self):
        avg = overall_averages(sample_transactions())
        self.assertAlmostEqual(avg['avg_income'], 3200.0 / 3, places=2)
        self.assertAlmostEqual(avg['avg_expense'], 1550.0 / 3, places=2)
        self.assertAlmostEqual(avg['avg_net'], (3200.0 - 1550.0) / 3, places=2)


class CompareMonthsTests(unittest.TestCase):
    def test_compare(self):
        result = compare_months(sample_transactions(), '2026-01', '2026-03')
        self.assertEqual(result['diff']['income'], 200.0)
        self.assertEqual(result['diff']['expense'], 100.0)
        self.assertEqual(result['diff']['net'], 100.0)


class BuildStatisticsTests(unittest.TestCase):
    def test_totals_and_averages(self):
        result = build_statistics(sample_transactions())
        self.assertEqual(result.total_income, 3200.0)
        self.assertEqual(result.total_expense, 1550.0)
        self.assertAlmostEqual(result.avg_expense, 1550.0 / 3, places=2)
        self.assertEqual(len(result.months), 3)
        self.assertEqual(len(result.category_ranking), 4)

    def test_to_dict_is_json_serializable(self):
        import json
        result = build_statistics(sample_transactions())
        json.dumps(result.to_dict())  # darf keine Exception werfen


class NormalizeTests(unittest.TestCase):
    def test_accepts_dicts(self):
        txns = [{'date': '2026-01-05', 'amount': 30.0, 'type': 'expense',
                 'category_name': 'Essen'}]
        trend = monthly_trend(txns)
        self.assertEqual(trend[0].expense, 30.0)

    def test_accepts_plain_objects(self):
        class Row:
            date = date(2026, 1, 5)
            amount = 40.0
            type = 'income'
            category_name = 'Gehalt'
        trend = monthly_trend([Row()])
        self.assertEqual(trend[0].income, 40.0)


class ChartDataTests(unittest.TestCase):
    def test_chart_shape(self):
        chart = to_chart_data(build_statistics(sample_transactions()))
        self.assertEqual(chart['trend']['labels'], ['2026-01', '2026-02', '2026-03'])
        self.assertEqual(len(chart['trend']['income']), 3)
        self.assertEqual(chart['categories']['labels'][0], 'Miete')


if __name__ == '__main__':
    unittest.main()
