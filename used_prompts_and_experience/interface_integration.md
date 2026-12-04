# Beschreibung der Sparplan-Schnittstelle
Die Schnittstelle besteht aus einem Datenbankmodel (Datei savings_goal.py) (Datenschicht). Die Datei "savings_goal.py", muss im Hauptprojekt unter dem Ordner "finanzplaner" gespeichert werden. 
Für die Verarbeitungslogik (Logikschicht), welche die HTTP-Anfragen der Schnittstelle verarbeitet, wurde die Datei "goals.py" erstellt, welche unter dem Ordner "routes" gespeichert wird.
Für das Frontend der Schnittstelle, wird die Datei "goals.html" verwendet (Präsentationsschicht), welche unter dem Ordner "templates" gespeichert wird.

# Integration der Sparplan-Schnittstelle
1. In der base.html Datei, muss nach dem Link der Auswertung, der Link für die Sparplan-Schnittstelle hinzugefügt werden.
<!--<li class="nav-item"><a class="nav-link" href="/reports"><i class="bi bi-bar-chart"></i> Auswertung</a></li>
new link to new html file
<li class="nav-item"><a class="nav-link" href="/goals"><i class="bi bi-piggy-bank"></i> Sparziele</a></li>-->
2. In der app.py Datei, muss das Logik-Modul importiert werden.
"#import logic for saving targets module"
from routes.goals import goals_bp"
3. Logik-Modul für die HTTP-Anfragen muss im Main-Guard als Blaupause registriert werden.
if __name__ == '__main__':

    setup()

    # add new blueprint for saving targets module

    app.register_blueprint(goals_bp)

    app.run(debug=True) 


