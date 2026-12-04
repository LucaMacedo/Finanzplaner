from dataclasses import dataclass


@dataclass
class User:
    """
    Beschreibt einen Benutzer des Systems.
    Das Klartext-Passwort wird nicht gespeichert.
    """
    id: int
    username: str
    password_hash: str