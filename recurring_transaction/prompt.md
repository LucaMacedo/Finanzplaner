# Verwendete Prompts - Modul Wiederkehrende Buchungen (Daueraufträge)

Dokumentation der Prompts, die zur Erstellung des recurring transaction Moduls
genutzt wurden, mit jeweils einer sehr kurzen Zusammenfassung des Outputs.

---

## Prompt 1

> "Bitte erstelle im Branch feature/recurring-transactions ein Schnittstellenmodul für unsere Webanwendung „Finanzplaner für Studenten“.
> Dieses Modul soll als externes, eigenständiges Modul umgesetzt werden, das über eine Schnittstelle in den Finanzplaner eingebunden werden kann.
> Lege dazu einen separaten Ordner "recurring-transaction" an. Die generierten Codes zu diesem Feature kannst du in dem neuen Ordner ablegen.

> Das Modul "Wiederkehrende Buchungen (/recurring)" sollst du hierfür bitte entwickeln. So funktioniert es:
> User legt Daueraufträge an (z.B. "Miete 350€ jeden 1. des Monats"). Das Modul erzeugt automatisch Transaktionen. Eigene Tabelle RecurringTransaction mit Betrag, Typ, Intervall, nächstem Fälligkeitsdatum wird erstellt.

> Folgende Vorgaben bestehen zur Umsetzung. Es gibt eine gemeinsame Basis, welches für alle Module gilt:

> Datenmodell Basis-Klassen:

>  User hat die Eigenschaften id, username, password_hash. Ein User kann sich registrieren, einloggen und ausloggen.

> Category hat die Eigenschaften id, name. Kategorien sind global und können angelegt und gelöscht werden.

> Transaction hat die Eigenschaften id, date, amount, type (income/expense), description, category_id, user_id. Eine Transaktion gehört immer zu einem User.

> Budget hat die Eigenschaften id, user_id, category_id (optional), month (Format YYYY-MM), amount. Ein Budget gehört immer zu einem User und kann entweder einem Gesamtbudget (ohne Kategorie) oder einer spezifischen Kategorie zugeordnet sein.

> Formuliere mir danach eine gute Commitnachricht. Ich will es erst lesen und gegebenenfalls anpassen."

**Output kurz:** Wollte den Branch feature/recurring-transactions neu anlegen, obwohl ich den Branch bereits schon angelegt hatte und mich im Branch befand.

---

## Prompt 2

> "Du bist bereits auf dem Branch feature/recurring-transactions. Erstelle jetzt den Ordner und alle Dateien."

**Output kurz:** Ordner `recurring-transaction` angelegt mit den Dateien `recurring_transaction.py` (Wiederkehrende Buchungen-Logik und Flask-Blueprint) und `__init__.py` (API-Export) und `README.md` (Modulbeschreibung) generiert. Commitnachricht-Vorschlag gegeben.

---

## Prompt 3

> "Ändere den Anfang der Commitnachricht auf feat(recurring-transaction):
> Sag noch das der Branch extra für das Feature angelegt wurde.
> Mach es kürzer. Dann commite und pushe es."

**Output kurz:** Commitnachricht angepasst, anschließend Commit ausgeführt und gepusht.
