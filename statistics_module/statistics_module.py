"""
Statistik-Modul (/statistics).

Eine autonome Schnittstelle zum Vergleich von Einnahmen und Ausgaben ueber
mehrere Monate: monatlicher Trend, Durchschnittswerte und ein Ranking der
Kategorien.

Der Kern dieses Moduls haengt von KEINER externen Bibliothek ab - nur von
der Python-Standardbibliothek (datetime, dataclasses). Dadurch laesst sich
der Kern in jedem Projekt verwenden und ohne laufende Anwendung testen.

Schnittstellen-Ebenen
---------------------
1. KERN (ohne Abhaengigkeiten):
       StatTransaction              Datenklasse fuer eine (Eingabe-)Buchung
       MonthStat                    Ergebnis pro Monat (income/expense/net)
       CategoryStat                 Ergebnis pro Kategorie (total/average/share)
       StatisticsResult             Gesamtergebnis der Auswertung
       build_statistics(txns)       -> StatisticsResult  (Haupteinstieg)
       monthly_trend(txns)          -> List[MonthStat]
       category_ranking(txns)       -> List[CategoryStat]
       overall_averages(txns)       -> Dict[str, float]
       compare_months(txns, a, b)   -> Dict[str, Any]
       to_chart_data(result)        -> Dict[str, Any]  (fuer Chart.js)

2. OPTIONALER Flask-Adapter (nur falls Flask im Zielprojekt genutzt wird;
   Flask wird erst beim Aufruf importiert, nicht beim Import des Moduls):
       create_statistics_blueprint(...)  -> flask.Blueprint
       init_statistics(app, models, db)  -> registriert Routen unter /statistics

Gemeinsame Basismodelle (werden hier NUR als Typen referenziert):
    User         id, username, password_hash
    Category     id, name
    Transaction  id, date, amount, type, description, category_id, user_id
    Budget       id, user_id, category_id, month (YYYY-MM), amount
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import TYPE_CHECKING, Any, Callable, Dict, Iterable, List, Optional

if TYPE_CHECKING:
    import flask


# ---------------------------------------------------------------------------
# Datenklassen
# ---------------------------------------------------------------------------
@dataclass
class StatTransaction:
    """Eine Buchung als Eingabe fuer die Auswertung.

    Es werden nur die fuer Statistiken relevanten Felder benoetigt.
    ``category_name`` ist optional; fehlt er, wird die Buchung der
    Sammelkategorie ``"Ohne Kategorie"`` zugeordnet.
    """
    date: date
    amount: float
    type: str                       # 'income' oder 'expense'
    category_name: Optional[str] = None
    category_id: Optional[int] = None
    user_id: Optional[int] = None


@dataclass
class MonthStat:
    """Zusammenfassung eines einzelnen Monats."""
    month: str                      # 'YYYY-MM'
    income: float = 0.0
    expense: float = 0.0

    @property
    def net(self) -> float:
        """Saldo des Monats (Einnahmen minus Ausgaben)."""
        return round(self.income - self.expense, 2)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'month': self.month,
            'income': round(self.income, 2),
            'expense': round(self.expense, 2),
            'net': self.net,
        }


@dataclass
class CategoryStat:
    """Auswertung einer Kategorie ueber den gesamten Zeitraum."""
    category: str
    total: float = 0.0
    average: float = 0.0            # Durchschnitt pro aktivem Monat
    share: float = 0.0             # Anteil an den Gesamtausgaben (0..1)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'category': self.category,
            'total': round(self.total, 2),
            'average': round(self.average, 2),
            'share': round(self.share, 4),
        }


@dataclass
class StatisticsResult:
    """Gesamtergebnis der Statistik-Auswertung."""
    months: List[MonthStat] = field(default_factory=list)
    category_ranking: List[CategoryStat] = field(default_factory=list)
    total_income: float = 0.0
    total_expense: float = 0.0
    avg_income: float = 0.0
    avg_expense: float = 0.0
    avg_net: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            'months': [m.to_dict() for m in self.months],
            'category_ranking': [c.to_dict() for c in self.category_ranking],
            'total_income': round(self.total_income, 2),
            'total_expense': round(self.total_expense, 2),
            'avg_income': round(self.avg_income, 2),
            'avg_expense': round(self.avg_expense, 2),
            'avg_net': round(self.avg_net, 2),
        }


# ---------------------------------------------------------------------------
# Hilfsfunktionen (intern)
# ---------------------------------------------------------------------------
NO_CATEGORY = 'Ohne Kategorie'


def _read(tx: Any, name: str) -> Any:
    """Liest ein Feld sowohl aus Objekten (Attribut) als auch aus dict."""
    if isinstance(tx, dict):
        return tx.get(name)
    return getattr(tx, name, None)


def _to_date(value: Any) -> date:
    """Wandelt date/datetime/ISO-String in ein ``date`` um."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return datetime.strptime(value[:10], '%Y-%m-%d').date()
    raise ValueError('Ungueltiges Datum: %r' % (value,))


def month_key(value: Any) -> str:
    """Gibt den Monatsschluessel 'YYYY-MM' fuer ein Datum zurueck."""
    return _to_date(value).strftime('%Y-%m')


def _normalize(transactions: Iterable[Any]) -> List[StatTransaction]:
    """Wandelt beliebige Buchungs-Objekte/dicts in StatTransaction um."""
    result: List[StatTransaction] = []
    for tx in transactions:
        if isinstance(tx, StatTransaction):
            result.append(tx)
            continue
        category = _read(tx, 'category_name')
        if category is None:
            category = _read(tx, 'category')  # evtl. Objekt oder Name
            category = _read(category, 'name') if category is not None and not isinstance(category, str) else category
        result.append(
            StatTransaction(
                date=_to_date(_read(tx, 'date')),
                amount=float(_read(tx, 'amount') or 0.0),
                type=str(_read(tx, 'type') or 'expense'),
                category_name=category,
                category_id=_read(tx, 'category_id'),
                user_id=_read(tx, 'user_id'),
            )
        )
    return result


def _distinct_months(txns: List[StatTransaction]) -> List[str]:
    return sorted({month_key(t.date) for t in txns})


# ---------------------------------------------------------------------------
# Kern-Auswertungen
# ---------------------------------------------------------------------------
def monthly_trend(transactions: Iterable[Any],
                  months: Optional[List[str]] = None) -> List[MonthStat]:
    """Berechnet Einnahmen/Ausgaben pro Monat (aufsteigend sortiert).

    :param transactions: iterierbare Buchungen (StatTransaction, Objekt, dict)
    :param months:       optionale feste Monatsliste ('YYYY-MM'); fehlende
                         Monate werden mit 0 aufgefuellt. Ohne Angabe werden
                         nur die tatsaechlich vorkommenden Monate genutzt.
    :return:             Liste von MonthStat, aufsteigend nach Monat
    """
    txns = _normalize(transactions)
    buckets: Dict[str, MonthStat] = {}

    def bucket(key: str) -> MonthStat:
        if key not in buckets:
            buckets[key] = MonthStat(month=key)
        return buckets[key]

    if months:
        for key in months:
            bucket(key)

    for t in txns:
        key = month_key(t.date)
        if months is not None and key not in buckets:
            continue  # ausserhalb des gewuenschten Zeitraums
        stat = bucket(key)
        if t.type == 'income':
            stat.income += t.amount
        else:
            stat.expense += t.amount

    return [buckets[k] for k in sorted(buckets)]


def category_ranking(transactions: Iterable[Any],
                     type: str = 'expense') -> List[CategoryStat]:
    """Rangliste der Kategorien nach Summe (absteigend).

    :param type: 'expense' (Standard) oder 'income'
    :return:     Liste von CategoryStat, absteigend nach Summe. ``average``
                 ist der Durchschnitt pro aktivem Monat, ``share`` der Anteil
                 an der Gesamtsumme des gewaehlten Typs.
    """
    txns = _normalize(transactions)
    relevant = [t for t in txns if t.type == type]
    active_months = max(1, len(_distinct_months(txns)))

    totals: Dict[str, float] = {}
    for t in relevant:
        name = t.category_name or NO_CATEGORY
        totals[name] = totals.get(name, 0.0) + t.amount

    grand_total = sum(totals.values())
    ranking = [
        CategoryStat(
            category=name,
            total=total,
            average=total / active_months,
            share=(total / grand_total) if grand_total else 0.0,
        )
        for name, total in totals.items()
    ]
    ranking.sort(key=lambda c: c.total, reverse=True)
    return ranking


def overall_averages(transactions: Iterable[Any]) -> Dict[str, float]:
    """Durchschnittliche Einnahmen/Ausgaben/Saldo pro aktivem Monat."""
    txns = _normalize(transactions)
    active_months = max(1, len(_distinct_months(txns)))
    income = sum(t.amount for t in txns if t.type == 'income')
    expense = sum(t.amount for t in txns if t.type == 'expense')
    return {
        'avg_income': round(income / active_months, 2),
        'avg_expense': round(expense / active_months, 2),
        'avg_net': round((income - expense) / active_months, 2),
    }


def compare_months(transactions: Iterable[Any], month_a: str,
                   month_b: str) -> Dict[str, Any]:
    """Vergleicht zwei Monate direkt miteinander.

    :return: dict mit den beiden Monats-Auswertungen und den Differenzen
             (b minus a) fuer income, expense und net.
    """
    trend = {m.month: m for m in monthly_trend(transactions, months=[month_a, month_b])}
    a = trend[month_a]
    b = trend[month_b]
    return {
        'month_a': a.to_dict(),
        'month_b': b.to_dict(),
        'diff': {
            'income': round(b.income - a.income, 2),
            'expense': round(b.expense - a.expense, 2),
            'net': round(b.net - a.net, 2),
        },
    }


def build_statistics(transactions: Iterable[Any],
                     months: Optional[List[str]] = None) -> StatisticsResult:
    """Haupteinstieg: berechnet die komplette Auswertung auf einmal."""
    txns = _normalize(transactions)
    trend = monthly_trend(txns, months=months)
    ranking = category_ranking(txns, type='expense')
    averages = overall_averages(txns)

    return StatisticsResult(
        months=trend,
        category_ranking=ranking,
        total_income=round(sum(m.income for m in trend), 2),
        total_expense=round(sum(m.expense for m in trend), 2),
        avg_income=averages['avg_income'],
        avg_expense=averages['avg_expense'],
        avg_net=averages['avg_net'],
    )


def to_chart_data(result: StatisticsResult) -> Dict[str, Any]:
    """Bereitet das Ergebnis fuer ein Chart.js-Frontend auf.

    :return: dict mit Labels und Datenreihen fuer den Monats-Trend sowie
             fuer das Kategorien-Ranking.
    """
    return {
        'trend': {
            'labels': [m.month for m in result.months],
            'income': [round(m.income, 2) for m in result.months],
            'expense': [round(m.expense, 2) for m in result.months],
            'net': [m.net for m in result.months],
        },
        'categories': {
            'labels': [c.category for c in result.category_ranking],
            'data': [round(c.total, 2) for c in result.category_ranking],
        },
    }


# ---------------------------------------------------------------------------
# Optionaler Flask-Adapter
# ---------------------------------------------------------------------------
def create_statistics_blueprint(
    get_transactions_for_user: Callable[[int], Iterable[Any]],
    get_current_user_id: Callable[[], int],
    url_prefix: str = '/statistics',
) -> "flask.Blueprint":
    """Erstellt einen Flask-Blueprint mit den Statistik-Routen.

    Die Anbindung an eine konkrete Datenbank erfolgt ueber die beiden
    injizierten Funktionen - das Modul bleibt dadurch unabhaengig von
    einem konkreten ORM.

    :param get_transactions_for_user: Funktion (user_id) -> Buchungen
    :param get_current_user_id:       Funktion () -> id des eingeloggten Users
    :param url_prefix:                Prefix der Routen (Standard '/statistics')
    :return:                          Flask-Blueprint

    Routen:
        GET /statistics          -> komplette Auswertung als JSON
        GET /statistics/chart    -> aufbereitete Chart.js-Daten als JSON
        GET /statistics/compare  -> Vergleich zweier Monate (?a=..&b=..)
    """
    from flask import Blueprint, jsonify, request  # lazy import

    bp = Blueprint('statistics', __name__, url_prefix=url_prefix)

    def _load():
        """Laedt die Buchungen des eingeloggten Users.

        Rueckgabe: (transactions, error_response). Ist niemand eingeloggt,
        wird (None, 401-Antwort) zurueckgegeben, damit keine Route crasht.
        """
        user_id = get_current_user_id()
        if user_id is None:
            return None, (jsonify({'error': 'Login erforderlich'}), 401)
        return _normalize(get_transactions_for_user(user_id)), None

    @bp.route('', methods=['GET'])
    @bp.route('/', methods=['GET'])
    def statistics_overview():
        txns, error = _load()
        if error:
            return error
        return jsonify(build_statistics(txns).to_dict())

    @bp.route('/chart', methods=['GET'])
    def statistics_chart():
        txns, error = _load()
        if error:
            return error
        return jsonify(to_chart_data(build_statistics(txns)))

    @bp.route('/compare', methods=['GET'])
    def statistics_compare():
        txns, error = _load()
        if error:
            return error
        month_a = request.args.get('a')
        month_b = request.args.get('b')
        if not month_a or not month_b:
            return jsonify({'error': "Parameter 'a' und 'b' erforderlich"}), 400
        return jsonify(compare_months(txns, month_a, month_b))

    return bp


def init_statistics(
    app: Any,
    transaction_model: Any,
    db: Any,
    get_current_user_id: Optional[Callable[[], int]] = None,
    url_prefix: str = '/statistics',
) -> "flask.Blueprint":
    """Bindet das Statistik-Modul an eine bestehende Flask-App an.

    :param app:                 die Flask-App
    :param transaction_model:   das SQLAlchemy-Transaction-Modell
    :param db:                  die SQLAlchemy-Instanz
    :param get_current_user_id: optional; Standard nutzt flask_login.current_user
    :param url_prefix:          Prefix der Routen
    :return:                    der registrierte Blueprint
    """
    if get_current_user_id is None:
        def get_current_user_id():  # type: ignore
            from flask_login import current_user
            return getattr(current_user, 'id', None)

    def get_transactions_for_user(user_id: int) -> List[StatTransaction]:
        rows = (
            db.session.query(transaction_model)
            .filter(transaction_model.user_id == user_id)
            .all()
        )
        result: List[StatTransaction] = []
        for row in rows:
            category = getattr(row, 'category', None)
            result.append(
                StatTransaction(
                    date=_to_date(row.date),
                    amount=float(row.amount),
                    type=str(row.type),
                    category_name=getattr(category, 'name', None),
                    category_id=getattr(row, 'category_id', None),
                    user_id=getattr(row, 'user_id', None),
                )
            )
        return result

    bp = create_statistics_blueprint(
        get_transactions_for_user, get_current_user_id, url_prefix=url_prefix
    )
    app.register_blueprint(bp)
    return bp
