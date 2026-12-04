# statistics_module – Modul für Monatsvergleich & Statistiken

Dieses Modul implementiert die Schnittstelle **`/statistics`** des Finanzplaners.
Ein User kann seine **Einnahmen und Ausgaben über mehrere Monate vergleichen**.
Das Modul berechnet den **monatlichen Trend**, **Durchschnittswerte** und ein
**Ranking der Kategorien** und liefert die Daten fertig für ein Chart.js-Diagramm.

Das Modul hat **kein eigenes Datenmodell** – es wertet die bestehenden
`Transaction`- und `Category`-Daten aus. Der Kern hängt von **keiner externen
Bibliothek** ab (nur `datetime`, `dataclasses`) und ist dadurch ohne laufende
Anwendung testbar.

---

## Schnittstellenbeschreibung (was bietet das Modul an?)

| Fähigkeit | Funktion |
|---|---|
| Monatlichen Trend berechnen (Einnahmen/Ausgaben/Saldo pro Monat) | `monthly_trend(transactions)` |
| Kategorien-Ranking (Summe, Ø pro Monat, Anteil) | `category_ranking(transactions, type='expense')` |
| Durchschnitte pro aktivem Monat | `overall_averages(transactions)` |
| Zwei Monate direkt vergleichen | `compare_months(transactions, a, b)` |
| Komplette Auswertung auf einmal | `build_statistics(transactions)` → `StatisticsResult` |
| Daten für Chart.js aufbereiten | `to_chart_data(result)` |

Bei Einbindung in Flask stehen zusätzlich folgende **Routen** bereit:

| Methode & Route | Beschreibung |
|---|---|
| `GET /statistics` | komplette Auswertung als JSON |
| `GET /statistics/chart` | aufbereitete Chart.js-Daten als JSON |
| `GET /statistics/compare?a=YYYY-MM&b=YYYY-MM` | Vergleich zweier Monate |

---

## Datenmodell

Das Modul definiert **nur Ergebnis-/Eingabe-Datenklassen**, keine eigene Tabelle.

### Eingabe: `StatTransaction`
| Feld | Typ | Beschreibung |
|---|---|---|
| `date` | date | Datum der Buchung |
| `amount` | float | Betrag (positiv) |
| `type` | str | `'income'` oder `'expense'` |
| `category_name` | str \| None | Kategoriename (None → „Ohne Kategorie") |
| `category_id` | int \| None | optionale Kategorie-ID |
| `user_id` | int \| None | zugehöriger User |

### Ergebnis
- **`MonthStat`** – `month` (`YYYY-MM`), `income`, `expense`, `net`
- **`CategoryStat`** – `category`, `total`, `average` (Ø pro aktivem Monat), `share` (Anteil 0..1)
- **`StatisticsResult`** – `months`, `category_ranking`, `total_income`, `total_expense`, `avg_income`, `avg_expense`, `avg_net`

### Gemeinsame Basismodelle (nur Referenz)
| Modell | Felder |
|---|---|
| `User` | `id`, `username`, `password_hash` |
| `Category` | `id`, `name` |
| `Transaction` | `id`, `date`, `amount`, `type`, `description`, `category_id`, `user_id` |
| `Budget` | `id`, `user_id`, `category_id`, `month` (YYYY-MM), `amount` |

---

## Wie greift man darauf zu?

### 1. Kern (ohne Flask – z. B. in Tests oder Skripten)

```python
from datetime import date
from statistics_module import StatTransaction, build_statistics, to_chart_data

transactions = [
    StatTransaction(date(2026, 1, 10), 1000.0, 'income', 'Gehalt'),
    StatTransaction(date(2026, 1, 2),   350.0, 'expense', 'Miete'),
    StatTransaction(date(2026, 2, 2),   350.0, 'expense', 'Miete'),
]

result = build_statistics(transactions)
print(result.avg_expense)          # Ø-Ausgaben pro Monat
print(result.category_ranking[0])  # größte Ausgabenkategorie

chart = to_chart_data(result)      # fertig für Chart.js
```

Als Eingabe werden `StatTransaction`, beliebige Objekte mit den passenden
Attributen **oder** `dict`s akzeptiert – das Modul normalisiert sie selbst.

### 2. Flask-Adapter (Anbindung an den Finanzplaner)

```python
from statistics_module import init_statistics

# app        = die bestehende Flask-App
# Transaction = das SQLAlchemy-Transaction-Modell
# db          = die SQLAlchemy-Instanz
init_statistics(app, Transaction, db)
# -> registriert /statistics, /statistics/chart, /statistics/compare
```

Standardmäßig wird der eingeloggte User über `flask_login.current_user`
ermittelt. Ein eigener Provider kann über `get_current_user_id=...` übergeben
werden. Die Datenbank-Anbindung ist über injizierte Funktionen gekapselt –
das Modul kennt **kein** konkretes ORM und bleibt austauschbar.

---

## Tests

```bash
python -m unittest discover -s statistics_module/tests -v
```

Die Tests prüfen den Kern (Trend, Ranking, Durchschnitte, Vergleich,
Chart-Aufbereitung) mit Beispieldaten – **ohne** Flask oder Datenbank.

---

## Integration in den Finanzplaner (später, Team-Schritt)

1. Ordner `statistics_module/` ins Finanzplaner-Projekt übernehmen.
2. In der App-Erstellung `init_statistics(app, Transaction, db)` aufrufen.
3. Eine HTML-Seite `statistics.html` ergänzen, die `/statistics/chart` per
   `fetch()` lädt und mit Chart.js einen Trend- und einen Kategorien-Chart
   rendert (analog zur bestehenden `reports.html`).
