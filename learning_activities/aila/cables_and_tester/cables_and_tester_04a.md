### Information

**Bereite dich vor, damit du später AILA alles gut erklären kannst**

Nun wird die Aufgabe etwas schwieriger. Wir haben drei Kabel und wieder zwei Tester A und B. Genau eines der drei Kabel ist defekt.

Für die Testrunde gelten wieder folgende Regeln:

- Tester A und Tester B werden jeweils einmal benutzt.
- Ein Kabel kann mit Tester A, mit Tester B, mit beiden Testern oder mit keinem Tester verbunden werden.
- Der gesamte Testplan wird **vor Beginn** der Testrunde festgelegt. Das bedeutet: Schon vorher steht fest, welche Kabel mit Tester A und welche mit Tester B geprüft werden. Erst danach beginnt die Testrunde. Zuerst wird Tester A verwendet, anschließend Tester B.
- Während der Testrunde darf der Testplan **nicht** mehr verändert werden. Die Kabel an Tester B dürfen also nicht abhängig davon ausgewählt werden, was Tester A angezeigt hat. Stell dir den Testplan wie eine fertige Versuchsanleitung vor: Eine andere Person bekommt die Anleitung und führt genau die dort beschriebenen Schritte aus. Sie darf während der Testrunde nichts mehr verändern.

Aus der vorherigen Aufgabe kennen wir: Je nachdem, welches Kabel defekt ist, müssen die Tester etwas anderes anzeigen. Nur so können wir erkennen, welches Kabel defekt ist. Überlege nun, wie du bei drei Kabeln vorgehen kannst.

![Kabel und Tester](./figures/image14.png){width=760}

**Überlege dir zunächst, wie du A, B und C beantworten würdest. Unten findest du dann die Lösungen.**

A. Müssen alle drei Kabel mit einem Tester verbunden werden? Begründe deine Antwort.

B. Um den Testplan zu erstellen, überlege vorab: Wie viele Tester müssen genutzt werden?

C. Erstelle einen Testplan, mit dem man in einer Testrunde herausfinden kann, welches der drei Kabel defekt ist.

<details>
<summary>A. Müssen alle drei Kabel mit einem Tester verbunden werden? Begründe deine Antwort.</summary>

Lösung: Es müssen nur zwei der drei Kabel getestet werden. Ein Kabel bleibt bewusst ungetestet. Warum? Zeigen zum Beispiel beide Tester  ON, funktionieren die beiden Kabel. Das nicht angeschlossene Kabel muss daher defekt sein. Zeigt z.B. Tester A  ON und Tester B  OFF, dann wissen wir bereits, dass das Kabel an Tester B defekt ist.
</details>

<details>
<summary>B. Um den Testplan zu erstellen, überlege vorab: Wie viele Tester müssen genutzt werden?</summary>

Lösung: Es müssen beide Tester (Tester A und Tester B) genutzt werden. Mit nur einem Tester lassen sich drei mögliche defekte Kabel nicht eindeutig unterscheiden.
</details>

<details>
<summary>C. Erstelle einen Testplan, mit dem man in einer Testrunde herausfinden kann, welches der drei Kabel defekt ist.</summary>

Lösung: Ein effizienter Testplan wäre: Kabel 1 wird an Tester A angeschlossen, Kabel 2 an Tester B. Kabel 3 wird nicht getestet.

![Kabel und Tester](./figures/image15.png){width=760}
</details>

D. Die Ergebnisse des Testplans auswerten.

Du hast nun einen Testplan entwickelt, mit dem du das defekte Kabel identifizieren kannst. Im nächsten Schritt geht es darum, die Ergebnisse der beiden Tester auszuwerten.

Je nachdem, welches Kabel defekt ist, zeigen die Tester unterschiedliche Ergebniskombinationen an. Anhand dieser Kombinationen und des Testplans kannst du herausfinden, welches Kabel defekt ist.

Wir haben auch hier ein logisches **Zuordnungsmuster**: Testplan + Ergebniskombination  geben Rückschluss auf das defekte Kabel

Überlege, welches Kabel bei den jeweiligen ON/OFF-Kombinationen das defekte ist.

| Tester A mit Kabel 1 zeigt | Tester B mit Kabel 2 zeigt | Überlege: Welches Kabel ist defekt? |
| --- | --- | --- |
| ON | ON |  |
| OFF | ON |  |
| ON | OFF |  |

<details>
<summary>Lösung</summary>

Lösung: ON/ON Kabel 3, OFF/ON Kabel 1, ON/OFF Kabel 2

- ON/ON  Kabel 1 und Kabel 2 funktionieren. Da genau ein Kabel defekt ist, muss das ungetestete Kabel 3 defekt sein.
- OFF/ON  Tester A zeigt OFF, daher ist das an Tester A angeschlossene Kabel 1 defekt.
- ON/OFF  Tester B zeigt OFF, daher ist das an Tester B angeschlossene Kabel 2 defekt.

Mit diesem Testplan lässt sich also für jede mögliche Ergebniskombination eindeutig feststellen, welches Kabel defekt ist. Wichtig: Man könnte auch andere Testpläne erstellen, z.B. Kabel 1 ungeprüft lassen.
</details>
