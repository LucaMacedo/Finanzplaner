from typing import Optional

from .user import User
from .user_service import UserService


class InterfaceUserAdapter:
    """
    Adapter zur späteren Integration des eigenständigen User-Moduls
    in den Finanzplaner.

    Andere Interfaces sollen nicht direkt auf interne User-Daten
    zugreifen, sondern über diese Schnittstelle prüfen, ob ein User existiert.
    """

    def __init__(self, user_service: UserService):
        self.user_service = user_service

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Gibt einen User anhand seiner ID zurück.
        Wird z. B. von Transaction- oder Budget-Modulen genutzt.
        """
        return self.user_service.find_user_by_id(user_id)

    def user_exists(self, user_id: int) -> bool:
        """
        Prüft, ob ein User mit dieser ID existiert.
        """
        return self.user_service.find_user_by_id(user_id) is not None

    def get_username_by_id(self, user_id: int) -> Optional[str]:
        """
        Gibt den Username zu einer User-ID zurück.
        Gibt None zurück, wenn der User nicht existiert.
        """
        user = self.user_service.find_user_by_id(user_id)

        if user is None:
            return None

        return user.username

    def validate_user_reference(self, user_id: int) -> bool:
        """
        Prüft, ob eine user_id gültig ist.
        Diese Methode kann später verwendet werden, bevor Transaktionen
        oder Budgets einem User zugeordnet werden.
        """
        return self.user_exists(user_id)