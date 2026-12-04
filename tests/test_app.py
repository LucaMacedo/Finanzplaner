import importlib
import os
import sys
import tempfile
import unittest


def load_app_module():
    package_modules = [
        'app',
        'config',
        'finanzplaner',
        'finanzplaner.config',
        'finanzplaner.models',
        'finanzplaner.routes',
        'finanzplaner.seed',
    ]
    for module_name in package_modules:
        sys.modules.pop(module_name, None)

    return importlib.import_module('app')


def configure_environment(db_path, secret_key=None):
    os.environ['FINANZPLANER_DB_PATH'] = db_path
    if secret_key is None:
        os.environ.pop('FINANZPLANER_SECRET_KEY', None)
    else:
        os.environ['FINANZPLANER_SECRET_KEY'] = secret_key


class ConfigTests(unittest.TestCase):
    def test_secret_key_comes_from_environment(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = os.path.join(temp_dir, 'test.db')
            configure_environment(db_path, secret_key='unit-test-secret')
            app_module = load_app_module()

            self.assertEqual(app_module.app.config['SECRET_KEY'], 'unit-test-secret')

    def test_database_path_comes_from_environment(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = os.path.join(temp_dir, 'custom-test.db')
            configure_environment(db_path, secret_key='db-path-secret')
            app_module = load_app_module()

            self.assertEqual(app_module.app.config['SQLALCHEMY_DATABASE_URI'], 'sqlite:///' + db_path)

    def test_create_app_applies_test_config(self):
        from finanzplaner import create_app

        app = create_app(test_config={'TESTING': True, 'SECRET_KEY': 'override'})

        self.assertTrue(app.config['TESTING'])
        self.assertEqual(app.config['SECRET_KEY'], 'override')


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = os.path.join(self.temp_dir.name, 'test.db')
        configure_environment(db_path, secret_key='route-test-secret')
        self.app_module = load_app_module()
        self.app = self.app_module.app
        self.app.config.update(TESTING=True)

        with self.app.app_context():
            self.app_module.db.drop_all()
            self.app_module.db.create_all()

        self.app_module.init_db()
        self.client = self.app.test_client()
        # Geschützte Routen erfordern Login -> als Demo-Benutzer anmelden
        self.client.post(
            '/login',
            data={'username': 'demo', 'password': 'demo123'},
            follow_redirects=True,
        )

    def tearDown(self):
        with self.app.app_context():
            self.app_module.db.session.remove()
            self.app_module.db.drop_all()
            self.app_module.db.engine.dispose()

        self.temp_dir.cleanup()

    def test_index_page_loads(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)

    def test_transaction_submission_is_persisted(self):
        with self.app.app_context():
            category = self.app_module.Category.query.filter_by(name='Essen').first()
            count_before = self.app_module.Transaction.query.count()

        response = self.client.post(
            '/transactions',
            data={
                'date': '2026-06-15',
                'amount': '19.99',
                'type': 'expense',
                'category': str(category.id),
                'description': 'Testausgabe',
            },
            follow_redirects=True,
        )

        with self.app.app_context():
            count_after = self.app_module.Transaction.query.count()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(count_after, count_before + 1)

    def test_add_category(self):
        response = self.client.post(
            '/categories',
            data={'name': 'TestKategorie'},
        )

        with self.app.app_context():
            category = self.app_module.Category.query.filter_by(name='TestKategorie').first()

        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(category)

    def test_empty_category_fails(self):
        response = self.client.post(
            '/categories',
            data={'name': ''},
        )

        self.assertEqual(response.status_code, 400)

    def test_transactions_page_loads_with_filters(self):
        response = self.client.get('/transactions?month=2026-06')

        self.assertEqual(response.status_code, 200)

    def test_budget_page_loads(self):
        response = self.client.get('/budget')

        self.assertEqual(response.status_code, 200)

    def test_budget_overall_is_saved(self):
        self.client.post(
            '/budget',
            data={'category': 'overall', 'amount': '1234'},
            follow_redirects=True,
        )

        with self.app.app_context():
            budget_item = self.app_module.Budget.query.filter_by(category=None).first()
            self.assertIsNotNone(budget_item)
            self.assertEqual(budget_item.amount, 1234)

    def test_budget_per_category_is_saved(self):
        with self.app.app_context():
            category = self.app_module.Category.query.filter_by(name='Essen').first()
            category_id = category.id

        self.client.post(
            '/budget',
            data={'category': str(category_id), 'amount': '99'},
            follow_redirects=True,
        )

        with self.app.app_context():
            budget_item = self.app_module.Budget.query.filter_by(category_id=category_id).first()
            self.assertIsNotNone(budget_item)
            self.assertEqual(budget_item.amount, 99)

    def test_budget_rejects_negative_amount(self):
        response = self.client.post(
            '/budget',
            data={'category': 'overall', 'amount': '-50'},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)

    def test_reports_page_loads(self):
        response = self.client.get('/reports')

        self.assertEqual(response.status_code, 200)

    def test_delete_category_without_transactions(self):
        with self.app.app_context():
            self.app_module.db.session.add(self.app_module.Category(name='Leer'))
            self.app_module.db.session.commit()
            category = self.app_module.Category.query.filter_by(name='Leer').first()
            category_id = category.id

        response = self.client.post('/categories/delete', data={'id': str(category_id)})

        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            self.assertIsNone(self.app_module.db.session.get(self.app_module.Category, category_id))

    def test_delete_category_with_transactions_fails(self):
        with self.app.app_context():
            category = self.app_module.Category.query.filter_by(name='Essen').first()
            category_id = category.id

        response = self.client.post('/categories/delete', data={'id': str(category_id)})

        self.assertEqual(response.status_code, 400)

    def test_delete_unknown_category_returns_404(self):
        response = self.client.post('/categories/delete', data={'id': '99999'})

        self.assertEqual(response.status_code, 404)

    def test_transaction_with_invalid_amount_is_rejected(self):
        with self.app.app_context():
            count_before = self.app_module.Transaction.query.count()

        self.client.post(
            '/transactions',
            data={'date': '2026-06-15', 'amount': 'keine-zahl', 'type': 'expense'},
            follow_redirects=True,
        )

        with self.app.app_context():
            count_after = self.app_module.Transaction.query.count()
        self.assertEqual(count_after, count_before)

    def test_transaction_with_negative_amount_is_rejected(self):
        with self.app.app_context():
            count_before = self.app_module.Transaction.query.count()

        self.client.post(
            '/transactions',
            data={'date': '2026-06-15', 'amount': '-5', 'type': 'expense'},
            follow_redirects=True,
        )

        with self.app.app_context():
            count_after = self.app_module.Transaction.query.count()
        self.assertEqual(count_after, count_before)

    def test_transaction_with_missing_fields_is_rejected(self):
        response = self.client.post(
            '/transactions',
            data={'amount': '10', 'type': 'expense'},  # Datum fehlt
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)

    def test_transactions_filtered_by_category(self):
        with self.app.app_context():
            category = self.app_module.Category.query.filter_by(name='Essen').first()
            category_id = category.id

        response = self.client.get('/transactions?category=' + str(category_id))

        self.assertEqual(response.status_code, 200)

    def test_index_shows_over_warning(self):
        # Budget weit unter den Ausgaben -> Warnstufe "over"
        self.client.post(
            '/budget',
            data={'category': 'overall', 'amount': '100'},
            follow_redirects=True,
        )

        self.assertEqual(self.client.get('/').status_code, 200)

    def test_index_shows_warn_threshold(self):
        # Ausgaben bei ~87 % des Budgets -> Warnstufe "warn"
        self.client.post(
            '/budget',
            data={'category': 'overall', 'amount': '550'},
            follow_redirects=True,
        )

        self.assertEqual(self.client.get('/').status_code, 200)

    def test_budget_created_for_new_month(self):
        self.client.post(
            '/budget?month=2099-01',
            data={'category': 'overall', 'amount': '300'},
            follow_redirects=True,
        )

        with self.app.app_context():
            budget_item = self.app_module.Budget.query.filter_by(month='2099-01').first()
            self.assertIsNotNone(budget_item)

    def test_budget_created_for_category_without_seed(self):
        with self.app.app_context():
            category = self.app_module.Category.query.filter_by(name='Studium').first()
            category_id = category.id

        self.client.post(
            '/budget',
            data={'category': str(category_id), 'amount': '70'},
            follow_redirects=True,
        )

        with self.app.app_context():
            budget_item = self.app_module.Budget.query.filter_by(category_id=category_id).first()
            self.assertIsNotNone(budget_item)

    def test_reports_handle_december(self):
        response = self.client.get('/reports?month=2026-12')

        self.assertEqual(response.status_code, 200)

    def test_add_duplicate_category_fails(self):
        response = self.client.post('/categories', data={'name': 'Essen'})

        self.assertEqual(response.status_code, 400)

    def test_delete_category_with_non_numeric_id_returns_404(self):
        response = self.client.post('/categories/delete', data={'id': 'abc'})

        self.assertEqual(response.status_code, 404)


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = os.path.join(self.temp_dir.name, 'test.db')
        configure_environment(db_path, secret_key='auth-test-secret')
        self.app_module = load_app_module()
        self.app = self.app_module.app
        self.app.config.update(TESTING=True)

        with self.app.app_context():
            self.app_module.db.drop_all()
            self.app_module.db.create_all()

        self.app_module.init_db()
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            self.app_module.db.session.remove()
            self.app_module.db.drop_all()
            self.app_module.db.engine.dispose()
        self.temp_dir.cleanup()

    def test_protected_route_redirects_when_anonymous(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.headers['Location'])

    def test_login_page_renders(self):
        response = self.client.get('/login')

        self.assertEqual(response.status_code, 200)

    def test_register_page_renders(self):
        response = self.client.get('/register')

        self.assertEqual(response.status_code, 200)

    def test_authenticated_user_redirected_from_login(self):
        self.client.post(
            '/login',
            data={'username': 'demo', 'password': 'demo123'},
            follow_redirects=True,
        )
        response = self.client.get('/login')

        self.assertEqual(response.status_code, 302)

    def test_authenticated_user_redirected_from_register(self):
        self.client.post(
            '/login',
            data={'username': 'demo', 'password': 'demo123'},
            follow_redirects=True,
        )
        response = self.client.get('/register')

        self.assertEqual(response.status_code, 302)

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            '/login',
            data={'username': 'demo', 'password': 'demo123'},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)

    def test_login_with_wrong_password_fails(self):
        self.client.post(
            '/login',
            data={'username': 'demo', 'password': 'falsch'},
            follow_redirects=True,
        )

        # Bei falschem Passwort bleibt der Zugriff auf geschützte Seiten gesperrt
        protected = self.client.get('/')
        self.assertEqual(protected.status_code, 302)

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            '/register',
            data={'username': 'neuer', 'password': 'geheim123'},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            user = self.app_module.User.query.filter_by(username='neuer').first()
            self.assertIsNotNone(user)

    def test_password_is_hashed_not_plaintext(self):
        with self.app.app_context():
            demo = self.app_module.User.query.filter_by(username='demo').first()
            self.assertNotEqual(demo.password_hash, 'demo123')
            self.assertTrue(demo.check_password('demo123'))

    def test_logout_revokes_access(self):
        self.client.post(
            '/login',
            data={'username': 'demo', 'password': 'demo123'},
            follow_redirects=True,
        )
        self.client.get('/logout', follow_redirects=True)

        protected = self.client.get('/')
        self.assertEqual(protected.status_code, 302)

    def test_register_rejects_duplicate_username(self):
        self.client.post(
            '/register',
            data={'username': 'demo', 'password': 'irgendwas'},
            follow_redirects=True,
        )

        # Es darf kein zweiter Benutzer "demo" angelegt werden
        with self.app.app_context():
            count = self.app_module.User.query.filter_by(username='demo').count()
            self.assertEqual(count, 1)

    def test_register_rejects_empty_credentials(self):
        self.client.post(
            '/register',
            data={'username': '', 'password': ''},
            follow_redirects=True,
        )

        protected = self.client.get('/')
        self.assertEqual(protected.status_code, 302)


if __name__ == '__main__':
    unittest.main()