#!/usr/bin/env python3
"""Exportiert ausgewählte Bibliothek-Skills aus wsc-library in dieses öffentliche Repo.

Quelle sind die Skills, die wsc-library mit tools/sync_skills.py aus den Hubs baut
(plugins/bibliothek/skills/<name>/SKILL.md). Dieses Skript baut nichts neu. Es
nimmt die fertigen Skills, lässt alles Persönliche weg und schreibt sie hierher:

- Abschnitte „Aus der Praxis“ und „Echte Einwände“ fallen weg (eigene Erfahrung,
  Gespräche mit Zielkunden).
- Der Zusatz „Bei Thomas: …“ hinter einer Regel fällt weg.
- Der Auslöser „Nutzen, wenn Thomas …“ wird „Nutzen, wenn jemand …“.

Welche Skills öffentlich sind, steht in tools/export.json. Ein Skill kommt nur
hierher, wenn er dort steht.

Aufruf aus dem Repo-Root:
    python3 tools/export.py --quelle ../wsc-library
    python3 tools/export.py --quelle ../wsc-library --pruefen
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KONFIG = ROOT / "tools" / "export.json"
SITE = "https://why-so-curious.com/library/themen"
PRIVAT = ("## Aus der Praxis", "## Echte Einwände")
README_START = "<!-- skills:start -->"
README_ENDE = "<!-- skills:ende -->"

ANWENDEN = """## So arbeitest du mit diesem Skill

- Nenn die Quelle, wenn du mit einer Regel begründest.
- Erfinde keine Regel dazu. Eigene Ergänzungen kennzeichnest du als eigene.
- Übernimm Zahlen nur aus „Belegte Zahlen“, mit Quelle. Andere Zahlen sind kein Buchbeleg.
- Liegt eine Frage außerhalb der Grenzen, sag das, bevor du antwortest.
- Antworte in der Sprache des Nutzers."""


def lesen(quelle: Path, name: str) -> tuple[str, str, dict[str, str]]:
    pfad = quelle / "plugins" / "bibliothek" / "skills" / name / "SKILL.md"
    text = pfad.read_text(encoding="utf-8")
    m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", text)
    if not m or m.group(1).strip() != name:
        raise SystemExit(f"{pfad}: Frontmatter nicht wie erwartet")
    rumpf = text[m.end():]
    titel = re.search(r"^# (.+)$", rumpf, re.M).group(1).strip()
    abschnitte: dict[str, str] = {}
    for block in re.split(r"(?m)^(?=## )", rumpf):
        if block.startswith("## "):
            kopf = block.split("\n", 1)[0].strip()
            abschnitte[kopf] = block.strip()
    return m.group(2).strip(), titel, abschnitte


def oeffentlich(eintrag: dict, quelle: Path, version: str) -> str:
    name = eintrag["name"]
    ausloeser, titel, abschnitte = lesen(quelle, name)
    ausloeser = re.sub(r"\bwenn Thomas\b", "wenn jemand", ausloeser)
    if eintrag.get("keywords"):
        ausloeser += f" Stichworte: {eintrag['keywords']}."
    teile = []
    for kopf, block in abschnitte.items():
        if kopf in PRIVAT:
            continue
        block = re.sub(r" Bei Thomas: [^.\n]*\.", "", block)
        teile.append(block)
    rumpf = "\n\n".join(teile)
    if "Thomas" in rumpf or "Thomas" in ausloeser:
        raise SystemExit(f"{name}: Nach dem Export steht noch „Thomas“ im Skill. Prüfen, nichts geschrieben.")
    seite = f"{SITE}/{name}/"
    return f"""---
name: {name}
description: {json.dumps(ausloeser, ensure_ascii=False)}
license: CC-BY-4.0
metadata:
  author: Thomas Hefke
  version: "{version}"
  source: "{seite}"
---

# {titel}

Aus der Bibliothek von Thomas Hefke, Why So Curious. Jede Regel steht so in einem Buch, das er gelesen und markiert hat. Die Quelle steht dabei. Die Themenseite mit den Zitaten: {seite}

{ANWENDEN}

{rumpf}
"""


def marketplace(k: dict) -> str:
    namen = [s["name"] for s in k["skills"]]
    daten = {
        "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
        "name": k["marketplace"],
        "description": "Claude-Skills aus der Why-So-Curious-Bibliothek von Thomas Hefke. Jede Regel mit Buch.",
        "owner": {"name": k["owner"]},
        "metadata": {"version": k["version"]},
        "plugins": [{
            "name": k["plugin"],
            "description": "Skills aus der Why-So-Curious-Bibliothek: " + ", ".join(namen),
            "version": k["version"],
            "author": {"name": k["owner"], "url": k["homepage"]},
            "homepage": k["homepage"],
            "repository": k["repository"],
            "license": "CC-BY-4.0",
            "source": "./",
            "strict": False,
            "skills": [f"./{n}" for n in namen],
        }],
    }
    return json.dumps(daten, ensure_ascii=False, indent=2) + "\n"


def tabelle(k: dict, quelle: Path) -> str:
    zeilen = ["| Skill | Thema | Regeln | Bücher |", "|---|---|---|---|"]
    for s in k["skills"]:
        _, titel, abschnitte = lesen(quelle, s["name"])
        regeln = len(re.findall(r"(?m)^\d+\. ", abschnitte.get("## Regeln", "")))
        buecher = len(re.findall(r"(?m)^- ", abschnitte.get("## Quellen", "")))
        zeilen.append(f"| `{s['name']}` | [{titel}]({SITE}/{s['name']}/) | {regeln} | {buecher} |")
    return "\n".join(zeilen)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quelle", required=True, type=Path, help="Checkout von thefke/wsc-library")
    ap.add_argument("--pruefen", action="store_true", help="nichts schreiben, nur Abweichungen melden")
    a = ap.parse_args()
    k = json.loads(KONFIG.read_text(encoding="utf-8"))

    soll: dict[Path, str] = {ROOT / s["name"] / "SKILL.md": oeffentlich(s, a.quelle, k["version"]) for s in k["skills"]}
    soll[ROOT / ".claude-plugin" / "marketplace.json"] = marketplace(k)
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    vorne, rest = text.split(README_START, 1)
    _, hinten = rest.split(README_ENDE, 1)
    soll[readme] = f"{vorne}{README_START}\n{tabelle(k, a.quelle)}\n{README_ENDE}{hinten}"

    erlaubt = {s["name"] for s in k["skills"]}
    fremd = [p.parent.name for p in ROOT.glob("*/SKILL.md") if p.parent.name not in erlaubt]

    abweichend = [p for p, t in soll.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
    if a.pruefen:
        for p in abweichend:
            print(f"veraltet: {p.relative_to(ROOT)}")
        for n in fremd:
            print(f"nicht in export.json: {n}/")
        ok = not abweichend and not fremd
        print("alles aktuell" if ok else "nicht aktuell")
        return 0 if ok else 1
    for p in abweichend:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(soll[p], encoding="utf-8")
        print(f"geschrieben: {p.relative_to(ROOT)}")
    for n in fremd:
        print(f"Hinweis: {n}/ steht nicht in export.json und bleibt unangetastet. Von Hand löschen, wenn gewollt.")
    if not abweichend:
        print("alles aktuell")
    return 0


if __name__ == "__main__":
    sys.exit(main())
