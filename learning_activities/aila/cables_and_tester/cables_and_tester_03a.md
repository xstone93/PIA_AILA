### Information

**Bereite dich vor, damit du später AILA alles gut erklären kannst**

Nachdem wir das Problem mithilfe der Dekomposition in kleinere Teile zerlegt haben, beschäftigen wir uns nun mit der „Mustererkennung” bei Computational Thinking. Bei der Mustererkennung geht es darum, wiederkehrende Regeln, Strukturen, Ähnlichkeiten oder Zusammenhänge zu erkennen. Ein Muster ist eine wiederkehrende Regel, Struktur oder Beziehung, die sich in verschiedenen Fällen erkennen lässt.

Zur Wiederholung hier die wichtigsten Begriffe:

- OFF bedeutet, dass mindestens eines der mit dem Tester verbundenen Kabel defekt ist.
- ON bedeutet, dass alle mit dem Tester verbundenen Kabel funktionieren.
- Ergebniskombination - die Kombination der Anzeigen beider Tester nach einer Testrunde ( z.B. Tester A zeigt  ON und Tester B  OFF).
- Testplan – ein vorher festgelegter Plan, welche Kabel mit welchen Testern verbunden werden. Der Testplan darf während einer Testrunde nicht mehr verändert werden.
- Testrunde – die Durchführung des Testplans. Die im Testplan vorgesehenen Kabel werden an die jeweiligen Tester angeschlossen und die Ergebnisse abgelesen.

Wir nutzen wieder das Einstiegsszenario mit zwei Kabeln. Eines der zwei Kabel ist defekt. Deine Aufgabe ist es, einen Testplan zu erstellen, mit dem man nach nur einer Testrunde das defekte Kabel identifizieren kann. Es gibt **mehrere mögliche Testpläne**, um das defekte Kabel zu identifizieren.

Testplan 1:

![Kabel und Tester](./figures/image8.png){width=760}

Diesen Plan kennst du bereits. **Der Testplan lautet**: Verbinde ein Kabel (z.B. Kabel 1) mit einem Tester (z.B. Tester A). Um bei zwei Kabeln das defekte Kabel zu finden, reicht ein Tester aus. Dieser zeigt entweder  ON oder  OFF.

Testplan 2:

In unserem Einstiegsszenario sind wir davon ausgegangen, dass zwei Tester zur Verfügung stehen. Wir könnten auch beide Tester nutzen, um das defekte Kabel zu identifizieren. **Der Testplan lautet nun**: Verbinde Kabel 1 mit Tester A und Kabel 2 mit Tester B.

![Kabel und Tester](./figures/image11.png){width=760}

Denke daran: In der Testrunde wird der gesamte Testplan ausgeführt. Danach werden die Ergebnisse beider Tester gemeinsam betrachtet. Bei diesem Testplan können die beiden Tester unterschiedliche Ergebniskombinationen anzeigen:

| Tester A mit Kabel 1 | Tester B mit Kabel 2 | Defektes Kabel | Warum? |
| --- | --- | --- | --- |
| OFF | ON | Kabel 1 ist defekt. | Da Tester A OFF zeigt, ist Kabel 1 das defekte. |
| ON | OFF | Kabel 2 ist defekt. | Da Tester B OFF zeigt, ist Kabel 2 das defekte. |

Die Ergebniskombination der Tester hängt davon ab, welches Kabel defekt ist und wie die Kabel im Testplan mit den Testern verbunden sind. Kennt man den Testplan, kann man anhand der Ergebniskombination auf das defekte Kabel schließen.

Wir haben also ein logisches **Zuordnungsmuster** erkannt: Testplan + Ergebniskombination geben Rückschluss auf das defekte Kabel
