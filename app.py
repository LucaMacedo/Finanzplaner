from finanzplaner import create_app, db
from finanzplaner.models import Budget, Category, Transaction, User
from finanzplaner.seed import init_db as seed_database
# import logic for saving targets module
from routes.goals import goals_bp


# Über das app-Modul re-exportiert (für `flask shell` und die Tests)
__all__ = ['app', 'db', 'init_db', 'setup', 'Budget', 'Category', 'Transaction', 'User']

app = create_app()


def init_db():
    seed_database(app)


def setup():
    init_db()


if __name__ == '__main__':
    setup()
    # add new blueprint for saving targets module
    app.register_blueprint(goals_bp)
    app.run(debug=True)
