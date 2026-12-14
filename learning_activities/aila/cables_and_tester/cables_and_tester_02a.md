### Information

**Bereite dich vor, damit du später AILA alles gut erklären kannst**

Nachdem wir das Problem verstanden haben, ist der nächste Schritt, dieses in kleinere, überschaubare Teile zu zerlegen. Diese Fähigkeit wird im Computational Thinking als Dekomposition bezeichnet. Wir benötigen diese Fähigkeit fast immer, wenn wir ein Problem bearbeiten.

Dazu ein Beispiel: Wenn dein Fahrrad nicht funktioniert, untersuchst du nicht das ganze Fahrrad auf einmal. Stattdessen überprüfst du einzelne Bereiche wie die Bremsen, die Reifen, die Kette und die Schaltung. Genauso zerlegen wir auch das „Kabel und Tester”-Problem in kleinere Teilprobleme, um es Schritt für Schritt lösen zu können.

**Wie lässt sich das „Kabel und Tester”-Problem in kleinere Teile zerlegen?**

![Kabel und Tester](./figures/image3.png){width=760}

Wir können das Problem zerlegen, indem wir zunächst die verschiedenen Bestandteile des Problems getrennt betrachten (Dekomposition). Dazu müssen wir herausfinden:

A. welche Ressourcen verfügbar sind,

B. welche Regeln und Einschränkungen gelten,

C. welche Ergebnisse in einer Testrunde möglich sind und was sie bedeuten.

Überlege dir zunächst, wie du A, B und C beantworten würdest. Unten findest du dann die Lösungen.

<details>
<summary>A. Welche Ressourcen sind beim „Kabel und Tester”-Problem verfügbar? Beschreibe diese Ressourcen.</summary>

Lösung: Es stehen zwei Kabel und zwei Tester zur Verfügung. Die Kabel sind Leitungen, von denen genau eines defekt ist. Die Tester sind Geräte, die mit bis zu zwei Kabeln verbunden werden können und entweder  ON oder  OFF anzeigen.
</details>

<details>
<summary>B. Welche Regeln und Einschränkungen gibt es?</summary>

Lösung: Ein Kabel ist defekt. Jeder Tester kann mit bis zu zwei Kabeln verbunden werden. Man kann einen oder beide Tester nutzen. Es ist insgesamt nur eine Testrunde erlaubt, das heißt: die Kabel werden entsprechend dem Testplan angeschlossen und die Ergebnisse abgelesen. Der Testplan darf in der Testrunde nicht mehr verändert werden.
</details>

<details>
<summary>C. Welche Ergebnisse kann ein Tester zeigen, und was bedeuten diese Ergebnisse?</summary>

Lösung: Jeder verwendete Tester zeigt ein Ergebnis an.  ON bedeutet, dass alle angeschlossenen Kabel funktionieren.  OFF bedeutet bei einem angeschlossenen Kabel, dass dieses defekt ist. Wenn zwei Kabel angeschlossen werden und der Tester  OFF zeigt, weiß man, dass eines der angeschlossenen Kabel defekt ist. Allerdings kann der Tester nicht anzeigen, welches der beiden Kabel defekt ist.

An den Ergebnissen der Tester kann man in Verbindung mit dem Testplan herausfinden, welches Kabel defekt ist.
</details>
