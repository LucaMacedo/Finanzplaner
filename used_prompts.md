# First prompt
## LLM used: GitHub Copilot
Du bist ein erfahrener Full-Stack-Webentwickler.
Erstelle eine vollständige, lauffähige Webanwendung.

Ziel der Anwendung
Ein Budget- und Finanzplaner speziell für Studierende.

Zielgruppe
Studierende ohne tiefes Finanzwissen

Nutzung auf Laptop und Smartphone (responsive Design)

Technischer Rahmen
Programmiersprache: Python mit Flask (oder FastAPI) für das Backend

Frontend: HTML5, CSS (gern mit einfachem CSS-Framework wie Bootstrap oder Tailwind), JavaScript

Datenhaltung: einfache SQL-Datenbank (z.B. SQLite) mit ORM (z.B. SQLAlchemy)

Charts: Nutzung einer JS-Chart-Bibliothek (z.B. Chart.js)

Kernfunktionen
Einnahmen/Ausgaben erfassen

Formular mit Feldern: Datum, Betrag, Typ (Einnahme/Ausgabe), Kategorie, Beschreibung

Speicherung in der Datenbank

Liste der letzten Buchungen mit Filter nach Monat und Kategorie

Kategorien verwalten

Vordefinierte Kategorien: Miete, Essen, Transport, Freizeit, Studium (Bücher/Gebühren), Sonstiges

Möglichkeit, eigene Kategorien hinzuzufügen und zu löschen

Monatsbudget + Warnungen

Nutzer:innen können pro Kategorie und/oder insgesamt ein Monatsbudget festlegen

Berechnung der Summe der Ausgaben pro Monat

Warnung im UI, wenn:

80% des Budgets erreicht sind (gelbe Warnung)

100% des Budgets überschritten sind (rote Warnung)

Visualisierung

Monats-Übersicht mit:

Balkendiagramm oder Kreisdiagramm der Ausgaben nach Kategorien

Liniendiagramm der kumulierten Ausgaben im Verlauf des Monats

Darstellung für den aktuell gewählten Monat mit Auswahlmöglichkeit für andere Monate

Benutzeroberfläche
Startseite mit:

Kurz-Übersicht: aktuelles Monatsbudget, bisherige Ausgaben, verbleibender Betrag

Hinweis, falls Warnschwellen erreicht/überschritten sind

Navigation:

„Übersicht“ (Dashboard)

„Buchungen“ (Liste, Filter, Formular zum Hinzufügen)

„Budget“ (Einstellung der Monatsbudgets)

„Auswertung“ (Charts)

Design:

Schlicht, modern, gut lesbar

Responsive Layout für Desktop und Smartphone

Architektur & Code-Qualität
Trenne Backend-Logik, Templates und statische Dateien (CSS/JS) sauber

Verwende ein klares Routing (z.B. /, /transactions, /budget, /reports)

Implementiere einfache Fehlerbehandlung (z.B. ungültige Beträge, leere Pflichtfelder)

Schreibe den Code gut strukturiert und kommentiert, damit er für Lernende leicht nachvollziehbar ist

Persistenz & Demo-Daten
Richte die Datenbank beim ersten Start ein (Tabellen für Nutzer:innen, Buchungen, Kategorien, Budgets)

Füge einige Beispiel-Buchungen und -Budgets als Seed-Daten hinzu, damit die Anwendung direkt getestet werden kann

Sicherheit / Vereinfachungen
Für den Anfang reicht eine Demo-Version ohne Login/Registrierung (ein „Demo-User“)

Bitte den Code so schreiben, dass später Authentifizierung (z.B. mit Flask-Login) ergänzt werden kann

Ausgabeformat
Gib:

Eine kurze textuelle Übersicht über die Architektur

Den vollständigen Code:

Backend (Flask/FastAPI)

HTML-Templates

CSS (entweder eingebettet oder als separate Datei)

JavaScript-Code inkl. Chart-Initialisierung

Eine kurze Anleitung, wie man die Anwendung lokal startet (z.B. pip install ..., flask run)

# Second prompt
## LLM used: GitHub Copilot

Warum kommt es zu folgendem Fehler:
python app.py
Traceback (most recent call last):
File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\app.py", line 99, in <module>
@app.before_first_request
^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'Flask' object has no attribute 'before_first_request'. Did you mean: 'before_request'?
Ich starte im Terminal in der venv die App mit python app.py, aber es kommt dieser Fehler.

# Third prompt
## LLM used: GitHub Copilot
Es kommt immer noch zu Fehlern. Behebe folgenden Fehler:
er>             python app.py
Traceback (most recent call last):
  File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\app.py", line 287, in <module>
    setup()
    ~~~~~^^
  File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\app.py", line 100, in setup
    init_db()
    ~~~~~~~^^
  File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\app.py", line 53, in init_db
    db.create_all()
    ~~~~~~~~~~~~~^^
  File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\.venv\Lib\site-packages\flask_sqlalchemy\extension.py", line 900, in create_all
    self._call_for_binds(bind_key, "create_all")
    ~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\.venv\Lib\site-packages\flask_sqlalchemy\extension.py", line 871, in _call_for_binds
    engine = self.engines[key]
             ^^^^^^^^^^^^
  File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\.venv\Lib\site-packages\flask_sqlalchemy\extension.py", line 687, in engines
    app = current_app._get_current_object()  # type: ignore[attr-defined]
  File "C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplaner\.venv\Lib\site-packages\werkzeug\local.py", line 519, in _get_current_object
    raise RuntimeError(unbound_message) from None
RuntimeError: Working outside of application context.

This typically means that you attempted to use functionality that needed
the current application. To solve this, set up an application context
with app.app_context(). See the documentation for more information.
(.venv) PS C:\Users\lucam\OneDrive\Master\Software_Engineering\Finanzplaner\finanzplaner\finanzplan. Bitte passe den Code so an, dass er in Flask Version 3.1.3 und in SWLAlchemy in der Version 2.0.50 verwendet werden kann.

MEH:
lege UnitTests an und Fixe aktuelle Bugs/Fehler
