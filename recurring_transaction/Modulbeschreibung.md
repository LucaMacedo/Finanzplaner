# recurring_transaction – Modul für wiederkehrende Buchungen

Dieses Modul implementiert die Schnittstelle `/recurring` des Finanzplaners.  
User können Daueraufträge anlegen (z. B. „Miete 350 € jeden 1. des Monats").  
Das Modul erzeugt automatisch die fälligen Transaktionen und rückt das  
nächste Fälligkeitsdatum vor.

---

## Datenmodell

### RecurringTransaction (eigene Tabelle)

| Feld            | Typ            | Beschreibung                               |
|-----------------|----------------|--------------------------------------------|
| `id`            | int \| None    | Primärschlüssel                            |
| `user_id`       | int            | Fremdschlüssel auf User                    |
| `amount`        | float          | Betrag (positiv)                           |
| `type`          | str            | `'income'` oder `'expense'`                |
| `description`   | str            | Bezeichnung, z. B. „Miete"                 |
| `category_id`   | int \| None    | Optionaler Fremdschlüssel auf Category     |
| `interval`      | Interval-Enum  | `daily`, `weekly`, `monthly`, `yearly`     |
| `next_due_date` | date           | Nächstes Fälligkeitsdatum                  |

### GeneratedTransaction

Entspricht dem gemeinsamen `Transaction`-Datenmodell mit dem zusätzlichen
Feld `recurring_id` (Verweis auf den erzeugenden Dauerauftrag).

### Gemeinsame Basismodelle (nur Referenz)

| Modell        | Felder                                                              |
|---------------|---------------------------------------------------------------------|
| `User`        | `id`, `username`, `password_hash`                                   |
| `Category`    | `id`, `name`                                                        |
| `Transaction` | `id`, `date`, `amount`, `type`, `description`, `category_id`, `user_id` |
| `Budget`      | `id`, `user_id`, `category_id`, `month` (YYYY-MM), `amount`        |

---

## Schnittstellen-Ebenen

### 1. Kern (keine externen Abhängigkeiten)

```python
from recurring_transaction import create_recurring, process_all_due

# Dauerauftrag anlegen
rec = create_recurring(
    user_id=1,
    amount=350.0,
    type='expense',
    description='Miete',
    interval='monthly',       # oder Interval.MONTHLY
    next_due_date='2025-01-01',
)

# Alle fälligen Transaktionen erzeugen
generated, updated_recs = process_all_due([rec])
# generated  -> Liste von GeneratedTransaction
# updated_recs -> Liste der Daueraufträge mit aktualisiertem next_due_date
```

Weitere Kern-Funktionen:

| Funktion                          | Rückgabe                        | Beschreibung                                      |
|-----------------------------------|---------------------------------|---------------------------------------------------|
| `create_recurring(...)`           | `RecurringTransaction`          | Neuen Dauerauftrag erstellen                      |
| `compute_next_due_date(due, ivl)` | `date`                          | Nächstes Fälligkeitsdatum berechnen               |
| `generate_due_transactions(rec)`  | `List[GeneratedTransaction]`    | Alle fälligen Transaktionen für einen Auftrag     |
| `advance_recurring(rec)`          | `RecurringTransaction`          | `next_due_date` auf nächsten Termin vorziehen     |
| `process_all_due(recs)`           | `Tuple[List[...], List[...]]`   | Alle Aufträge auf einmal verarbeiten              |
| `recurring_to_dict(rec)`          | `dict`                          | Dauerauftrag als dict serialisieren               |

---

### 2. Optionaler Flask-Adapter

```python
from recurring_transaction import init_recurring

init_recurring(app, RecurringTransactionModel, TransactionModel, db)
# Registriert alle Routen unter /recurring
```

#### Routen

| Methode  | Route                  | Beschreibung                                        |
|----------|------------------------|-----------------------------------------------------|
| `GET`    | `/recurring/`          | Alle Daueraufträge des eingeloggten Users           |
| `POST`   | `/recurring/`          | Neuen Dauerauftrag anlegen                          |
| `GET`    | `/recurring/<id>`      | Einzelnen Dauerauftrag abrufen                      |
| `PUT`    | `/recurring/<id>`      | Dauerauftrag aktualisieren                          |
| `DELETE` | `/recurring/<id>`      | Dauerauftrag löschen                                |
| `POST`   | `/recurring/process`   | Fällige Transaktionen erzeugen (manueller Trigger)  |

Alle Routen erfordern einen eingeloggten User (`flask-login`).

#### POST `/recurring/` – Request-Body (JSON)

```json
{
  "amount": 350.0,
  "type": "expense",
  "description": "Miete",
  "interval": "monthly",
  "next_due_date": "2025-01-01",
  "category_id": 3
}
```

#### POST `/recurring/process` – Response-Body (JSON)

```json
{
  "generated": [
    {
      "id": null,
      "date": "2025-01-01",
      "amount": 350.0,
      "type": "expense",
      "description": "Miete",
      "category_id": 3,
      "user_id": 1,
      "recurring_id": 7
    }
  ],
  "updated_recurrings": [
    {
      "id": 7,
      "user_id": 1,
      "amount": 350.0,
      "type": "expense",
      "description": "Miete",
      "category_id": 3,
      "interval": "monthly",
      "next_due_date": "2025-02-01"
    }
  ]
}
```

---

## Installation & Abhängigkeiten

**Kern:** keine externen Abhängigkeiten (nur Python-Standardbibliothek).

**Flask-Adapter:** benötigt `flask` und `flask-login`.

```
pip install flask flask-login
```

---

## Dateistruktur

```
recurring_transaction/
├── __init__.py               # Package-Exports
├── recurring_transaction.py  # Kern + Flask-Adapter
└── README.md                 # Diese Dokumentation
```
