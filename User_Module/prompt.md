# Prompt: User-Modul

Erstelle ein eigenständiges User-Modul in Python.

Das Modul soll eine autonome Schnittstelle zur Verwaltung und Authentifizierung von Benutzern bereitstellen. Es soll nicht fest an ein bestimmtes Projekt gebunden sein und später in verschiedene Anwendungen integriert werden können, zum Beispiel in einen Finanzplaner.

## Ziel des Moduls

Das Modul soll folgende Funktionen anbieten:

- Registrierung eines neuen Users
- Login eines bestehenden Users
- Logout eines eingeloggten Users
- Suche eines Users anhand der ID
- Suche eines Users anhand des Usernamens
- Löschen eines Users
- Ausgabe aller vorhandenen User
- Bereitstellung einer einfachen Integrationsschnittstelle, damit andere Module prüfen können, ob eine User-ID existiert

## Datenmodell

Erstelle eine Klasse `User` mit folgenden Eigenschaften:

- `id`: int
- `username`: str
- `password_hash`: str

Das Klartext-Passwort darf nicht dauerhaft gespeichert werden. Stattdessen soll ein Hash des Passworts gespeichert werden.

## Schnittstelle

Erstelle eine Klasse `UserService`, die folgende Methoden anbietet:

### `register_user(username: str, password: str) -> User`

Registriert einen neuen User.

Regeln:

- Der Username muss eindeutig sein.
- Wenn der Username bereits existiert, soll kein neuer User angelegt werden.
- Das Passwort wird gehasht gespeichert.
- Der User erhält automatisch eine eindeutige ID.
- Rückgabe ist der neu erstellte User.
- Wenn der Username bereits existiert, soll `None` zurückgegeben werden.

### `login(username: str, password: str) -> bool`

Meldet einen User an.

Regeln:

- Der User muss existieren.
- Das Passwort muss zum gespeicherten Passwort-Hash passen.
- Bei erfolgreichem Login wird der User als eingeloggt markiert.
- Rückgabe ist `True`, wenn der Login erfolgreich war, sonst `False`.

### `logout(user_id: int) -> bool`

Meldet einen User ab.

Regeln:

- Wenn der User eingeloggt ist, wird er ausgeloggt.
- Rückgabe ist `True`, wenn der Logout erfolgreich war, sonst `False`.

### `find_user_by_id(user_id: int) -> User`

Sucht einen User anhand seiner ID.

Regeln:

- Gibt den gefundenen User zurück.
- Gibt `None` zurück, wenn kein User gefunden wurde.

### `find_user_by_username(username: str) -> User`

Sucht einen User anhand seines Usernamens.

Regeln:

- Gibt den gefundenen User zurück.
- Gibt `None` zurück, wenn kein User gefunden wurde.

### `delete_user(user_id: int) -> bool`

Löscht einen User anhand seiner ID.

Regeln:

- Gibt `True` zurück, wenn ein User gelöscht wurde.
- Gibt `False` zurück, wenn kein User mit dieser ID existiert.

### `get_all_users() -> list[User]`

Gibt alle vorhandenen User zurück.

## Integrationsschnittstelle

Erstelle zusätzlich eine Klasse `InterfaceUserAdapter`.

Diese Klasse soll als einfache Schnittstelle für andere Module dienen. Sie soll den `UserService` verwenden und keine eigenen User-Daten speichern.

Die Klasse `InterfaceUserAdapter` soll folgende Methoden anbieten:

### `get_user_by_id(user_id: int) -> User`

Gibt einen User anhand seiner ID zurück. Gibt `None` zurück, wenn kein User gefunden wurde.

### `user_exists(user_id: int) -> bool`

Prüft, ob ein User mit dieser ID existiert.

### `get_username_by_id(user_id: int) -> str`

Gibt den Username zu einer User-ID zurück. Gibt `None` zurück, wenn kein User existiert.

### `validate_user_reference(user_id: int) -> bool`

Prüft, ob eine `user_id` gültig ist. Diese Methode kann später von anderen Modulen verwendet werden, bevor Daten einem User zugeordnet werden.

## Technische Anforderungen

- Verwende Python.
- Verwende keine externe Datenbank.
- Verwende keine externen Frameworks.
- Speichere die User intern im Arbeitsspeicher, zum Beispiel in einem Dictionary.
- Verwende nur die Python-Standardbibliothek.
- Verwende `hashlib` für das Hashing der Passwörter.
- Der Code soll verständlich und gut kommentiert sein.
- Das Modul soll eigenständig ausführbar und testbar sein.

## Dateien

Erstelle folgende Dateien:

- `user_module/user.py`
- `user_module/user_service.py`
- `user_module/interface_user_adapter.py`
- `user_module/__init__.py`
- `tests/test_user_module.py`
- `README.md`

## Beispielnutzung

Erstelle zusätzlich eine kurze Beispielnutzung, in der:

1. ein User registriert wird,
2. der User gesucht wird,
3. der Login getestet wird,
4. der Logout getestet wird,
5. der User gelöscht wird,
6. die Integrationsschnittstelle verwendet wird, um zu prüfen, ob eine User-ID existiert.

## Wichtig

Das Modul soll keine Finanzdaten verwalten. Es soll keine Transaktionen, Budgets oder Kategorien speichern. Es stellt nur die Benutzerverwaltung bereit.

Für eine spätere Integration in den Finanzplaner kann die `id` des Users als `user_id` von anderen Modulen verwendet werden.

Die Datei `interface_user_adapter.py` dient nur als vorbereitete Schnittstelle zur späteren Integration. Das User-Modul bleibt trotzdem eigenständig und verwaltet weiterhin keine Finanzdaten.