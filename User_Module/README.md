# Modul: User-Verwaltung

Eine autonome Schnittstelle zur Verwaltung und Authentifizierung von Benutzern.

Das Prinzip ist einfach:

```text
Benutzerdaten (Input) ──► [ user_module ] ──► User / Login-Status / Suchergebnis (Output)
```

Das Modul ist eigenständig und an kein bestimmtes Projekt gebunden. Es kann in verschiedenen Anwendungen verwendet werden, zum Beispiel in einem Finanzplaner, einem Aufgabenplaner, einem Shop-System oder einer Verwaltungssoftware.

Im Finanzplaner wird das Modul später eingebunden, um Benutzer zu registrieren, einzuloggen, auszuloggen, zu suchen und zu löschen. Andere Module können Benutzer dann über die eindeutige `user_id` referenzieren.

---

## 1. Aufgabe des Moduls

Das User-Modul ist für die Benutzerverwaltung und Authentifizierung zuständig.

Es bietet folgende Funktionen:
- Registrierung eines neuen Users
- Login eines bestehenden Users
- Logout eines eingeloggten Users
- Suche eines Users anhand der ID
- Suche eines Users anhand des Usernamens
- Löschen eines Users
- Ausgabe aller vorhandenen User

Das Modul verwaltet ausschließlich Benutzerdaten und den Login-Status.

---

## 2. Gemeinsame Basis

Für die spätere Integration in den Finanzplaner gilt folgende gemeinsame User-Struktur:

### User

Ein User hat die Eigenschaften:

- `id`
- `username`
- `password_hash`

Ein User kann sich registrieren, einloggen und ausloggen.

Diese Struktur wird von anderen Modulen über die `user_id` verwendet. Zum Beispiel können Transaktionen oder Budgets später einem bestimmten User zugeordnet werden.

---

## 3. Modulgrenze

Das User-Modul verwaltet nur Benutzer.

Das Modul verwaltet nicht:

- Kategorien
- Transaktionen
- Budgets
- Einnahmen
- Ausgaben
- Finanzberechnungen
- CSV-Import oder CSV-Export

Das Modul kennt keine konkreten Regeln des Finanzplaners. Es stellt nur eine allgemeine und eigenständige Benutzerverwaltung bereit.

Dadurch kann das Modul auch außerhalb des Finanzplaners verwendet werden.

---

## 4. Datenmodell

### User

| Feld | Typ | Pflicht | Bedeutung |
|---|---|---:|---|
| `id` | int | ja | Eindeutige ID des Users |
| `username` | String | ja | Eindeutiger Benutzername |
| `password_hash` | String | ja | Gehashtes Passwort |

Das Klartext-Passwort wird nicht dauerhaft gespeichert. Stattdessen wird nur ein Passwort-Hash gespeichert.

---

## 5. Schnittstelle im Detail

### `register_user(username, password) -> User`

Registriert einen neuen User.

**Input:**

- `username`
- `password`

**Output:**

- neuer `User`

**Regeln:**

- Der Username muss eindeutig sein.
- Das Passwort wird nicht im Klartext gespeichert.
- Es wird ein `password_hash` erzeugt.
- Der User erhält automatisch eine eindeutige `id`.

---

### `login(username, password) -> bool`

Meldet einen bestehenden User an.

**Input:**

- `username`
- `password`

**Output:**

- `true`, wenn der Login erfolgreich war
- `false`, wenn der Login nicht erfolgreich war

**Regeln:**

- Der User muss existieren.
- Das Passwort muss zum gespeicherten `password_hash` passen.

---

### `logout(user_id) -> bool`

Meldet einen eingeloggten User ab.

**Input:**

- `user_id`

**Output:**

- `true`, wenn der Logout erfolgreich war
- `false`, wenn kein eingeloggter User mit dieser ID existiert

---

### `find_user_by_id(user_id) -> User`

Sucht einen User anhand seiner ID.

**Input:**

- `user_id`

**Output:**

- gefundener `User`
- `null`, wenn kein User gefunden wurde

---

### `find_user_by_username(username) -> User`

Sucht einen User anhand seines Usernamens.

**Input:**

- `username`

**Output:**

- gefundener `User`
- `null`, wenn kein User gefunden wurde

---

### `delete_user(user_id) -> bool`

Löscht einen User anhand seiner ID.

**Input:**

- `user_id`

**Output:**

- `true`, wenn ein User gelöscht wurde
- `false`, wenn kein User mit dieser ID existiert

---

### `get_all_users() -> list`

Gibt alle vorhandenen User zurück.

**Input:**

- keiner

**Output:**

- Liste aller User

---

## 6. Zugriff auf die Schnittstelle

Andere Module greifen nicht direkt auf interne Datenstrukturen des User-Moduls zu. Der Zugriff erfolgt ausschließlich über die bereitgestellten Funktionen.

Beispiele für eine spätere Nutzung im Finanzplaner:

- Das Transaction-Modul kann über `find_user_by_id(user_id)` prüfen, ob ein User existiert.
- Das Budget-Modul kann ein Budget über `user_id` einem User zuordnen.
- Das Auswertungsmodul kann über `user_id` Daten eines bestimmten Users auswerten.

Das User-Modul selbst speichert keine Transaktionen, Budgets oder Kategorien.

---

## 7. Abhängigkeiten

Das Modul soll möglichst ohne externe Abhängigkeiten funktionieren.

Für eine einfache Umsetzung reicht eine Speicherung im Arbeitsspeicher, zum Beispiel über eine Liste oder ein Dictionary.

Eine Datenbank ist für das eigenständige Modul nicht zwingend erforderlich.

---

## 8. Sonderfälle und Grenzen

- Wird ein bereits vorhandener Username registriert, soll kein zweiter User mit demselben Namen angelegt werden.
- Wird ein nicht vorhandener User gesucht, soll `null` zurückgegeben werden.
- Wird ein nicht vorhandener User gelöscht, soll `false` zurückgegeben werden.
- Wird ein falsches Passwort beim Login eingegeben, soll der Login fehlschlagen.
- Das Modul speichert keine Klartext-Passwörter.
- Das Modul führt keine Finanzberechnungen durch.
- Das Modul verwaltet keine Daten anderer Module.

---

## 9. Beispiel-User für Tests

Das Modul soll keinen fest eingebauten Benutzer enthalten.

Für Tests darf jedoch ein Beispiel-User angelegt werden, um Registrierung, Login, Logout, Suche und Löschen zu demonstrieren.

Beispiel:

| Feld | Wert |
|---|---|
| `username` | testuser |
| `password` | test123 |
| `password_hash` | wird vom Modul erzeugt |

Der Beispiel-User dient nur zum Testen der Schnittstelle.