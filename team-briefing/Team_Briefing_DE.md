# Team-Briefing Exercise 2 (Gruppe 2, LIME)

Stand: 26.11.2026 · Englische Fassung: [Team_Briefing_EN.md](Team_Briefing_EN.md)

**Lesezeit:** ca. 30 Minuten zum Lesen. Plane etwa 60 Minuten ein, wenn du dazu die Website durchklickst und dich mit den Fragen in Teil 9 selbst abfragst.

**Schnellster Weg, wenn wenig Zeit ist:** Teil 1 → Teil 8 (Guiding Questions) → Teil 9 (Tutor-Fragen).

---

## Teil 1: Worum geht es?

**Die Geschichte:** Eine erfundene Firma (Passau MedCo) verliert zu viele Leute. Der Chef will wissen, **wer** kündigt, **warum**, und ob man das **vorhersagen** kann.

**Der Auftrag besteht aus drei Schritten:**

1. **Daten anschauen (EDA):** Wie sieht die Belegschaft aus, und wo kündigen besonders viele?
2. **Ein Vorhersage-Programm bauen (ML):** Ein Computer lernt aus alten Fällen und sagt bei einer Person: „geht wahrscheinlich“ oder „bleibt wahrscheinlich“.
3. **Das Programm erklärbar machen (XAI):** Der Computer soll nicht nur „geht“ sagen, sondern auch **warum**. Wir nutzen dafür **LIME**.

Am Ende steht eine **15-minütige Präsentation** für Manager (±10 %): etwa 10 Minuten Folien und 5 Minuten Live-Demo.

**Termine:**
- Abgabe als PDF mit der Lehrstuhl-Vorlage: **Di, 08.12.2026, 23:59**, über Stud.IP. Wer zu spät abgibt, bekommt 0 Punkte.
- Präsentation: **Do, 10.12.2026, Block 12–14 Uhr**. In Slot 6 sind wir Discussant für Gruppe 4, in Slot 8 präsentieren wir selbst, und Gruppe 4 ist unser Discussant.

---

## Teil 2: Was liegt im Repo?

| Datei | Was ist das? In einfachen Worten |
|---|---|
| `WA_Fn-UseC_-HR-Employee-Attrition.csv` | Die Rohdaten: eine Tabelle mit 1.470 Mitarbeitenden und 35 Spalten (Alter, Gehalt, Überstunden, gekündigt ja/nein …) |
| `Employee_Attrition_EDA.ipynb` | **Schritt 1:** Daten anschauen, prüfen und Diagramme erstellen |
| `Employee_Attrition_ML.ipynb` | **Schritt 2:** Vorhersage-Modell trainieren und testen |
| `Employee_Attrition_XAI.ipynb` | **Schritt 3:** Vorhersagen mit LIME erklären, dazu globale Erklärung und Verlässlichkeits-Checks |
| `app.py` | Die **Website** (das Dashboard): https://xai-employee-attrition.streamlit.app/ |
| `model_metrics.json`, `xai_results.json` | Ergebnis-Zettel: Die Notebooks schreiben Zahlen hinein, die Website liest sie aus |
| `xai_model.joblib` | Das fertig trainierte Modell als Datei, damit das XAI-Notebook genau dasselbe Modell nutzt |
| `slide-assets/` | Bilder der LIME-Erklärungen für Folien und Website |
| `requirements.txt` | Pakete für die Website. Streamlit Cloud installiert genau diese. |
| `requirements-notebooks.txt` | Pakete für die Notebooks (scikit-learn ist auf 1.7.2 festgelegt) |

**So hängt die Website am Repo:** Die Website rechnet nichts selbst. Sie liest nur die CSV, die JSON-Dateien und `slide-assets/` aus dem Branch `main` auf GitHub. Wenn sich ein Ergebnis ändert, läuft es so: Notebook neu ausführen → JSON wird neu geschrieben → auf `main` pushen → die Website baut sich automatisch neu.

---

## Teil 3: Die drei Notebooks einfach erklärt

### Notebook 1: EDA („Daten anschauen“)

Hier wird noch nichts vorhergesagt, nur gezählt und verglichen.

**Datenqualität geprüft:**
- Es fehlen keine Werte, und es gibt keine doppelten Personen.
- Drei Spalten sind nutzlos, weil sie bei allen gleich sind: `EmployeeCount` ist immer 1, `Over18` immer „Y“, `StandardHours` immer 80. `EmployeeNumber` ist nur eine ID. Alle vier fließen nicht in die Analyse ein.
- Es gibt ein **Ungleichgewicht:** 1.233 sind geblieben, aber nur 237 gegangen (16,1 %). Das ist später für das Modell wichtig.

**Gruppen verglichen** (immer „wie viel Prozent der Gruppe sind gegangen“):

| Gruppe | Kündigungsquote | Zum Vergleich |
|---|---|---|
| Mit Überstunden | **30,5 %** (127 von 416) | ohne Überstunden: 10,4 % (110 von 1.054) |
| Vielreisende | **24,9 %** (69 von 277) | ohne Dienstreisen: 8,0 % (12 von 150) |
| Sales Representatives | **39,8 %** (33 von 83) | Durchschnitt aller: 16,1 % |
| Im 1. Jahr (0–1 Jahre im Unternehmen) | **34,9 %** (75 von 215) | 10+ Jahre: 10,4 % (38 von 366) |
| Abteilung Sales | 20,6 % (92 von 446) | R&D: 13,8 % (133 von 961), HR: 19,0 % (12 von 63) |

**Weitere Beobachtungen:**
- Wer gegangen ist, war im Mittel jünger (Median 32 statt 36 Jahre) und kürzer im Unternehmen (3 statt 6 Jahre).
- Das Einkommen ist bei den Gegangenen niedriger (Median 3.202 statt 5.204). Es hängt aber stark mit der Berufserfahrung zusammen (Korrelation 0,77) und mit dem Joblevel (0,92). Es ist also nicht automatisch ein „Gehaltsproblem“.
- Überstunden gehen in 8 von 9 Jobrollen mit mehr Kündigungen einher, der Effekt ist also nicht nur ein Effekt der Jobrolle. Bei Laboranten sind es 50,0 % mit Überstunden gegenüber 15,7 % ohne.
- Überstunden gehen auch bei jeder Work-Life-Balance-Bewertung mit mehr Kündigungen einher.

### Notebook 2: ML („Vorhersage-Programm“)

**Wie funktioniert das Modell (Logistic Regression)?** Stell dir ein **Punktesystem** vor:
- „Macht Überstunden“ gibt Pluspunkte Richtung „geht“.
- „Reist nie“ gibt Minuspunkte, also Richtung „bleibt“.
- Alle Punkte werden addiert und in eine Wahrscheinlichkeit zwischen 0 % und 100 % umgerechnet.
- Ab **50 %** sagt das Modell „geht“. Das ist die **Schwelle** (Threshold).

Das Modell lernt selbst, wie viele Punkte jedes Merkmal bekommt, und zwar aus alten Fällen.

**Aufteilung der Daten:**
- **80 % (1.176 Personen) zum Lernen**, **20 % (294 Personen) zum Testen**. Die Test-Personen hat das Modell nie gesehen. So prüft man, ob es wirklich etwas gelernt hat oder nur auswendig kann.
- „Stratifiziert“ heißt: In beiden Teilen sind gleich viele Prozent Gekündigte, etwa 16 %.
- Für die **Modellwahl** wurde eine **5-fache Kreuzvalidierung** auf den 1.176 Lern-Personen genutzt. Die Daten werden in 5 Teile geteilt; fünfmal lernt das Modell auf 4 Teilen und wird am fünften geprüft. Die Test-Personen bleiben dabei unberührt.

**Ungleichgewicht gelöst:** Weil nur 16 % gehen, würde ein faules Modell einfach immer „bleibt“ sagen und hätte damit schon 84 % richtig. Deshalb gibt es `class_weight="balanced"`: Fehler bei Leuten, die gegangen sind, zählen beim Lernen stärker. Es werden keine Datensätze gelöscht oder künstlich erzeugt.

**Warum gerade Logistic Regression?** Es wurden vier Modelle fair verglichen:

| Modell | Average Precision (höher ist besser) | Unter den 200 höchsten Scores wirklich gegangen |
|---|---|---|
| **Logistic Regression** | **0,612** | **111** |
| XGBoost (flach) | 0,589 | 104 |
| XGBoost (Standard) | 0,550 | 99 |
| Random Forest | 0,537 | 99 |

Die Logistic Regression ist die einfachste Variante **und** schneidet am besten ab. Das passt zur Vorlesung (Folie 31): Ein einfaches Modell ist bei gut strukturierten Daten nicht zwingend schlechter.

**Hyperparameter** sind Einstellungen, die man vor dem Lernen festlegt:
- `class_weight="balanced"`: Gegangene zählen stärker.
- `max_iter=1000`: Das Modell bekommt genug Rechenschritte, um fertig zu lernen.
- Alles andere sind Standardwerte. Der Tutor hat gesagt, das reicht, solange wir es kurz begründen.

**Ergebnis auf den 294 Test-Personen**, als Confusion Matrix:

| | Modell sagt „bleibt“ | Modell sagt „geht“ |
|---|---|---|
| **Ist geblieben (247)** | 191 ✅ richtig | 56 ❌ Fehlalarm |
| **Ist gegangen (47)** | 17 ❌ übersehen | 30 ✅ erkannt |

- **Recall 64 %:** Von 47 Leuten, die gegangen sind, findet das Modell 30.
- **Precision 35 %:** Von 86 Alarmen stimmen 30, also etwa jeder dritte.
- **Accuracy 75 %:** Das ist **schlechter** als das faule „immer bleibt“-Modell mit 84 %. Trotzdem ist unser Modell besser, denn das faule Modell findet **null** Leute, die gehen. Accuracy täuscht bei Ungleichgewicht.
- **Average Precision 0,56:** Raten würde etwa 0,16 ergeben (der Anteil der Gegangenen). Das Modell ist also gut 3-mal besser als Zufall.

### Notebook 3: XAI („Warum sagt das Modell das?“)

**LIME, erklärt am Beispiel einer Person:**
1. Man nimmt eine Person.
2. Man erzeugt 5.000 leicht veränderte „Fantasie-Kopien“ von ihr: mal ohne Überstunden, mal mit anderer Jobrolle und so weiter.
3. Man fragt das Modell bei jeder Kopie: „geht oder bleibt?“
4. Daraus wird eine einfache Regel abgeleitet: „Diese Merkmale haben den Score dieser Person nach oben gedrückt, diese nach unten.“

Das ist eine **lokale** Erklärung, gilt also nur für **diese eine Person**.

**Die drei gewählten Personen** (so hatte es der Tutor vorgeschlagen):

| Fall | Was ist passiert? | Score „geht“ | Wichtigste Gründe laut LIME |
|---|---|---|---|
| **Klar geht** (#478) | Ist gegangen, Modell sagt „geht“ ✅ | 99 % | Überstunden, Sales Representative, wenig Berufserfahrung (≤ 6 Jahre) |
| **Klar bleibt** (#1804) | Ist geblieben, Modell sagt „bleibt“ ✅ | 0,3 % | Keine Überstunden, keine Dienstreisen, sehr hohe Jobzufriedenheit |
| **Grenzfall** (#2068) | Ist geblieben, Modell sagt „geht“ ❌ (Fehlalarm) | 50,4 % | Keine Überstunden zieht Richtung „bleibt“, aber Laborant-Job und wenig Erfahrung ziehen Richtung „geht“. Knapp über 50 %, also Alarm. |

Ausgewählt wurden die Fälle nach dem Score: höchster, niedrigster und der Score am nächsten an 50 %.

**Permutation Feature Importance (PFI), die globale Erklärung für das ganze Modell:**
- Man **würfelt eine Spalte durcheinander**, zum Beispiel die Überstunden. Danach passen die Werte nicht mehr zu den Personen.
- Wird das Modell dadurch viel schlechter, war diese Spalte wichtig. Gemessen wird mit Average Precision, 30 Wiederholungen pro Spalte.
- **Ergebnis:** Überstunden sind mit Abstand am wichtigsten (Verlust 0,23). Danach folgen Jobzufriedenheit (0,07) und Berufserfahrung (0,07).

PFI ist eine **eigene Methode, getrennt von LIME**. Genau das verlangt die Aufgabe für LIME-Gruppen: LIME für die drei Einzelfälle plus eine separate globale Methode.

---

## Teil 4: Was wurde zuletzt ergänzt?

1. **Neuer Abschnitt 4 im XAI-Notebook:** drei Prüfungen, ob man LIME trauen kann, dazu SP-LIME (siehe Teil 5).
2. **Website ergänzt (nichts entfernt):**
   - bei jedem LIME-Fall ausklappbar „How reliable is this explanation?“;
   - unten ein neuer Abschnitt „Cross-check with SP-LIME“.
3. **Requirements aufgeteilt:** `requirements.txt` für die Website (bleibt schlank), `requirements-notebooks.txt` für die Notebooks.
4. **README aktualisiert.**

Alles liegt auf einem **eigenen Branch** und noch nicht auf `main`. Die Website zeigt die Ergänzungen erst, wenn der Branch in `main` übernommen wird.

---

## Teil 5: Was soll „How reliable is this explanation?“?

**Das Problem:** Die Vorlesung warnt ausdrücklich davor (Folie 44: XAI-Methoden können irreführen, Folie 45: Erklärungen können falsches Vertrauen erzeugen). LIME arbeitet mit **Zufall**, denn die 5.000 Fantasie-Kopien sind zufällig erzeugt. Theoretisch könnte LIME beim nächsten Mal etwas anderes sagen.

**Vergleich:** LIME ist wie ein **Zeuge**, der erzählt, warum das Modell etwas entschieden hat. Bevor wir den Managern die Aussage zeigen, prüfen wir den Zeugen dreimal:

| Prüfung | Frage an den Zeugen | Ergebnis |
|---|---|---|
| **1. Stabilität** | „Sagst du dasselbe, wenn ich dich 10-mal frage?“ Also LIME 10-mal mit anderem Zufall laufen lassen. | ✅ Die drei wichtigsten Gründe kamen in allen 10 Läufen. Nur die Reihenfolge von fast gleich wichtigen Gründen wechselte manchmal (bei Fall 1 ab Platz 3). |
| **2. Richtung** | „Stimmt deine Aussage mit der Aufzeichnung überein?“ Weil die Logistic Regression ein Punktesystem ist, können wir die echten Punkte nachschauen. | ✅ Alle 24 gezeigten Gründe zeigen in dieselbe Richtung wie die echten Punkte des Modells. |
| **3. Lokaler Fit (R²)** | „Wie gut beschreibt deine einfache Regel das Modell?“ | ⚠️ Nur mittel (0,23–0,34, Median über alle 294 Test-Personen: 0,32). Man darf also die **Richtung** glauben, aber nicht die genauen Zahlen. |

**SP-LIME** ist dasselbe Prinzip im großen Maßstab: LIME für alle 294 Test-Personen, dann zählen, welche Gründe insgesamt am häufigsten und stärksten vorkommen. Zusätzlich wählt SP-LIME 5 Personen aus, deren Erklärungen zusammen möglichst viel abdecken (72 % der Gesamtwichtigkeit).

**Ergebnis:** Auch hier stehen **Überstunden klar auf Platz 1**, genau wie bei PFI. Zwei verschiedene Methoden kommen also zum selben Ergebnis. Die Ranglisten stimmen insgesamt stark überein (Rangkorrelation 0,82, wobei 1,0 identisch wäre).

**Wozu das Ganze?**
1. **Gegen schwierige Tutor-Fragen**, etwa „Warum LIME auf einem Modell, das man eh lesen kann?“. Antwort: „Genau deshalb konnten wir prüfen, ob LIME die Wahrheit sagt, und das tut es.“
2. **Eine starke Folie**: „Wie verlässlich sind unsere Erklärungen?“ Das zeigt, dass wir die Grenzen von XAI aus der Vorlesung verstanden haben.
3. **Ehrlichkeit gegenüber dem Management:** Wir zeigen nur, was belastbar ist.

**Ein Detail, das gefragt werden könnte:** Bei Fall 1 drückt „JobLevel = 1“ Richtung „bleibt“. Das wirkt seltsam, ist aber kein Fehler von LIME. Es steckt im Modell selbst: JobLevel hat den Koeffizienten +0,61, Berufserfahrung −0,62 und Einkommen −0,28. Die drei Merkmale hängen eng zusammen, und das Modell teilt ihren gemeinsamen Effekt untereinander auf. Darum JobLevel nie allein interpretieren.

---

## Teil 6: Was ist noch offen?

**Fertig:** EDA, Modell, LIME (3 Fälle), PFI (global), Verlässlichkeits-Checks, SP-LIME, Dashboard.

**Offen bis zur Abgabe am 08.12.:**

| Aufgabe | Hinweis |
|---|---|
| Branch prüfen und in `main` übernehmen | Erst dann zeigt die Website die Ergänzungen |
| Aufgaben im Team verteilen | Wer baut welche Folien, wer schreibt die Empfehlungen? |
| Folien in der Lehrstuhl-Vorlage (ca. 10–12 Stück) | `2026_AIBIS_Presentation_Template.pptx` aus Stud.IP |
| Empfehlungen fürs Management | Entwurf in Teil 8, muss im Team diskutiert werden |
| Probe mit Stoppuhr | 15 Minuten, erlaubt sind 13:30 bis 16:30 |
| Fragen für Gruppe 4 vorbereiten | Wir sind deren Discussant (Slot 6) |
| PDF hochladen | Dateiname: `YYYY-MM-DD_Exercise-2_Group-2_GRUPPENNAME.pdf` |

---

## Teil 7: So erklärst du es den anderen (ca. 5 Minuten)

> „Wir haben drei Notebooks und eine Website.
>
> **Erstens, die EDA.** Die Daten sind sauber, nichts fehlt. 16 % sind gegangen. Auffällig: Mit Überstunden gehen 30 % statt 10 %. Bei Sales Reps sind es 40 % und im ersten Jahr 35 %. Das sind Zusammenhänge, keine bewiesenen Ursachen.
>
> **Zweitens, das Modell.** Eine Logistic Regression, also ein Punktesystem. Sie war im Vergleich mit Random Forest und XGBoost die beste. Wir lernen mit 80 % der Daten und testen mit 20 %. Weil nur wenige gehen, gewichten wir die Gegangenen stärker. Ergebnis: Das Modell findet etwa 2 von 3 Leuten, die gehen, aber nur jeder dritte Alarm stimmt. Unser Urteil: gut als Frühwarnsystem für Gruppen, nicht für Entscheidungen über einzelne Personen.
>
> **Drittens, XAI.** LIME erklärt einzelne Personen: einen klaren Fall ‚geht‘, einen klaren Fall ‚bleibt‘ und einen Grenzfall, der ein Fehlalarm war. Global haben wir Permutation Importance: Überstunden sind mit Abstand am wichtigsten. Wir haben außerdem geprüft, dass LIME stabil ist und mit dem Modell übereinstimmt. SP-LIME kommt zum selben Ergebnis wie PFI.
>
> **Was fehlt:** Folien, Empfehlungen und eine Probe. Lasst uns das jetzt aufteilen.“

---

## Teil 8: Alle Guiding Questions mit Antworten

### EDA (Folie 12)
**Hauptfrage: „Welche Merkmale beschreiben unsere Belegschaft, und welche Muster gibt es?“**

**Welche Variablen sind interessant und warum?**
- **Überstunden, Dienstreisen, Jobrolle, Abteilung, Betriebszugehörigkeit:** Hier unterscheiden sich die Kündigungsquoten am stärksten.
- **Alter, Einkommen, Berufserfahrung:** beschreiben das Profil der Gegangenen.
- **Weggelassen:** drei Spalten, die bei allen gleich sind, und die Mitarbeiternummer, die nur ein Name ist.
- **Vorsicht bei doppelter Information:** Einkommen, Joblevel und Berufserfahrung hängen stark zusammen (Joblevel und Einkommen: 0,92). Das entspricht dem Tutor-Beispiel zu Redundanz.

**Welche Trends und Muster gibt es?**
- Die Belegschaft ist R&D-lastig (65 %) und meist 25–44 Jahre alt (72 %). 28 % machen Überstunden.
- Kündigungen häufen sich bei **Überstunden** (30,5 % gegenüber 10,4 %), **Vielreisenden** (24,9 %), **Sales Reps** (39,8 %) und **Neulingen im ersten Jahr** (34,9 %).
- Wer geht, ist im Schnitt jünger, kürzer im Unternehmen und verdient weniger. Das Einkommen hängt aber stark an der Erfahrung.

### ML (Folie 13)
**Hauptfrage: „Können wir Kündigungen mit ML zuverlässig vorhersagen?“**

**Welcher Algorithmus und warum?**
- Logistic Regression: Sie hatte im fairen Vergleich die beste Average Precision (0,612 gegenüber 0,537–0,589).
- Sie ist einfach, für eine Ja/Nein-Frage gemacht und selbst lesbar.

**Welche Parameter und warum?**
- `class_weight="balanced"`: Gegangene zählen stärker, weil sie selten sind.
- `max_iter=1000`: genug Rechenschritte, um fertig zu lernen.
- Alles andere sind Standardwerte. Die Schwelle liegt bei 50 %.

**Welcher Split? Gab es Probleme?**
- 80/20, stratifiziert.
- Für die Modellwahl wurde eine 5-fache Kreuzvalidierung auf den 80 % genutzt. Die 20 % Testdaten blieben dabei unberührt.
- **Problem:** das Ungleichgewicht (16 % gegenüber 84 %). Gelöst durch Gewichtung, ohne Daten zu löschen oder künstliche Datensätze zu erzeugen.

**Wie gut ist das Modell, und ist es geeignet?**
- Es findet 30 von 47 Leuten, die gegangen sind (64 %), mit 56 Fehlalarmen (Precision 35 %).
- Average Precision 0,56, Raten würde etwa 0,16 ergeben.
- **Urteil:** Als **Frühwarnsystem** geeignet, um gefährdete Gruppen zu erkennen. **Nicht geeignet** für Entscheidungen über einzelne Personen, dafür gibt es zu viele Fehlalarme. Der Tutor hat gesagt, ein schwaches Modell ist okay, solange wir es ehrlich bewerten.

### XAI (Folie 14)
**Hauptfrage: „Worauf basiert die Vorhersage des Modells?“**

**Lokal: Was sagen die drei Personen aus?**
- **#478 (geht, 99 %):** Überstunden, Sales-Rep-Rolle und wenig Berufserfahrung treiben „geht“.
- **#1804 (bleibt, 0,3 %):** keine Überstunden, keine Reisen und hohe Jobzufriedenheit halten die Person.
- **#2068 (Grenzfall, 50,4 %):** Die Gründe ziehen in verschiedene Richtungen. „Keine Überstunden“ spricht fürs Bleiben, „Laborant und wenig Erfahrung“ fürs Gehen. Das Ergebnis lag knapp über der Schwelle, und die Person ist geblieben: ein Fehlalarm. Der Fall zeigt, warum man bei Grenzfällen nicht blind dem Modell folgen darf.

**Global: Welche Merkmale sind für das Modell am wichtigsten?**
- **Überstunden, mit großem Abstand.** Danach Jobzufriedenheit, Berufserfahrung, Zahl der früheren Arbeitgeber und Zeit seit der letzten Beförderung.
- SP-LIME bestätigt Überstunden auf Platz 1.

**Warum kann lokal etwas anderes wichtig sein als global?**
- Global ist „Überstunden“ am wichtigsten. Bei Person #2068 hat aber die **Jobrolle** den Ausschlag gegeben.
- Das entspricht dem Kreditbeispiel des Tutors: Bei einer bestimmten Person kann ein Merkmal dominieren, das im Durchschnitt nicht auf Platz 1 steht.

### Empfehlungen fürs Management (Folie 15)
**Hauptfrage: „Was sind die Ursachen, und was sollen wir tun?“**

**Wichtig zuerst:** Wir müssen drei Arten von Belegen trennen:
1. **Daten zeigen Zusammenhänge:** Wer Überstunden macht, geht öfter.
2. **XAI zeigt, worauf das Modell schaut:** Das Modell achtet am stärksten auf Überstunden.
3. **Echte Ursachen sind damit nicht bewiesen.** Dafür bräuchte HR zum Beispiel Exit-Interviews oder Umfragen.

Darum formulieren wir die Empfehlungen als **Hypothesen mit Prüfauftrag**. Die Tabelle ist ein **Entwurf zum Diskutieren**:

| Befund | Mögliche Maßnahme | Was HR zuerst prüfen sollte |
|---|---|---|
| Überstunden: 30,5 % gegenüber 10,4 %, global wichtigstes Merkmal | Arbeitslast prüfen, Überstunden begrenzen oder ausgleichen, Personal in belasteten Rollen aufstocken (z. B. Laboranten: 50 % Kündigungen mit Überstunden) | Sind Überstunden der Grund, oder ein Zeichen für ein anderes Problem wie Unterbesetzung? |
| Erstes Jahr: 34,9 % | Besseres Onboarding, Mentoring, Gespräche nach 3, 6 und 12 Monaten | Exit-Gründe von Neulingen erfragen |
| Sales Reps: 39,8 % | Karrierepfade und Vergütung überprüfen | Liegt es an Gehalt, Druck oder fehlender Perspektive? |
| Vielreisende: 24,9 % | Reiserichtlinie überarbeiten, Rotation, Remote-Optionen | Umfrage unter Vielreisenden |
| Modell: 64 % Recall, 35 % Precision | Als Frühwarnsystem auf Gruppenebene nutzen, **nicht** für Entscheidungen über einzelne Personen. Vorher mit neuen, echten Daten nachtesten. | Datenschutz und Fairness prüfen. Kündigungsgründe und -daten künftig systematisch erfassen. |

**Was lernt man aus dem PoC?**
- Die Daten erlauben eine brauchbare Frühwarnung.
- Die Erklärungen sind verlässlich, und das haben wir geprüft.
- Überstunden sind der klarste Ansatzpunkt.
- Für echte Ursachen braucht es zusätzliche Daten.

---

## Teil 9: Fragen, die der Tutor wahrscheinlich stellt

Zum Selbst-Abfragen: Antwort abdecken und erst selbst überlegen.

| Frage | Kurze Antwort |
|---|---|
| Was ist ein Hyperparameter? | Eine Einstellung, die man **vor** dem Lernen festlegt, zum Beispiel `class_weight` oder `max_iter`. Das Modell lernt sie nicht selbst. |
| Warum ist die Accuracy schlechter als die Baseline? | Die Baseline sagt immer „bleibt“ und hat so 84 % richtig, findet aber niemanden, der geht. Bei Ungleichgewicht zählen Recall, Precision und Average Precision mehr. |
| Wie habt ihr das Ungleichgewicht behandelt? | Stratifizierter Split und `class_weight="balanced"`. Keine Daten gelöscht, keine künstlichen erzeugt. |
| Warum kein Random Forest? | Wir haben Random Forest und XGBoost getestet. Die Logistic Regression hatte die beste Average Precision. |
| Warum LIME auf einem Modell, das man selbst lesen kann? | LIME ist vorgegeben. Und weil das Modell lesbar ist, konnten wir prüfen, dass LIME stimmt: alle 24 Gründe in dieselbe Richtung wie das Modell. |
| Wie zuverlässig ist LIME bei euch? | Stabil über 10 Wiederholungen, Richtungen stimmen mit dem Modell überein. Der lokale Fit ist nur mittel (≈ 0,3), deshalb Richtung statt genauer Zahlen. |
| Was ist die globale Methode? | Permutation Feature Importance: Spalte durcheinanderwürfeln und messen, wie viel schlechter das Modell wird. SP-LIME ist nur ein Gegencheck. |
| Warum unterscheiden sich lokal und global? | Global zählt der Durchschnitt über alle Personen. Bei einer einzelnen Person kann ein anderes Merkmal dominieren, siehe Grenzfall #2068 (Jobrolle). |
| Warum ist JobLevel = 1 ein Grund zu bleiben? | Das steckt im Modell, nicht in LIME. JobLevel, Einkommen und Erfahrung hängen eng zusammen, das Modell teilt den Effekt untereinander auf. Nicht allein interpretieren. |
| Beweist das, dass Überstunden Kündigungen verursachen? | Nein. Daten zeigen einen Zusammenhang, XAI zeigt, worauf das Modell schaut. Für Ursachen braucht HR z. B. Exit-Interviews. |
| Würdet ihr das Modell für Entscheidungen über Personen nutzen? | Nein. Zu viele Fehlalarme (nur jeder dritte stimmt). Als Frühwarnsystem auf Gruppenebene ja. |
| Was passiert, wenn man die Schwelle ändert? | Höhere Schwelle: weniger Alarme, aber mehr Übersehene. Von 0,50 auf 0,60 fallen 99 Alarme weg, davon 86 Fehlalarme und 13 echte Treffer (gemessen in der Kreuzvalidierung). |
