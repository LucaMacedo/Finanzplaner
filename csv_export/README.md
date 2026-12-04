# Modul: CSV-Export

Eine **autonome Schnittstelle** zum Exportieren von Datensaetzen als CSV-Datei.

Das Prinzip ist denkbar einfach:

```
Datensaetze (Input)  ──►  [ csv_export ]  ──►  CSV-Text / CSV-Datei (Output)
```

Das Modul ist **eigenstaendig** und an **kein bestimmtes Projekt gebunden**.
Der Kern hat **keine externen Abhaengigkeiten** – er benoetigt ausschliesslich
die Python-Standardbibliothek. Es muss also nichts installiert werden.


---

## Inhaltsverzeichnis

1. [Schnellstart](#1-schnellstart)
2. [Dateien im Modul](#2-dateien-im-modul)
3. [Input-Format](#3-input-format)
4. [Output-Format (CSV)](#4-output-format-csv)
5. [Die Schnittstelle im Detail](#5-die-schnittstelle-im-detail)
6. [Abhaengigkeiten](#6-abhaengigkeiten)
7. [Sonderfaelle und Grenzen](#7-sonderfaelle-und-grenzen)
8. [Optionaler Flask-Adapter](#8-optionaler-flask-adapter)
9. [Test](#9-test)

---

## 1. Schnellstart

```python
from csv_export import transactions_to_csv

records = [
    {'date': '2026-06-30', 'amount': 25.5,  'type': 'expense',
     'category': 'Essen', 'description': 'Pasta'},
    {'date': '2026-06-10', 'amount': 450,   'type': 'income',
     'category': None,    'description': 'Gehalt'},
]

csv_text = transactions_to_csv(records)   # -> fertiger CSV-String
print(csv_text)
```

Oder direkt in eine Datei schreiben:

```python
from csv_export import write_csv_file

write_csv_file(records, 'export.csv')     # schreibt export.csv (UTF-8 + BOM)
```

Das ist die komplette Schnittstelle: **Datensaetze rein, CSV raus.**

---

## 2. Dateien im Modul

| Datei            | Zweck                                                                    |
|------------------|--------------------------------------------------------------------------|
| `csv_export.py`  | Die gesamte Logik (Kern-Schnittstelle + optionaler Flask-Adapter).       |
| `__init__.py`    | Macht den Ordner zu einem Python-Paket und exportiert die API.           |
| `README.md`      | Diese Dokumentation.                                                      |

Den Ordner `csv_export/` einfach dorthin kopieren, wo Python ihn findet
(z. B. neben das eigene Skript), und importieren – fertig.

---

## 3. Input-Format

Der Input ist eine beliebige Liste/Iterable von **Datensaetzen**. Ein
Datensatz darf entweder ein `dict` **oder** ein beliebiges Objekt sein –
das Modul kommt mit beidem zurecht.

Erwartete Felder pro Datensatz:

| Feld          | Typ                                   | Pflicht | Bedeutung                          |
|---------------|---------------------------------------|---------|------------------------------------|
| `date`        | `date`/`datetime` oder String         | ja      | Datum der Buchung                  |
| `amount`      | Zahl (int/float)                      | ja      | Betrag                             |
| `type`        | String (`income` / `expense`)         | ja      | Art der Buchung                    |
| `category`    | `None`, String, oder Objekt mit `.name` | nein  | Kategorie (leer, falls `None`)     |
| `description` | String                                | nein    | Freitext                           |

Beispiel als **dict**:

```python
{'date': '2026-06-30', 'amount': 25.5, 'type': 'expense',
 'category': 'Essen', 'description': 'Pasta'}
```

Beispiel als **Objekt** (z. B. ein ORM-Modell):

```python
record.date         # date(2026, 6, 30)
record.amount       # 25.5
record.type         # 'expense'
record.category     # Objekt mit .name == 'Essen'  (oder None, oder 'Essen')
record.description  # 'Pasta'
```

Fehlende optionale Felder werden zu leeren Spalten – das Modul wirft dabei
keinen Fehler.

---

## 4. Output-Format (CSV)

Der Output verwendet **Semikolon (`;`)** als Trennzeichen (damit Excel in der
deutschen Version die Spalten automatisch korrekt erkennt) und ist UTF-8
kodiert (beim Schreiben in eine Datei mit BOM, damit Umlaute in Excel korrekt
dargestellt werden).

**Spalten (in dieser Reihenfolge):**

| Spalte        | Format                          | Beispiel     |
|---------------|---------------------------------|--------------|
| `date`        | `YYYY-MM-DD`                    | `2026-06-30` |
| `amount`      | Zahl mit zwei Nachkommastellen  | `25.50`      |
| `type`        | `income` / `expense`            | `expense`    |
| `category`    | Name (leer, falls keine)        | `Essen`      |
| `description` | Freitext (kann leer sein)       | `Pasta`      |

**Beispiel-Ausgabe:**

```csv
date;amount;type;category;description
2026-06-30;25.50;expense;Essen;Pasta
2026-06-10;450.00;income;;Gehalt
2026-06-02;350.00;expense;Miete;
```

Das Trennzeichen ist konfigurierbar, z. B. Komma:
`transactions_to_csv(records, delimiter=',')`.

---

## 5. Die Schnittstelle im Detail

### `transactions_to_csv(records, delimiter=';') -> str`

Die zentrale, autonome Schnittstelle. **Input:** Datensaetze.
**Output:** CSV als String. Keine externen Abhaengigkeiten.

```python
csv_text = transactions_to_csv(records)
```

### `write_csv_file(records, path, delimiter=';', with_bom=True) -> str`

Wie oben, schreibt das Ergebnis aber direkt in eine Datei.
**Rueckgabe:** der geschriebene Pfad.

```python
write_csv_file(records, 'export.csv')
```

### `record_to_row(record) -> Dict[str, str]`

Wandelt einen **einzelnen** Datensatz in eine CSV-Zeile (`dict` mit den
Spalten aus `CSV_COLUMNS`) um. Nuetzlich, wenn man die Zeilen selbst
weiterverarbeiten moechte.

---

## 6. Abhaengigkeiten

| Schnittstelle                | Benoetigt                                  |
|------------------------------|--------------------------------------------|
| `transactions_to_csv`        | nichts (nur Standardbibliothek)            |
| `write_csv_file`             | nichts (nur Standardbibliothek)            |
| `record_to_row`              | nichts (nur Standardbibliothek)            |
| Flask-Adapter (Abschnitt 7)  | nur dann `Flask` / `flask-login`           |

Wichtig: Flask wird **erst beim Aufruf** der Adapter-Funktionen importiert
(lazy import). Wer nur die Kern-Schnittstelle nutzt, braucht Flask **nicht**
installiert zu haben – `import csv_export` funktioniert auch ohne Flask.

**Python-Version:** mindestens **Python 3.6+** (wegen der verwendeten
f-strings). Es werden keine darueber hinausgehenden Sprachfeatures benoetigt.

**Statuslos & thread-safe:** Die Kern-Schnittstelle haelt keinen globalen
Zustand – jeder Aufruf von `transactions_to_csv` / `write_csv_file` /
`record_to_row` arbeitet nur mit seinen Argumenten und einem lokalen Puffer.
Die Funktionen koennen daher gefahrlos aus mehreren Threads parallel
aufgerufen werden.

---

## 7. Sonderfaelle und Grenzen

- **Leere Eingabe:** Wird eine leere Liste uebergeben, enthaelt die Ausgabe
  ausschliesslich die Kopfzeile (`date;amount;type;category;description`).
- **Ungueltiger Betrag:** `amount` wird mit `float(...)` umgewandelt. Ein nicht
  konvertierbarer Wert (z. B. der String `"25,5"` mit Komma statt Punkt) loest
  einen `ValueError` aus. Betraege muessen also als Zahl oder als Punkt-String
  (`"25.5"`) vorliegen.
- **Trennzeichen im Wert:** Enthaelt ein Feld selbst das Trennzeichen (z. B.
  `;`), Anfuehrungszeichen oder Zeilenumbrueche, wird es vom `csv`-Modul
  automatisch korrekt in Anfuehrungszeichen gesetzt (gequotet) – die
  CSV-Struktur bleibt also gueltig.
- **Speicherverbrauch (kein Streaming):** Die komplette CSV wird im Arbeits-
  speicher aufgebaut und als ein String zurueckgegeben. Fuer uebliche
  Datenmengen ist das unkritisch; bei sehr grossen Exporten (viele
  Hunderttausend Zeilen) sollte man den Speicherbedarf beruecksichtigen.

---

## 8. Optionaler Flask-Adapter

Falls das Modul in einer Flask-Anwendung als Download-Route genutzt werden
soll, gibt es zusaetzlich (rein optional) folgende Hilfen. Wer das Modul
woanders einsetzt, ignoriert diesen Abschnitt einfach.

### `build_csv_response(csv_text, filename=None) -> flask.Response`

Verpackt einen CSV-String in eine herunterladbare HTTP-Antwort.

```python
from csv_export import transactions_to_csv, build_csv_response

@app.route('/export/csv')
def export():
    return build_csv_response(transactions_to_csv(meine_records))
```

### `create_csv_export_blueprint(get_records, route='/export/csv', login_required=True) -> Blueprint`

Erzeugt einen fertigen Blueprint. `get_records()` ist eine Funktion ohne
Argumente, die die zu exportierenden Datensaetze liefert – so bleibt das
Modul **unabhaengig von der Datenquelle**.

```python
from csv_export import create_csv_export_blueprint

bp = create_csv_export_blueprint(lambda: lade_meine_records())
app.register_blueprint(bp)
```

### `init_csv_export(app, transaction_model) -> Blueprint`

Komfort-Funktion fuer eine Flask + SQLAlchemy + flask-login App. Registriert
die Route `/export/csv`, exportiert die Datensaetze des angemeldeten Benutzers
und unterstuetzt einen optionalen Monatsfilter `?month=YYYY-MM`.

```python
from csv_export import init_csv_export
init_csv_export(app, Transaction)
```

Download-Link im Template:

```html
<a href="{{ url_for('csv_export.export_csv') }}">Als CSV exportieren</a>
```

---

## 9. Test

Schneller Funktionstest der Kern-Schnittstelle (keine Installation noetig):

```bash
python -c "
from csv_export import transactions_to_csv
records = [
    {'date': '2026-06-30', 'amount': 25.5, 'type': 'expense',
     'category': 'Essen', 'description': 'Pasta'},
    {'date': '2026-06-10', 'amount': 450,  'type': 'income',
     'category': None,    'description': 'Gehalt'},
]
print(transactions_to_csv(records))
"
```

Erwartete Ausgabe:

```csv
date;amount;type;category;description
2026-06-30;25.50;expense;Essen;Pasta
2026-06-10;450.00;income;;Gehalt
```
