"""
Wiederkehrende-Buchungen-Modul (/recurring).

Eine autonome Schnittstelle zum Verwalten von Dauerauftraegen und zur
automatischen Erzeugung faelliger Transaktionen.

Der Kern dieses Moduls haengt von KEINER externen Bibliothek ab – nur von
der Python-Standardbibliothek (datetime, enum, dataclasses). Dadurch laesst
sich das Modul in jedem beliebigen Projekt verwenden.

Schnittstellen-Ebenen
---------------------
1. KERN (ohne Abhaengigkeiten):
       RecurringTransaction         Datenklasse fuer einen Dauerauftrag
       Interval                     Enum: DAILY, WEEKLY, MONTHLY, YEARLY
       create_recurring(...)        -> RecurringTransaction  (anlegen)
       compute_next_due_date(...)   -> date                  (naechstes Datum)
       generate_due_transactions(recurring, today)
                                    -> List[GeneratedTransaction]
       advance_recurring(recurring, today)
                                    -> RecurringTransaction  (Datum vorruecken)
       process_all_due(recurrings, today)
                                    -> Tuple[List[GeneratedTransaction],
                                             List[RecurringTransaction]]

2. OPTIONALER Flask-Adapter (nur falls Flask im Zielprojekt genutzt wird;
   Flask wird erst beim Aufruf importiert, nicht beim Import des Moduls):
       create_recurring_blueprint(...)  -> flask.Blueprint
       init_recurring(app, models)      -> registriert Routen unter /recurring

Datenmodell
-----------
RecurringTransaction
    id             int | None
    user_id        int
    amount         float           Betrag (positiv)
    type           str             'income' oder 'expense'
    description    str             z.B. "Miete"
    category_id    int | None      optionale Kategorie
    interval       Interval        DAILY | WEEKLY | MONTHLY | YEARLY
    next_due_date  date            naechstes Faelligkeitsdatum

GeneratedTransaction
    date           date
    amount         float
    type           str
    description    str
    category_id    int | None
    user_id        int
    recurring_id   int | None

Basismodelle (gemeinsame Basis, werden hier NUR als Typen referenziert):
    User         id, username, password_hash
    Category     id, name
    Transaction  id, date, amount, type, description, category_id, user_id
    Budget       id, user_id, category_id, month (YYYY-MM), amount
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from enum import Enum
from typing import (
    TYPE_CHECKING, Any, Callable, Dict, Iterable, List, Optional, Tuple,
)

if TYPE_CHECKING:
    import flask


# ---------------------------------------------------------------------------
# Interval-Enum
# ---------------------------------------------------------------------------
class Interval(str, Enum):
    """Wiederholungsintervall eines Dauerauftrags."""
    DAILY = 'daily'
    WEEKLY = 'weekly'
    MONTHLY = 'monthly'
    YEARLY = 'yearly'


# ---------------------------------------------------------------------------
# Datenklassen
# ---------------------------------------------------------------------------
@dataclass
class RecurringTransaction:
    """Repraesentiert einen Dauerauftrag (eigene Tabelle RecurringTransaction).

    Felder
    ------
    id            Primaerschluessel (None, solange noch nicht persistiert)
    user_id       Fremdschluessel auf User
    amount        Betrag (positiv, z.B. 350.0)
    type          'income' oder 'expense'
    description   Bezeichnung, z.B. "Miete"
    category_id   optionaler Fremdschluessel auf Category
    interval      Wiederholungsintervall (Interval-Enum)
    next_due_date naechstes Faelligkeitsdatum
    """
    user_id: int
    amount: float
    type: str
    description: str
    interval: Interval
    next_due_date: date
    category_id: Optional[int] = None
    id: Optional[int] = None

    def __post_init__(self) -> None:
        if self.amount <= 0:
            raise ValueError(f"amount muss positiv sein, erhalten: {self.amount}")
        if self.type not in ('income', 'expense'):
            raise ValueError(f"type muss 'income' oder 'expense' sein, erhalten: {self.type!r}")
        if not isinstance(self.interval, Interval):
            self.interval = Interval(self.interval)


@dataclass
class GeneratedTransaction:
    """Eine automatisch erzeugte Transaktion aus einem Dauerauftrag.

    Entspricht dem gemeinsamen Transaction-Datenmodell:
        id, date, amount, type, description, category_id, user_id
    Zusaetzlich: recurring_id (Verweis auf den erzeugenden Dauerauftrag).
    """
    date: date
    amount: float
    type: str
    description: str
    user_id: int
    category_id: Optional[int] = None
    recurring_id: Optional[int] = None
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        """Gibt die Transaktion als dict zurueck (z.B. fuer JSON-Serialisierung)."""
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'amount': self.amount,
            'type': self.type,
            'description': self.description,
            'category_id': self.category_id,
            'user_id': self.user_id,
            'recurring_id': self.recurring_id,
        }


# ---------------------------------------------------------------------------
# KERN-Schnittstelle (ohne externe Abhaengigkeiten)
# ---------------------------------------------------------------------------
def create_recurring(
    user_id: int,
    amount: float,
    type: str,
    description: str,
    interval: str | Interval,
    next_due_date: date | str,
    category_id: Optional[int] = None,
    id: Optional[int] = None,
) -> RecurringTransaction:
    """Legt einen neuen Dauerauftrag an und gibt ihn zurueck.

    :param user_id:        ID des zugehoerigen Users
    :param amount:         Betrag (positiv)
    :param type:           'income' oder 'expense'
    :param description:    Bezeichnung des Dauerauftrags
    :param interval:       Wiederholungsintervall (Interval-Enum oder String)
    :param next_due_date:  naechstes Faelligkeitsdatum (date oder 'YYYY-MM-DD')
    :param category_id:    optionale Kategorie-ID
    :param id:             optionaler Primaerschluessel
    :return:               RecurringTransaction-Instanz
    """
    if isinstance(next_due_date, str):
        next_due_date = datetime.strptime(next_due_date, '%Y-%m-%d').date()
    return RecurringTransaction(
        id=id,
        user_id=user_id,
        amount=float(amount),
        type=type,
        description=description,
        interval=Interval(interval),
        next_due_date=next_due_date,
        category_id=category_id,
    )


def compute_next_due_date(current_due: date, interval: Interval) -> date:
    """Berechnet das naechste Faelligkeitsdatum ausgehend von `current_due`.

    :param current_due: aktuelles Faelligkeitsdatum
    :param interval:    Wiederholungsintervall
    :return:            naechstes Faelligkeitsdatum
    """
    if interval == Interval.DAILY:
        return current_due + timedelta(days=1)
    if interval == Interval.WEEKLY:
        return current_due + timedelta(weeks=1)
    if interval == Interval.MONTHLY:
        month = current_due.month + 1
        year = current_due.year + (month - 1) // 12
        month = ((month - 1) % 12) + 1
        day = min(current_due.day, _days_in_month(year, month))
        return current_due.replace(year=year, month=month, day=day)
    if interval == Interval.YEARLY:
        year = current_due.year + 1
        day = min(current_due.day, _days_in_month(year, current_due.month))
        return current_due.replace(year=year, day=day)
    raise ValueError(f"Unbekanntes Interval: {interval!r}")


def generate_due_transactions(
    recurring: RecurringTransaction,
    today: Optional[date] = None,
) -> List[GeneratedTransaction]:
    """Erzeugt alle faelligen Transaktionen fuer einen Dauerauftrag.

    Ein Dauerauftrag gilt als faellig, wenn `next_due_date` <= `today`.
    Es werden alle uebersprungenen Intervalle aufgeholt (Catch-up).

    :param recurring: der Dauerauftrag
    :param today:     Referenzdatum (Standard: heutiges Datum)
    :return:          Liste erzeugter Transaktionen (kann leer sein)
    """
    if today is None:
        today = date.today()

    generated: List[GeneratedTransaction] = []
    due = recurring.next_due_date

    while due <= today:
        generated.append(GeneratedTransaction(
            date=due,
            amount=recurring.amount,
            type=recurring.type,
            description=recurring.description,
            category_id=recurring.category_id,
            user_id=recurring.user_id,
            recurring_id=recurring.id,
        ))
        due = compute_next_due_date(due, recurring.interval)

    return generated


def advance_recurring(
    recurring: RecurringTransaction,
    today: Optional[date] = None,
) -> RecurringTransaction:
    """Rueckt `next_due_date` des Dauerauftrags auf das naechste zukuenftige
    Faelligkeitsdatum vor (nach `today`).

    :param recurring: der Dauerauftrag (wird NICHT veraendert)
    :param today:     Referenzdatum (Standard: heutiges Datum)
    :return:          neue RecurringTransaction-Instanz mit aktualisiertem
                      next_due_date
    """
    if today is None:
        today = date.today()

    due = recurring.next_due_date
    while due <= today:
        due = compute_next_due_date(due, recurring.interval)

    return replace(recurring, next_due_date=due)


def process_all_due(
    recurrings: Iterable[RecurringTransaction],
    today: Optional[date] = None,
) -> Tuple[List[GeneratedTransaction], List[RecurringTransaction]]:
    """Verarbeitet alle Dauerauftraege: erzeugt faellige Transaktionen und
    aktualisiert die Dauerauftraege.

    Dies ist die zentrale, autonome Schnittstelle des Moduls.

    :param recurrings: Iterable von Dauerauftraegen
    :param today:      Referenzdatum (Standard: heutiges Datum)
    :return:           Tupel (erzeugte_transaktionen, aktualisierte_dauerauftraege)
                       Nur Dauerauftraege mit mindestens einer faelligen
                       Transaktion werden in der zweiten Liste zurueckgegeben.
    """
    if today is None:
        today = date.today()

    all_generated: List[GeneratedTransaction] = []
    updated_recurrings: List[RecurringTransaction] = []

    for rec in recurrings:
        transactions = generate_due_transactions(rec, today)
        if transactions:
            all_generated.extend(transactions)
            updated_recurrings.append(advance_recurring(rec, today))

    return all_generated, updated_recurrings


def recurring_to_dict(recurring: RecurringTransaction) -> Dict[str, Any]:
    """Serialisiert einen Dauerauftrag als dict (z.B. fuer JSON-Antworten)."""
    return {
        'id': recurring.id,
        'user_id': recurring.user_id,
        'amount': recurring.amount,
        'type': recurring.type,
        'description': recurring.description,
        'category_id': recurring.category_id,
        'interval': recurring.interval.value,
        'next_due_date': recurring.next_due_date.isoformat(),
    }


# ---------------------------------------------------------------------------
# Hilfsfunktionen (intern)
# ---------------------------------------------------------------------------
def _days_in_month(year: int, month: int) -> int:
    """Gibt die Anzahl der Tage im angegebenen Monat zurueck."""
    if month == 12:
        return (date(year + 1, 1, 1) - date(year, 12, 1)).days
    return (date(year, month + 1, 1) - date(year, month, 1)).days


# ---------------------------------------------------------------------------
# OPTIONALER Flask-Adapter
# ---------------------------------------------------------------------------
# Flask wird erst HIER importiert (lazy), damit der Kern des Moduls auch
# ohne installiertes Flask funktioniert.
# ---------------------------------------------------------------------------
def create_recurring_blueprint(
    get_recurrings_for_user: Callable[[int], List[Any]],
    save_recurring: Callable[[Any], Any],
    update_recurring: Callable[[Any], Any],
    delete_recurring: Callable[[int], None],
    save_transaction: Callable[[GeneratedTransaction], Any],
    url_prefix: str = '/recurring',
) -> "flask.Blueprint":
    """Erstellt einen Flask-Blueprint mit CRUD-Routen fuer Dauerauftraege.

    Benoetigt Flask und flask-login.

    Routen
    ------
    GET    /recurring/              Liste aller Dauerauftraege des Users
    POST   /recurring/              Neuen Dauerauftrag anlegen
    GET    /recurring/<id>          Einzelnen Dauerauftrag abrufen
    PUT    /recurring/<id>          Dauerauftrag aktualisieren
    DELETE /recurring/<id>          Dauerauftrag loeschen
    POST   /recurring/process       Faellige Transaktionen erzeugen (Trigger)

    :param get_recurrings_for_user: fn(user_id) -> List[RecurringTransaction]
    :param save_recurring:          fn(RecurringTransaction) -> gespeichert
    :param update_recurring:        fn(RecurringTransaction) -> aktualisiert
    :param delete_recurring:        fn(id) -> None
    :param save_transaction:        fn(GeneratedTransaction) -> gespeichert
    :param url_prefix:              URL-Prefix (Standard: '/recurring')
    :return:                        Flask-Blueprint
    """
    from flask import Blueprint, jsonify, request  # lazy import
    from flask_login import current_user, login_required  # lazy import

    bp = Blueprint('recurring_transaction', __name__, url_prefix=url_prefix)

    # ------------------------------------------------------------------
    # GET /recurring/  – alle Dauerauftraege des aktuellen Users
    # ------------------------------------------------------------------
    @bp.route('/', methods=['GET'])
    @login_required
    def list_recurrings():
        recs = get_recurrings_for_user(current_user.id)
        return jsonify([recurring_to_dict(r) for r in recs]), 200

    # ------------------------------------------------------------------
    # POST /recurring/  – neuen Dauerauftrag anlegen
    # ------------------------------------------------------------------
    @bp.route('/', methods=['POST'])
    @login_required
    def create_recurring_route():
        data = request.get_json(force=True) or {}
        required = ('amount', 'type', 'description', 'interval', 'next_due_date')
        missing = [f for f in required if f not in data]
        if missing:
            return jsonify({'error': f"Fehlende Felder: {', '.join(missing)}"}), 400

        try:
            rec = create_recurring(
                user_id=current_user.id,
                amount=data['amount'],
                type=data['type'],
                description=data['description'],
                interval=data['interval'],
                next_due_date=data['next_due_date'],
                category_id=data.get('category_id'),
            )
        except (ValueError, KeyError) as exc:
            return jsonify({'error': str(exc)}), 400

        saved = save_recurring(rec)
        return jsonify(recurring_to_dict(saved)), 201

    # ------------------------------------------------------------------
    # GET /recurring/<id>  – einzelnen Dauerauftrag abrufen
    # ------------------------------------------------------------------
    @bp.route('/<int:recurring_id>', methods=['GET'])
    @login_required
    def get_recurring(recurring_id: int):
        recs = get_recurrings_for_user(current_user.id)
        rec = next((r for r in recs if r.id == recurring_id), None)
        if rec is None:
            return jsonify({'error': 'Dauerauftrag nicht gefunden'}), 404
        return jsonify(recurring_to_dict(rec)), 200

    # ------------------------------------------------------------------
    # PUT /recurring/<id>  – Dauerauftrag aktualisieren
    # ------------------------------------------------------------------
    @bp.route('/<int:recurring_id>', methods=['PUT'])
    @login_required
    def update_recurring_route(recurring_id: int):
        recs = get_recurrings_for_user(current_user.id)
        rec = next((r for r in recs if r.id == recurring_id), None)
        if rec is None:
            return jsonify({'error': 'Dauerauftrag nicht gefunden'}), 404

        data = request.get_json(force=True) or {}
        try:
            updated = replace(
                rec,
                amount=float(data.get('amount', rec.amount)),
                type=data.get('type', rec.type),
                description=data.get('description', rec.description),
                interval=Interval(data.get('interval', rec.interval.value)),
                next_due_date=(
                    datetime.strptime(data['next_due_date'], '%Y-%m-%d').date()
                    if 'next_due_date' in data else rec.next_due_date
                ),
                category_id=data.get('category_id', rec.category_id),
            )
            updated.__post_init__()
        except (ValueError, KeyError) as exc:
            return jsonify({'error': str(exc)}), 400

        saved = update_recurring(updated)
        return jsonify(recurring_to_dict(saved)), 200

    # ------------------------------------------------------------------
    # DELETE /recurring/<id>  – Dauerauftrag loeschen
    # ------------------------------------------------------------------
    @bp.route('/<int:recurring_id>', methods=['DELETE'])
    @login_required
    def delete_recurring_route(recurring_id: int):
        recs = get_recurrings_for_user(current_user.id)
        rec = next((r for r in recs if r.id == recurring_id), None)
        if rec is None:
            return jsonify({'error': 'Dauerauftrag nicht gefunden'}), 404
        delete_recurring(recurring_id)
        return jsonify({'message': 'Dauerauftrag geloescht'}), 200

    # ------------------------------------------------------------------
    # POST /recurring/process  – faellige Transaktionen erzeugen
    # ------------------------------------------------------------------
    @bp.route('/process', methods=['POST'])
    @login_required
    def process_due():
        recs = get_recurrings_for_user(current_user.id)
        today = date.today()
        generated, updated = process_all_due(recs, today)

        saved_transactions = [save_transaction(t) for t in generated]
        for u in updated:
            update_recurring(u)

        return jsonify({
            'generated': [t.to_dict() for t in generated],
            'updated_recurrings': [recurring_to_dict(u) for u in updated],
        }), 200

    return bp


def init_recurring(
    app: Any,
    recurring_model: Any,
    transaction_model: Any,
    db: Any,
    url_prefix: str = '',
) -> "flask.Blueprint":
    """Bequeme Ein-Zeilen-Integration fuer eine Flask + SQLAlchemy-App.

    Benoetigt Flask, flask-login und SQLAlchemy-Modelle. Diese Funktion
    ist NUR eine Komfort-Hilfe – wer das Modul anderswo nutzt, verwendet
    die Kern-Schnittstelle direkt.

    Erwartet, dass `recurring_model` folgende Spalten hat:
        id, user_id, amount, type, description, category_id,
        interval (String), next_due_date (Date)

    :param app:               Flask-App-Instanz
    :param recurring_model:   SQLAlchemy-Modell fuer RecurringTransaction
    :param transaction_model: SQLAlchemy-Modell fuer Transaction
    :param db:                SQLAlchemy-db-Instanz (fuer db.session)
    :param url_prefix:        optionaler URL-Prefix
    :return:                  der registrierte Blueprint
    """

    def _orm_to_dataclass(orm_obj: Any) -> RecurringTransaction:
        return RecurringTransaction(
            id=orm_obj.id,
            user_id=orm_obj.user_id,
            amount=float(orm_obj.amount),
            type=orm_obj.type,
            description=orm_obj.description,
            interval=Interval(orm_obj.interval),
            next_due_date=(
                orm_obj.next_due_date
                if isinstance(orm_obj.next_due_date, date)
                else datetime.strptime(str(orm_obj.next_due_date), '%Y-%m-%d').date()
            ),
            category_id=orm_obj.category_id,
        )

    def get_recurrings_for_user(user_id: int) -> List[RecurringTransaction]:
        rows = recurring_model.query.filter_by(user_id=user_id).all()
        return [_orm_to_dataclass(r) for r in rows]

    def save_recurring(rec: RecurringTransaction) -> RecurringTransaction:
        orm_obj = recurring_model(
            user_id=rec.user_id,
            amount=rec.amount,
            type=rec.type,
            description=rec.description,
            category_id=rec.category_id,
            interval=rec.interval.value,
            next_due_date=rec.next_due_date,
        )
        db.session.add(orm_obj)
        db.session.commit()
        return _orm_to_dataclass(orm_obj)

    def update_recurring(rec: RecurringTransaction) -> RecurringTransaction:
        orm_obj = recurring_model.query.get(rec.id)
        if orm_obj is None:
            raise ValueError(f"Dauerauftrag mit id={rec.id} nicht gefunden")
        orm_obj.amount = rec.amount
        orm_obj.type = rec.type
        orm_obj.description = rec.description
        orm_obj.category_id = rec.category_id
        orm_obj.interval = rec.interval.value
        orm_obj.next_due_date = rec.next_due_date
        db.session.commit()
        return _orm_to_dataclass(orm_obj)

    def delete_recurring(recurring_id: int) -> None:
        orm_obj = recurring_model.query.get(recurring_id)
        if orm_obj:
            db.session.delete(orm_obj)
            db.session.commit()

    def save_transaction(t: GeneratedTransaction) -> GeneratedTransaction:
        orm_obj = transaction_model(
            date=t.date,
            amount=t.amount,
            type=t.type,
            description=t.description,
            category_id=t.category_id,
            user_id=t.user_id,
        )
        db.session.add(orm_obj)
        db.session.commit()
        return GeneratedTransaction(
            id=orm_obj.id,
            date=orm_obj.date,
            amount=float(orm_obj.amount),
            type=orm_obj.type,
            description=orm_obj.description,
            category_id=orm_obj.category_id,
            user_id=orm_obj.user_id,
            recurring_id=t.recurring_id,
        )

    bp = create_recurring_blueprint(
        get_recurrings_for_user=get_recurrings_for_user,
        save_recurring=save_recurring,
        update_recurring=update_recurring,
        delete_recurring=delete_recurring,
        save_transaction=save_transaction,
    )
    app.register_blueprint(bp, url_prefix=url_prefix)
    return bp
