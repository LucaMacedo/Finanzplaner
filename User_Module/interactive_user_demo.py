from user_module import UserService

service = UserService()


def show_menu():
    print("\n--- User-Modul Demo ---")
    print("1 - User registrieren")
    print("2 - Login")
    print("3 - Logout")
    print("4 - User nach ID suchen")
    print("5 - User nach Username suchen")
    print("6 - Alle User anzeigen")
    print("7 - User löschen")
    print("0 - Beenden")


while True:
    show_menu()
    choice = input("Auswahl: ")

    if choice == "1":
        username = input("Username: ")
        password = input("Passwort: ")

        user = service.register_user(username, password)

        if user is None:
            print("Fehler: Username existiert bereits.")
        else:
            print("User registriert:", user)

    elif choice == "2":
        username = input("Username: ")
        password = input("Passwort: ")

        success = service.login(username, password)
        print("Login erfolgreich:", success)

    elif choice == "3":
        user_id = int(input("User-ID: "))

        success = service.logout(user_id)
        print("Logout erfolgreich:", success)

    elif choice == "4":
        user_id = int(input("User-ID: "))

        user = service.find_user_by_id(user_id)
        print("Gefundener User:", user)

    elif choice == "5":
        username = input("Username: ")

        user = service.find_user_by_username(username)
        print("Gefundener User:", user)

    elif choice == "6":
        users = service.get_all_users()
        print("Alle User:")
        for user in users:
            print(user)

    elif choice == "7":
        user_id = int(input("User-ID: "))

        success = service.delete_user(user_id)
        print("Löschen erfolgreich:", success)

    elif choice == "0":
        print("Demo beendet.")
        break

    else:
        print("Ungültige Auswahl.")