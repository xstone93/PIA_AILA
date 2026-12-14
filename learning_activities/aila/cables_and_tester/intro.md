# Grundlegendes Szenario

![Kabel und Tester](./figures/image3.png){width=760}

Du hast zwei Kabel mit den Nummern 1 und 2. Genau eines der beiden Kabel ist defekt. Außerdem stehen dir zwei Tester A und B zur Verfügung.

An einen Tester können ein, zwei Kabel oder auch kein Kabel angeschlossen werden. Der Tester prüft, ob das angeschlossene Kabel oder die angeschlossenen Kabel funktionieren. Was sind mögliche Ergebnisse, wenn du ein Kabel mit einem Tester verbindest?

![Kabel und Tester](./figures/image4.png){width=760}

ON bedeutet bei einem angeschlossenen Kabel, dass dieses Kabel funktioniert.

OFF bedeutet bei einem angeschlossenen Kabel, dass dieses Kabel defekt ist.

Es ist auch möglich, zwei Kabel an einem Tester anzuschließen. Was sind mögliche Ergebnisse, wenn du zwei Kabel mit einem Tester verbindest?

![Kabel und Tester](./figures/image7.png){width=760}

OFF bedeutet bei zwei angeschlossenen Kabeln, dass eines der angeschlossenen Kabel defekt ist. Der Tester kann jedoch nicht erkennen, welches Kabel defekt ist.

ON bedeutet, dass alle mit dem Tester verbundenen Kabel funktionieren.

Wahrscheinlich hast du bereits erkannt, wie du das defekte Kabel herausfindest. Bei zwei Kabeln, von denen ein einziges defekt ist, müsstest du nur ein Kabel mit einem Tester verbinden.

Dein Testplan lautet also: Kabel 1 wird mit Tester A verbunden.

![Kabel und Tester](./figures/image8.png){width=760}

Zeigt der Tester  OFF, ist das defekte Kabel angeschlossen. Zeigt er  ON, funktioniert dieses Kabel und das nicht angeschlossene Kabel ist defekt. Im oberen Beispiel zeigt Tester A  OFF. Kabel 1 ist defekt.

Später wirst du für unterschiedlich schwierige Szenarien Testpläne entwickeln, mit denen du nach nur einer Testrunde feststellen kannst, welches Kabel defekt ist. Mit nur einer Testrunde ist gemeint: Der Testplan wird vorab erstellt und darf während der Testrunde nicht mehr verändert werden. Dies ist eine wichtige Bedingung für dieses Testverfahren.

**Wichtige Begriffe**

- Kabel – eine Leitung, die entweder funktioniert oder defekt ist.
- Tester – ein Gerät, das mit bis zu zwei Kabeln verbunden werden kann und entweder  ON oder  OFF anzeigt.
- ON – alle mit dem Tester verbundenen Kabel funktionieren.
- OFF – mindestens eines der mit dem Tester verbundenen Kabel ist defekt.
- Testplan – ein im Voraus festgelegter Plan, der angibt, welche Kabel an welche Tester angeschlossen sind. Der Testplan darf während einer Testrunde nicht mehr verändert werden.
- Testrunde – die Durchführung des Testplans. Die im Testplan vorgesehenen Kabel werden an die jeweiligen Tester angeschlossen und die Ergebnisse abgelesen.
- Ergebniskombination - die Kombination der Anzeigen beider Tester nach einer Testrunde ( z.B. Tester A zeigt  ON und Tester B  OFF).

Nach dieser Einführung in das Problemszenario geht es darum, dass du AILA, dem KI-Lernagenten, beibringst, solche Aufgaben zu lösen. 

Keine Sorge: Immer bevor du AILA eine Aufgabe erklärst, erhältst du genaue Informationen, um die Aufgabe zu verstehen.
