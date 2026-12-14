### Information

**Bereite dich vor, damit du später AILA alles gut erklären kannst**

In dieser Aufgabe wird das Problem komplexer: Du lernst, wie die bereits bekannten Regeln und Zusammenhänge bei vier Kabeln zusammenspielen und wie damit das defekte Kabel eindeutig identifiziert werden kann.

Wir betrachten folgendes Szenario mit vier Kabeln und zwei Testern (Tester A und Tester B):

![Kabel und Tester](./figures/image16.png){width=760}

Bevor wir beginnen, sehen wir uns noch einmal die Regeln an:

- Jeder Tester hat zwei Anschlüsse. Es können also ein **oder zwei** Kabel gleichzeitig an einen Tester angeschlossen werden.
- Ein Kabel **darf mit beiden Testern** geprüft werden. Zum Beispiel kann Kabel 1 bei der Prüfung mit Tester A und später auch bei der Prüfung mit Tester B angeschlossen sein.
- Der gesamte Testplan wird **vor Beginn** der Testrunde festgelegt. Das bedeutet: Schon vorher steht fest, welche Kabel mit Tester A und welche mit Tester B geprüft werden.
- Erst danach beginnt die Testrunde. Zuerst wird Tester A verwendet, anschließend Tester B. Tester A und Tester B werden also jeweils nur einmal verwendet.

Während der Testrunde darf der Testplan nicht mehr verändert werden. Die Kabel an Tester B dürfen also nicht abhängig davon ausgewählt werden, was Tester A angezeigt hat.

Wie bei den Beispielen zuvor gibt es mehrere mögliche Testpläne. Ein Testplan könnte so aussehen:

1) Kabel 4 bleibt ungetestet.
2) Kabel 1 und Kabel 2 werden an Tester A geprüft.
3) Danach wird Kabel 1 zusammen mit Kabel 3 an Tester B geprüft. 
Kabel 1 wird also zweimal geprüft.

Im Folgenden sehen wir uns diesen Testplan Schritt für Schritt an und überlegen, warum er Sinn macht.

Überlege dir zunächst, wie du A, B und C beantworten würdest. Unten findest du dann die Lösungen.

A. Warum kann Kabel 4 ungetestet bleiben?

B. Warum müssen zwei Kabel (in unserem Fall Kabel 1 und Kabel 2) an Tester A gemeinsam geprüft werden?

C. Warum wird danach Kabel 1 zusammen mit Kabel 3 an Tester B geprüft?

D. Können wir nun anhand der möglichen Ergebniskombinationen erkennen, ob der Testplan funktioniert?

|  | Tester A (mit Kabel 1 und 2) | Tester B (mit Kabel 3 und 1) | Defektes Kabel |
| --- | --- | --- | --- |
| E1 | OFF | ON |  |
| E2 | OFF | OFF |  |
| E3 | ON | OFF |  |
| E4 | ON | ON |  |

A. Schritt 1: Kabel 4 bleibt ungetestet. Warum ist das möglich?

![Kabel und Tester](./figures/image17.png){width=760}

<details>
<summary>Lösung</summary>

Lösung: Aus den vorherigen Problemszenarien mit zwei und drei Kabeln wissen wir bereits: Nicht jedes Kabel muss getestet werden. Ein Kabel kann ungetestet bleiben. Welches Kabel das ist, können wir frei wählen. Warum ist das möglich? Wenn in der Testrunde z.B. beide Tester anzeigen, dass Kabel 1, 2 und 3 funktionieren, wissen wir automatisch, dass Kabel 4 defekt sein muss.
</details>

B. Schritt 2: Zwei Kabel, in unserem Fall Kabel 1 und Kabel 2, werden an Tester A geprüft. Welchen Sinn macht das?

![Kabel und Tester](./figures/image18.png){width=760}

<details>
<summary>Lösung</summary>

Lösung: Wenn Kabel 4 ungetestet bleibt, müssen wir die Kabel 1, 2 und 3 überprüfen. Diese müssen auf die beiden Tester verteilt werden. Da jeder Tester zwei Anschlüsse besitzt, beginnen wir damit, zwei Kabel an den ersten Tester A anzuschließen.

Warum werden gleich zwei Kabel an Tester A geprüft? Wir müssen insgesamt drei Kabel testen. Würde Tester A nur ein Kabel prüfen, müsste Tester B die beiden übrigen Kabel gemeinsam prüfen. Dann könnten wir bei einem Defekt bei einem dieser Kabel nicht erkennen, welches defekt ist. Der Tester zeigt ja nur an, dass irgendeines der angeschlossenen Kabel defekt ist. Wir nutzen daher beide Anschlüsse von Tester A.
</details>

C. Schritt 3: Danach wird Kabel 1 zusammen mit Kabel 3 an Tester B geprüft. Welchen Sinn macht das?

![Kabel und Tester](./figures/image19.png){width=760}

<details>
<summary>Lösung</summary>

Lösung: Überlege zunächst: Warum muss Kabel 3 an Tester B angeschlossen werden? Kabel 3 ist eines der drei Kabel, die wir testen wollen, wurde aber mit Tester A noch nicht geprüft. Deshalb wird es an Tester B angeschlossen. Tester B hat aber zwei Anschlüsse. An den zweiten Anschluss kommt noch einmal Kabel 1.

Überlege nun: Warum wird Kabel 1 ein zweites Mal geprüft? Hier müssen wir noch einmal an Tester A denken. Er prüft Kabel 1 und Kabel 2 gemeinsam. Zeigt er OFF, wissen wir nur: Kabel 1 oder Kabel 2 ist defekt. Wir brauchen also noch zusätzliche Information, um die beiden Kabel unterscheiden zu können.

Man könnte nun denken: Dann warten wir einfach das Ergebnis von Tester A ab und entscheiden anschließend, welches Kabel wir mit Tester B prüfen. Das ist aber nicht möglich, da die Belegung sowohl von Tester A als auch von Tester B schon vor Beginn der Testrunde festgelegt sein muss.

So liefert Tester B später die zusätzliche Information, mit der wir Kabel 1 und Kabel 2 unterscheiden können – ohne den Testplan nachträglich zu verändern.

Tester B muss zwei Aufgaben gleichzeitig erfüllen: Er muss Kabel 3 prüfen und zusätzlich Kabel 1 oder Kabel 2 noch einmal prüfen, damit diese beiden voneinander unterschieden werden können.

**Unser fertiger Testplan lautet also:**

- Kabel 4 bleibt ungetestet.
- Verbinde Kabel 1 und Kabel 2 mit Tester A.
- Verbinde Kabel 3 und Kabel 1 mit Tester B.

Natürlich könnte man auch eine andere Kombination von Kabeln nutzen und beispielsweise Kabel 1 nicht testen. Wichtig ist immer, dass man bei dieser Anzahl von Kabeln zwei an jedem Tester überprüft.
</details>

<details>
<summary>D. Können wir nun anhand der möglichen Ergebniskombinationen erkennen, ob der Testplan funktioniert?</summary>

Lösung:

|  | Tester A (mit Kabel 1 und 2) | Tester B (mit Kabel 3 und 1) | Defektes Kabel |
| --- | --- | --- | --- |
| E1 | OFF | ON | Kabel 2 ist defekt. |
| E2 | OFF | OFF | Kabel 1 ist defekt. |
| E3 | ON | OFF | Kabel 3 ist defekt. |
| E4 | ON | ON | Kabel 4 ist defekt. |

Hier erkennen wir wieder ein Zuordnungsmuster: Je nachdem, welches Kabel defekt ist, entsteht eine andere Ergebniskombination aus ON und OFF. Dadurch können wir jeder Ergebniskombination eindeutig ein defektes Kabel zuordnen.
</details>
