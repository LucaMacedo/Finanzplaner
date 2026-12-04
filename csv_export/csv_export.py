"""
CSV-Export-Modul.

Eine autonome Schnittstelle: Input (Datensaetze) -> Output (CSV).

Der Kern dieses Moduls haengt von KEINER externen Bibliothek ab – nur von
der Python-Standardbibliothek (csv, io, datetime). Dadurch laesst sich das
Modul in jedem beliebigen Projekt verwenden.

Schnittstellen-Ebenen
---------------------
1. KERN (ohne Abhaengigkeiten):
       transactions_to_csv(records)        -> str        (CSV als Text)
       write_csv_file(records, pfad)       -> str        (CSV in Datei)

2. OPTIONALER Flask-Adapter (nur falls Flask im Zielprojekt genutzt wird;
   Flask wird erst beim Aufruf importiert, nicht beim Import des Moduls):
       build_csv_response(csv_text)        -> flask.Response
       create_csv_export_blueprint(...)    -> flask.Blueprint
       init_csv_export(app, model)         -> registriert Route /export/csv

Input-Format
------------
`records` ist eine beliebige Liste/Iterable von Datensaetzen. Ein Datensatz
darf sein:
    - ein dict:    {'date': ..., 'amount': ..., 'type': ...,
                    'category': ..., 'description': ...}
    - ein Objekt:  mit den Attributen date, amount, type, category, description
                   (category ist entweder None, ein String oder ein Objekt
                    mit einem Attribut .name)

Output-Format
-------------
Ein CSV-String (bzw. eine CSV-Datei) mit den Spalten:
    date ; amount ; type ; category ; description
"""

import csv
import io
from datetime import date, datetime
from typing import (
    TYPE_CHECKING, Any, Callable, Dict, Iterable, List, Optional, Tuple, Union,
)

if TYPE_CHECKING:  # nur fuer Typpruefer, kein Import zur Laufzeit
    import flask


# --------------------------------------------------------------------------
# CSV-Format (Konfiguration)
# --------------------------------------------------------------------------
# Reihenfolge der Spalten in der exportierten CSV-Datei.
CSV_COLUMNS: List[str] = ['date', 'amount', 'type', 'category', 'description']

# Trennzeichen. Semikolon, damit Microsoft Excel (DE) die Spalten
# automatisch korrekt erkennt.
CSV_DELIMITER: str = ';'


# --------------------------------------------------------------------------
# Hilfsfunktionen zum Auslesen eines Datensatzes (dict ODER Objekt)
# --------------------------------------------------------------------------
def _get(record: Any, field: str, default: Any = None) -> Any:
    """Liest ein Feld aus einem dict oder einem Objekt."""
    if isinstance(record, dict):
        return record.get(field, default)
    return getattr(record, field, default)


def _category_name(record: Any) -> str:
    """Ermittelt den Kategorie-Namen aus einem Datensatz.

    'category' darf sein: None, ein String, oder ein Objekt mit '.name'.
    """
    category = _get(record, 'category')
    if category is None:
        return ''
    if isinstance(category, str):
        return category
    return getattr(category, 'name', '') or ''


def _format_date(value: Union[date, datetime, str, None]) -> str:
    """Formatiert ein Datum als 'YYYY-MM-DD' (date/datetime), sonst als Text."""
    if isinstance(value, (date, datetime)):
        return value.strftime('%Y-%m-%d')
    return '' if value is None else str(value)


# --------------------------------------------------------------------------
# KERN-Schnittstelle (ohne externe Abhaengigkeiten)
# --------------------------------------------------------------------------
def record_to_row(record: Any) -> Dict[str, str]:
    """Wandelt einen einzelnen Datensatz (dict ODER Objekt) in eine
    CSV-Zeile (dict mit den Spalten aus CSV_COLUMNS) um.
    """
    amount = _get(record, 'amount', 0) or 0
    return {
        'date': _format_date(_get(record, 'date', '')),
        'amount': f'{float(amount):.2f}',
        'type': _get(record, 'type', '') or '',
        'category': _category_name(record),
        'description': _get(record, 'description', '') or '',
    }


def transactions_to_csv(records: Iterable[Any], delimiter: str = CSV_DELIMITER) -> str:
    """INPUT -> OUTPUT: erzeugt aus Datensaetzen einen CSV-String.

    Dies ist die zentrale, autonome Schnittstelle des Moduls.

    :param records:   Iterable von Datensaetzen (dict oder Objekt)
    :param delimiter: Spalten-Trennzeichen (Standard: Semikolon)
    :return:          CSV-Inhalt als String
    """
    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer,
        fieldnames=CSV_COLUMNS,
        delimiter=delimiter,
        extrasaction='ignore',
        lineterminator='\n',
    )
    writer.writeheader()
    for record in records:
        writer.writerow(record_to_row(record))
    return buffer.getvalue()


def write_csv_file(records: Iterable[Any], path: str,
                   delimiter: str = CSV_DELIMITER, with_bom: bool = True) -> str:
    """Schreibt die Datensaetze als CSV-Datei auf die Festplatte.

    :param records:   Iterable von Datensaetzen (dict oder Objekt)
    :param path:      Zielpfad der CSV-Datei
    :param delimiter: Spalten-Trennzeichen
    :param with_bom:  UTF-8-BOM voranstellen (fuer korrekte Umlaute in Excel)
    :return:          der geschriebene Pfad
    """
    csv_text = transactions_to_csv(records, delimiter=delimiter)
    encoding = 'utf-8-sig' if with_bom else 'utf-8'
    with open(path, 'w', encoding=encoding, newline='') as f:
        f.write(csv_text)
    return path


# --------------------------------------------------------------------------
# OPTIONALER Flask-Adapter
# --------------------------------------------------------------------------
# Flask wird erst HIER importiert (lazy), damit der Kern des Moduls auch
# ohne installiertes Flask funktioniert.
# --------------------------------------------------------------------------
def build_csv_response(csv_text: str, filename: Optional[str] = None) -> "flask.Response":
    """Verpackt einen CSV-String in eine herunterladbare Flask-Response.

    Benoetigt Flask. Ein BOM wird vorangestellt, damit Excel Umlaute
    (UTF-8) korrekt darstellt.
    """
    from flask import Response  # lazy import

    if filename is None:
        filename = f'export_{datetime.now():%Y%m%d}.csv'

    body = '\ufeff' + csv_text
    return Response(
        body,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'},
    )


def create_csv_export_blueprint(get_records: Callable[[], Iterable[Any]],
                                route: str = '/export/csv',
                                endpoint: str = 'export_csv',
                                login_required: bool = True) -> "flask.Blueprint":
    """Erstellt einen Flask-Blueprint mit einer Export-Route.

    Benoetigt Flask (und flask-login, falls login_required=True).

    :param get_records:    Funktion ohne Argumente, die die zu exportierenden
                           Datensaetze zurueckgibt: get_records() -> list
    :param route:          URL-Pfad der Export-Route
    :param endpoint:       Name des Endpunkts (fuer url_for)
    :param login_required: True -> Route nur fuer angemeldete Benutzer
    :return:               Flask-Blueprint (per app.register_blueprint einbinden)
    """
    from flask import Blueprint  # lazy import

    bp = Blueprint('csv_export', __name__)

    def view():
        records = get_records()
        return build_csv_response(transactions_to_csv(records))

    if login_required:
        from flask_login import login_required as _login_required  # lazy
        view = _login_required(view)

    bp.add_url_rule(route, endpoint=endpoint, view_func=view)
    return bp


def init_csv_export(app: Any, transaction_model: Any, url_prefix: str = '',
                    only_current_user: bool = True) -> "flask.Blueprint":
    """Bequeme Ein-Zeilen-Integration fuer eine Flask + SQLAlchemy-App.

    Benoetigt Flask, flask-login und ein SQLAlchemy-Modell. Diese Funktion
    ist NUR eine Komfort-Hilfe – wer das Modul anderswo nutzt, verwendet die
    Kern-Schnittstelle `transactions_to_csv(...)` direkt.

    :param app:               Flask-App-Instanz
    :param transaction_model: SQLAlchemy-Modell der Transaktionen
    :param url_prefix:        optionaler URL-Prefix
    :param only_current_user: True -> nur Datensaetze des angemeldeten Users;
                              filtert optional per ?month=YYYY-MM
    :return:                  der registrierte Blueprint
    """
    from flask import request           # lazy import
    from flask_login import current_user  # lazy import

    def get_records():
        query = transaction_model.query
        if only_current_user:
            query = query.filter_by(user_id=current_user.id)

        month = request.args.get('month')
        if month:
            try:
                start, end = _month_bounds(month)
                query = query.filter(
                    transaction_model.date >= start,
                    transaction_model.date < end,
                )
            except ValueError:
                pass  # ungueltiges Monatsformat -> Filter ignorieren

        return query.order_by(transaction_model.date.desc()).all()

    bp = create_csv_export_blueprint(get_records)
    app.register_blueprint(bp, url_prefix=url_prefix)
    return bp


def _month_bounds(month: str) -> Tuple[date, date]:
    """Gibt (Monatsanfang, Monatsanfang Folgemonat) fuer 'YYYY-MM' zurueck."""
    start = datetime.strptime(month + '-01', '%Y-%m-%d').date()
    if start.month == 12:
        end = start.replace(year=start.year + 1, month=1, day=1)
    else:
        end = start.replace(month=start.month + 1, day=1)
    return start, end
