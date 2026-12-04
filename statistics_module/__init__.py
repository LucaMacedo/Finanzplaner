"""
statistics_module
=================

Autonome Schnittstelle fuer Monatsvergleich und Statistiken (/statistics).

Kern (ohne externe Abhaengigkeiten):

    from statistics_module import build_statistics, to_chart_data

    result = build_statistics(transactions)
    chart = to_chart_data(result)

Optionaler Flask-Adapter:

    from statistics_module import init_statistics
    init_statistics(app, TransactionModel, db)
    # registriert Routen unter /statistics
"""

from .statistics_module import (
    StatTransaction,
    MonthStat,
    CategoryStat,
    StatisticsResult,
    month_key,
    monthly_trend,
    category_ranking,
    overall_averages,
    compare_months,
    build_statistics,
    to_chart_data,
    create_statistics_blueprint,
    init_statistics,
)

__all__ = [
    'StatTransaction',
    'MonthStat',
    'CategoryStat',
    'StatisticsResult',
    'month_key',
    'monthly_trend',
    'category_ranking',
    'overall_averages',
    'compare_months',
    'build_statistics',
    'to_chart_data',
    'create_statistics_blueprint',
    'init_statistics',
]
