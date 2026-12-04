# Verwendete Prompts – Modul Statistiken (/statistics)

Dokumentation der Prompts, die zur Erstellung des Statistik-Moduls genutzt
wurden, mit jeweils einer kurzen Zusammenfassung des Outputs.

---

## Prompt 1 – Gemeinsame Basis (Kontext für alle Module)

> Gemeinsame Basis (gilt für alle Module). Datenmodell Basis-Klassen:
> `User` (id, username, password_hash), `Category` (id, name),
> `Transaction` (id, date, amount, type [income/expense], description,
> category_id, user_id), `Budget` (id, user_id, category_id, month [YYYY-MM],
> amount). Eine Transaktion gehört immer zu einem User. Jedes Modul wird als
> eigenständiges Schnittstellenmodul in einem eigenen Branch entwickelt und
> soll sich später sauber in den Finanzplaner einfügen.

**Output:** Festlegung der gemeinsamen Datenbasis, an der sich alle Module
orientieren (identisch zu den anderen Modulen des Teams).

---

## Prompt 2 – Modul-Spezifikation

> Entwickle das Modul „Monatsvergleich / Statistiken (/statistics)".
> Es vergleicht mehrere Monate miteinander – Einnahmen vs. Ausgaben als Trend,
> Durchschnittswerte und Kategorien-Ranking. Kein eigenes Datenmodell nötig,
> nur neue Routen und Charts. Verwende die bestehenden Klassen `Transaction`
> (date, amount, type, user_id) und `Category` (id, name). Die Berechnungen
> (Summen, Durchschnitte, Trends) erfolgen direkt per Datenbankabfrage.

**Output:** Kernmodul `statistics_module.py` mit Datenklassen
(`StatTransaction`, `MonthStat`, `CategoryStat`, `StatisticsResult`) und den
Funktionen `monthly_trend`, `category_ranking`, `overall_averages`,
`compare_months`, `build_statistics`, `to_chart_data`.

---

## Prompt 3 – Muster der anderen Module übernehmen

> Halte dich exakt an das Muster der anderen Module (z. B.
> recurring_transaction): framework-unabhängiger Kern ohne externe
> Abhängigkeiten (nur Standardbibliothek) plus optionaler Flask-Adapter, der
> Flask erst beim Aufruf importiert. Der Adapter soll über injizierte
> Funktionen an ein beliebiges ORM angebunden werden können.

**Output:** Flask-Adapter `create_statistics_blueprint(...)` und
`init_statistics(app, transaction_model, db)`; Routen `GET /statistics`,
`/statistics/chart`, `/statistics/compare`. Datenbank-Zugriff über injizierte
Funktionen gekapselt.

---

## Prompt 4 – Robuste Integration

> Achte darauf, dass sich das Modul perfekt in den bestehenden Finanzplaner
> einfügt: nutze den eingeloggten User über flask_login, gib bei nicht
> eingeloggten Zugriffen sauber 401 zurück statt zu crashen, und akzeptiere
> als Eingabe sowohl ORM-Objekte als auch dicts.

**Output:** Sichere User-Ermittlung (`getattr(current_user, 'id', None)`),
401-Antwort für anonyme Zugriffe, tolerante Normalisierung der Eingabedaten.

---

## Prompt 5 – Tests & Demo

> Schreibe Unit-Tests für den Kern (ohne Flask/DB) mit Beispieldaten über
> mehrere Monate sowie ein kleines Demo-Skript zum Ausprobieren.

**Output:** `tests/test_statistics.py` (14 Tests, alle grün) und `demo.py`.
Zusätzlich wurde die Integration gegen den echten Finanzplaner geprüft
(alle Routen liefern korrekte Ergebnisse).
