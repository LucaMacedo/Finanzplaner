import hashlib
from typing import Dict, List, Optional, Set

from .user import User


class UserService:
    """
    Eigenständiger Service zur Verwaltung und Authentifizierung von Usern.
    Die Daten werden nur im Arbeitsspeicher gespeichert.
    """

    def __init__(self):
        self._users: Dict[int, User] = {}
        self._logged_in_users: Set[int] = set()
        self._next_id: int = 1

    def _hash_password(self, password: str) -> str:
        """
        Erstellt einen SHA-256-Hash aus dem Passwort.
        Hinweis: Für echte Produktivsysteme wäre zusätzlich Salt empfohlen.
        """
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username: str, password: str) -> Optional[User]:
        """
        Registriert einen neuen User.
        Gibt None zurück, wenn der Username bereits existiert.
        """
        if self.find_user_by_username(username) is not None:
            return None

        password_hash = self._hash_password(password)

        user = User(
            id=self._next_id,
            username=username,
            password_hash=password_hash
        )

        self._users[user.id] = user
        self._next_id += 1

        return user

    def login(self, username: str, password: str) -> bool:
        """
        Meldet einen User an, wenn Username und Passwort korrekt sind.
        """
        user = self.find_user_by_username(username)

        if user is None:
            return False

        password_hash = self._hash_password(password)

        if user.password_hash != password_hash:
            return False

        self._logged_in_users.add(user.id)
        return True

    def logout(self, user_id: int) -> bool:
        """
        Meldet einen eingeloggten User ab.
        """
        if user_id not in self._logged_in_users:
            return False

        self._logged_in_users.remove(user_id)
        return True

    def find_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Sucht einen User anhand seiner ID.
        """
        return self._users.get(user_id)

    def find_user_by_username(self, username: str) -> Optional[User]:
        """
        Sucht einen User anhand seines Usernamens.
        """
        for user in self._users.values():
            if user.username == username:
                return user

        return None

    def delete_user(self, user_id: int) -> bool:
        """
        Löscht einen User anhand seiner ID.
        """
        if user_id not in self._users:
            return False

        del self._users[user_id]
        self._logged_in_users.discard(user_id)
        return True

    def get_all_users(self) -> List[User]:
        """
        Gibt alle vorhandenen User zurück.
        """
        return list(self._users.values())

    def is_logged_in(self, user_id: int) -> bool:
        """
        Prüft, ob ein User aktuell eingeloggt ist.
        Diese Methode ist zusätzlich hilfreich für Tests und Integration.
        """
        return user_id in self._logged_in_users