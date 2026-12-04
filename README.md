# Library Skills

Claude-Skills aus der Bibliothek von [Why So Curious](https://why-so-curious.com/library/). Thomas Hefke liest seit über 1.800 Tagen jeden Tag und markiert, was hängen bleibt. Zu vielen Themen hat er die Markierungen aus allen Büchern zu einer Themenseite verdichtet. Jeder Skill hier ist die Arbeitsfassung einer Themenseite: Regeln im Imperativ, jede mit ihrem Buch, dazu belegte Zahlen und die Grenzen des Materials.

Die Regeln kommen aus Markierungen in den Büchern selbst. Die Zitate dazu stehen auf der Themenseite, die jeder Skill verlinkt.

## Skills

<!-- skills:start -->
| Skill | Thema | Regeln | Bücher |
|---|---|---|---|
| `hook-playbook` | [Hook-Playbook: Winkel, Formeln, Filter](https://why-so-curious.com/library/themen/hook-playbook/) | 22 | 13 |
| `goldene-regeln-copywriting` | [Die goldenen Regeln des Copywritings](https://why-so-curious.com/library/themen/goldene-regeln-copywriting/) | 16 | 8 |
| `sales-handwerk-closing` | [Sales-Handwerk & Closing](https://why-so-curious.com/library/themen/sales-handwerk-closing/) | 19 | 15 |
<!-- skills:ende -->

## Installieren

In Claude Code:

```
/plugin marketplace add thefke/library-skills
/plugin install library-skills@why-so-curious-library
```

In Claude (App und Web): den Ordner eines Skills, etwa `hook-playbook/`, als ZIP packen und unter Einstellungen, Skills hochladen.

## Beispiel

„Schreib mir Hooks für ein Reel über meine Website-Bewertung. Nimm das hook-playbook.“

## Woher der Inhalt kommt

Die Skills entstehen in der Bibliothek von Thomas Hefke und werden mit `tools/export.py` hierher exportiert. Persönliche Teile, etwa eigene Erfahrungen mit einer Regel, bleiben dabei draußen. Welche Skills öffentlich sind, steht in `tools/export.json`.

```
python3 tools/export.py --quelle ../wsc-library
python3 tools/export.py --quelle ../wsc-library --pruefen
```

## Rechte

Regeln und Verdichtung: Thomas Hefke, CC BY 4.0. Die Bücher gehören ihren Autorinnen und Autoren. Lesen lohnt sich trotzdem: Jede Themenseite verlinkt auf die Notizen zu jedem Buch.
