import unittest

from user_module import UserService, InterfaceUserAdapter

class TestUserModule(unittest.TestCase):

    def test_register_user_successfully(self):
        service = UserService()

        user = service.register_user("testuser", "test123")

        self.assertIsNotNone(user)
        self.assertEqual(user.id, 1)
        self.assertEqual(user.username, "testuser")
        self.assertNotEqual(user.password_hash, "test123")

    def test_register_duplicate_username_returns_none(self):
        service = UserService()

        service.register_user("testuser", "test123")
        duplicate_user = service.register_user("testuser", "otherpassword")

        self.assertIsNone(duplicate_user)

    def test_login_successfully(self):
        service = UserService()

        user = service.register_user("testuser", "test123")
        login_result = service.login("testuser", "test123")

        self.assertTrue(login_result)
        self.assertTrue(service.is_logged_in(user.id))

    def test_login_with_wrong_password_fails(self):
        service = UserService()

        service.register_user("testuser", "test123")
        login_result = service.login("testuser", "wrongpassword")

        self.assertFalse(login_result)

    def test_logout_successfully(self):
        service = UserService()

        user = service.register_user("testuser", "test123")
        service.login("testuser", "test123")

        logout_result = service.logout(user.id)

        self.assertTrue(logout_result)
        self.assertFalse(service.is_logged_in(user.id))

    def test_logout_not_logged_in_user_fails(self):
        service = UserService()

        user = service.register_user("testuser", "test123")
        logout_result = service.logout(user.id)

        self.assertFalse(logout_result)

    def test_find_user_by_id(self):
        service = UserService()

        user = service.register_user("testuser", "test123")
        found_user = service.find_user_by_id(user.id)

        self.assertEqual(found_user, user)

    def test_find_user_by_username(self):
        service = UserService()

        user = service.register_user("testuser", "test123")
        found_user = service.find_user_by_username("testuser")

        self.assertEqual(found_user, user)

    def test_delete_user_successfully(self):
        service = UserService()

        user = service.register_user("testuser", "test123")
        delete_result = service.delete_user(user.id)

        self.assertTrue(delete_result)
        self.assertIsNone(service.find_user_by_id(user.id))

    def test_delete_unknown_user_fails(self):
        service = UserService()

        delete_result = service.delete_user(999)

        self.assertFalse(delete_result)

    def test_get_all_users(self):
        service = UserService()

        service.register_user("user1", "password1")
        service.register_user("user2", "password2")

        users = service.get_all_users()

        self.assertEqual(len(users), 2)

    def test_interface_adapter_user_exists(self):
        service = UserService()
        user = service.register_user("testuser", "test123")

        adapter = InterfaceUserAdapter(service)

        self.assertTrue(adapter.user_exists(user.id))
        self.assertFalse(adapter.user_exists(999))

    def test_interface_adapter_get_username_by_id(self):
        service = UserService()
        user = service.register_user("testuser", "test123")

        adapter = InterfaceUserAdapter(service)

        self.assertEqual(adapter.get_username_by_id(user.id), "testuser")
        self.assertIsNone(adapter.get_username_by_id(999))

    def test_interface_adapter_validate_user_reference(self):
        service = UserService()
        user = service.register_user("testuser", "test123")

        adapter = InterfaceUserAdapter(service)

        self.assertTrue(adapter.validate_user_reference(user.id))
        self.assertFalse(adapter.validate_user_reference(999))

if __name__ == "__main__":
    unittest.main()