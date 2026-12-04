# Individuelle Reflexion: Software-Generierung mit KI

**Modul:** Statistiken (`/statistics`) · **Autor:** Christoph Strobel

---

## 1. Empfundene Unterstützung

Die empfundene Unterstützung war **sehr hoch** – so hoch, dass der Begriff
„Unterstützung" die Situation fast nicht mehr trifft. Die Entwicklung ging
deutlich schneller als von Hand. Bemerkenswert ist dabei eine Verschiebung der
Ebene des Verständnisses: Um den generierten Code zu nutzen, muss man nicht
mehr zwingend im Detail verstehen, *wie* er funktioniert. Die Aufgabe wird –
ähnlich wie an eine andere Person – an die KI übergeben; die eigene Rolle
verlagert sich hin zum Spezifizieren der Aufgabe, zum Testen des Ergebnisses
und zur Bewertung, ob alle Anforderungen erfüllt sind.

Konkret hat die KI die Aufgabe nicht nur umgesetzt, sondern **darüber hinaus
aktiv auf Probleme im Projekt hingewiesen** und einen strukturierten Leitfaden
zur Lösung geliefert. Die Zusammenarbeit fühlte sich an wie die Rolle eines
Product Owners, der anmerkt, wo etwas nicht passt – und in Rekordzeit ein
funktionierendes Ergebnis erhält.

Die technischen Schritte hat die KI weitgehend eigenständig bewältigt. Ein
beeindruckendes Beispiel: Für die SonarQube-Analyse (in der vorigen Runde)
wurden die Tests **lokal per Docker** auf dem eigenen Rechner ausgeführt, um zu
garantieren, dass die Fehler bereits beim ersten Versuch behoben sind. Man muss
schon kreativ werden, um an die Grenzen zu stoßen. Eine klare Grenze zeigte
sich dennoch: **Audiodateien (Sprachnachrichten) konnte die KI nicht in Text
transkribieren** – das hat mich verwundert.

---

## 2. Vertrauen in den generierten Code

Mein Vertrauen ist **grundsätzlich vorsichtig** – und das ist gerechtfertigt.
Die KI kommuniziert stets sehr selbstüberzeugt, macht aber trotzdem kleine
Fehler. Beispiele aus diesem Projekt: Der Test-Job in der GitLab-Pipeline lief
zunächst nicht sauber durch, und die Anbindung an SonarQube stimmte beim ersten
Versuch nicht. Deshalb möchte ich **vor jedem Push alles selbst testen** und
nachvollziehen, welche Schritte genau ausgeführt werden.

Vertrauen entsteht vor allem **durch Tests**: Wenn ich sehe, dass etwas
tatsächlich funktioniert, steigt meine Sicherheit. Ein guter Indikator ist
außerdem die Anzahl der Anläufe – je weniger Iterationen nötig sind, um eine
Aufgabe vollständig umzusetzen, desto besser. Zu viel Hin und Her ist
unerwünscht, auch weil es dauerhaft in der Git-Historie sichtbar bleibt
(niemand möchte 20 zusätzliche Commits, nur um den Code lauffähig zu bekommen).
Hinsichtlich Sicherheit – etwa über die SonarQube-Auswertung – hatte ich
hingegen keine größeren Bedenken.

---

## 3. Usability der verwendeten Werkzeuge

Gearbeitet habe ich mit **Claude Code im Terminal**, getestet lokal auf
**localhost**, und die **SonarQube-Tests lokal per Docker** ausgeführt. Die
Usability war ausgezeichnet – das Claude-Opus-Modell ist beim Coden wirklich
beeindruckend. Es denkt durchgehend mehrere Schritte voraus; immer wieder ist
man überrascht, wie gut es funktioniert.

Eine echte Hürde war die **Konfiguration in externen Werkzeugen**: Für
Einstellungen in GitLab und SonarQube konnte die KI nicht immer eine 1:1-
Anleitung durch die einzelnen Untermenüs geben. Etwa 80 % stimmten auf Anhieb;
mit Nachhaken und Screenshots ließ sich der Rest problemlos klären.

---

## Fazit

Insgesamt war die KI-gestützte Entwicklung außerordentlich produktiv: ein
vollständiges, getestetes und dokumentiertes Modul in kurzer Zeit. Ich würde
diesen Weg wieder wählen, dabei aber weiterhin **kritisch prüfen und selbst
testen**, bevor Ergebnisse übernommen oder gepusht werden. Der größte Gewinn
liegt in der Geschwindigkeit und der ständigen fachlichen Rückmeldung; die
wichtigste eigene Aufgabe bleibt das Testen, Bewerten und Verstehen der
ausgeführten Schritte.
