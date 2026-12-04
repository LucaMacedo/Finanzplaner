# Verwendete Prompts – Modul CSV-Export

Dokumentation der Prompts, die zur Erstellung des `csv_export`-Moduls
genutzt wurden, mit jeweils einer sehr kurzen Zusammenfassung des Outputs.

---

## Prompt 1 – Modul erstellen

> "Ändere nichts in diesem Projekt, sondern in `schnittstellen_module_finanzplaner`
> einen neuen Ordner `csv_export` machen. In diesem Ordner das CSV-Export-Modul
> entwickeln, passend zu meinem Projekt, sodass es klappt. Dann eine README.md
> erstellen, die das Modul beschreibt und auch beschreibt, WIE man die
> Schnittstellen in Projekten implementiert und was sie machen. Nur Export,
> kein Import."

**Output (kurz):** Ordner `csv_export/` mit `csv_export.py` (Export-Logik +
Flask-Blueprint), `__init__.py` (API-Export) und `README.md` angelegt. CSV mit
Spalten `date;amount;type;category;description`. Nur Export. Mit Testdaten
verifiziert.

---

## Prompt 2 – Autonomie / geringe Abhängigkeit

> "Checke das Modul. Ist es komplett autonom? Ich will es an anderen Orten /
> in anderen Projekten nutzen. Möglichst geringe Abhängigkeit. Schreib die
> README so um, dass sie unabhängig vom anderen Projekt ist. Es soll eine
> autonome Schnittstelle sein: Input → Output."

**Output (kurz):** Harte Flask-Importe entfernt → Flask nur noch als optionaler
Lazy-Adapter. Kern (`transactions_to_csv`, `write_csv_file`) nutzt nur die
Standardbibliothek und akzeptiert dicts **oder** Objekte als Input. README
projektunabhängig neu geschrieben (Input → Output). Autonomie ohne Flask getestet.

---

## Prompt 3 – Optimierung (README + Code)

> "Optimiere das Modul. README: Python-Version (3.6+) ergänzen, Abschnitt
> 'Sonderfälle & Grenzen' (leere Liste, ungültiger amount → ValueError,
> Quoting bei `;`, kein Streaming), statuslos/thread-safe erwähnen,
> Rückgabetypen vereinheitlichen, TOC-Anker prüfen. Code: doppelten
> Charset-Header beheben, literales BOM durch `'﻿'` ersetzen, Type Hints
> ergänzen. API kompatibel lassen, danach testen."

**Output (kurz):** Charset-Header korrigiert (`mimetype='text/csv'`), BOM als
`'﻿'`, Type Hints an allen öffentlichen Funktionen (Flask-Typen via
`TYPE_CHECKING`, keine Laufzeit-Abhängigkeit). README um Python-Version,
Statuslosigkeit/Thread-Safety und Abschnitt „Sonderfaelle und Grenzen"
erweitert, TOC angepasst und Anker geprüft. API unverändert; alle Tests bestanden.
