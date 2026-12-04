# Individuelle Reflexion: Software-Generierung mit KI

---

## 1. Empfundene Unterstützung

Die empfundene Unterstützung durch die KI war **sehr hoch**. Aufgaben, die manuell mehrere Stunden in Anspruch genommen hätten – das Aufsetzen der Projektstruktur, das Schreiben des Kernmoduls mit Datenklassen, Validierungslogik, Intervallberechnung – wurden in kurzer Zeit vollständig generiert. Die KI hat dabei nicht nur Code produziert, sondern auch aktiv auf Designentscheidungen hingewiesen oder wenn es Fehler entdeckt hat. Zudem kann man bei Verständnisfragen zum Code oder anderen Themen immer nachfragen und einem ist schnell geholfen.

Auch bei organisatorischen Aufgaben wie dem Formulieren der Commit-Nachricht oder dem Pushen auf den Remote-Branch war die Unterstützung unmittelbar und hilfreich.

---

## 2. Vertrauen in den generierten Code

Das Vertrauen in den generierten Code war **grundsätzlich vorhanden**, aber mit einem bewussten Vorbehalt. Der Code wirkte strukturell sauber und nachvollziehbar – Klassen, Funktionen und Fehlerbehandlung wurden konsistent umgesetzt. Dennoch bleibt eine Restunsicherheit, ob der Code im konkreten Einsatz fehlerfrei funktioniert, da er nicht in einer laufenden Anwendung getestet wurde. 
Ein wichtiger Vorteil: Fehler, die erst zur Laufzeit auftreten, können der KI direkt gemeldet werden, die dann gezielt Korrekturen vorschlägt. Das senkt die Hemmschwelle, generierten Code einzusetzen.

Es besteht das Risiko, zu stark auf die KI zu vertrauen, ohne den generierten Code vollständig zu verstehen. Langfristig ist es wichtig, den Output kritisch zu lesen und zu hinterfragen, um eigene Kompetenz aufzubauen und nicht blind zu übernehmen.

**Problematisch** ist die begrenzte Token-Anzahl der KI-Modelle. Bei größeren Modulen oder langen Konversationen kann der Kontext verloren gehen oder Antworten werden abgeschnitten oder die Tockens gehen aus. Das erfordert zusätzliche Aufmerksamkeit und ggf. manuelle Nachkorrekturen, was den Vorteil der Automatisierung teilweise wieder aufhebt.

---

## 3. Usability der verwendeten Werkzeuge

Die Usability war **insgesamt gut**, jedoch mit einer deutlichen Lernkurve zu Beginn.

**Einstiegshürde:** Die größte Schwierigkeit bestand darin, herauszufinden, wie KI-Modelle so in das Projekt eingebunden werden können, dass sie direkt Änderungen im Code vornehmen – also nicht nur Textantworten liefern, sondern aktiv im Repository arbeiten. Viele Tools, die das ermöglichen (z. B. GitHub Copilot, Cursor, Windsurf/Cascade), sind kostenpflichtig oder erfordern eine aufwändige Einrichtung. Die verfügbaren kostenlosen Optionen sind oft auf reine Chat-Interaktion beschränkt.

**Sobald die Integration steht**, ist die Usability jedoch sehr gut: Die KI versteht den Projektkontext, liest vorhandene Dateien, schlägt Änderungen vor und setzt sie direkt um. Das Arbeiten fühlt sich wie Pair-Programming an.

---

## Fazit

KI-gestützte Software-Generierung ist ein leistungsfähiges Werkzeug, das insbesondere bei der schnellen Umsetzung klar definierter Module sehr gute Ergebnisse liefert. Die Qualität hängt stark von der Präzision der Prompts, der Integration ins Entwicklungsumfeld und dem kritischen Umgang mit dem Output ab. Als ergänzendes Werkzeug im Entwicklungsprozess ist der Einsatz klar empfehlenswert – als vollständiger Ersatz für eigenes Verständnis jedoch nicht geeignet.
