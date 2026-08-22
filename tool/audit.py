"""F6b - the audit: which 3rd job skills actually work under pre-renewal.

Importing the skills makes them APPEAR and be LEARNABLE. Whether they DO
anything is another matter: their implementation lives in src/, and there are
650 #ifdef RENEWAL blocks in there. If the only branch implementing a skill
does not compile under pre-re, the skill gets cast and nothing happens, or it
hits for zero.

Since src/ is not touched (rule 0 of the design), the deliverable is the LIST.

Method
------
src/map/ is walked while tracking the preprocessor state (nesting included) and
every line is classified by whether it compiles:

    always        outside any RENEWAL guard
    renewal_only  inside #ifdef RENEWAL, or the #else of an #ifndef RENEWAL
    prere_only    inside #ifndef RENEWAL, or the #else of an #ifdef RENEWAL

Then, for each imported skill, its mentions are examined:

    OK       it has mentions that always compile (or prere_only ones)
    BROKEN   ALL of its mentions are in renewal_only branches
    DATA     it is not mentioned in src/ beyond the enum constant: it is purely
             data-driven and depends only on the yml

The enum declaration in skill.hpp is excluded from the count: it always exists
and only reserves the id, it implements nothing.

Usage:
    python audit.py --repo D:\\rathena                    # report to stdout
    python audit.py --repo D:\\rathena -o audit.md
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lang
from dbfile import read_entries

# The tool lives outside the server: the rAthena is always given with --repo.
REPO = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(REPO, "src", "map")
IMPORTED = os.path.join(REPO, "db", "import", "skills_3rd_re.yml")
TREE_FILE = os.path.join(REPO, "db", "import", "skill_tree_re.yml")


def set_repo(path: str) -> None:
    """Point the audit at another copy of rAthena."""
    global REPO, SRC, IMPORTED, TREE_FILE
    REPO = os.path.abspath(path)
    SRC = os.path.join(REPO, "src", "map")
    IMPORTED = os.path.join(REPO, "db", "import", "skills_3rd_re.yml")
    TREE_FILE = os.path.join(REPO, "db", "import", "skill_tree_re.yml")


# Guards that depend on the mode. RENEWAL itself is the one that matters; the
# others are sub-defines that are also off on this server.
RENEWAL_MACROS = {"RENEWAL", "RENEWAL_CAST", "RENEWAL_DROP", "RENEWAL_EXP",
                  "RENEWAL_LVDMG", "RENEWAL_ASPD", "RENEWAL_STAT"}

IFDEF = re.compile(r"^\s*#\s*ifdef\s+(\w+)")
IFNDEF = re.compile(r"^\s*#\s*ifndef\s+(\w+)")
IF_DEFINED = re.compile(r"^\s*#\s*if\s+(.*)$")
ELIF = re.compile(r"^\s*#\s*elif\b")
ELSE = re.compile(r"^\s*#\s*else\b")
ENDIF = re.compile(r"^\s*#\s*endif\b")

# A skill constant: uppercase, with an underscore, at least one digit/letter.
SKILL_TOKEN = re.compile(r"\b([A-Z][A-Z0-9]*_[A-Z0-9_]+)\b")

ALWAYS, RENEWAL_ONLY, PRERE_ONLY, ENUM = "always", "renewal_only", "prere_only", "enum"


def _macro_of(expression: str) -> str | None:
    """The RENEWAL macro involved in a simple '#if defined(X)'."""
    match = re.search(r"defined\s*\(?\s*(\w+)", expression)
    if match and match.group(1) in RENEWAL_MACROS:
        return match.group(1)
    return None


def scan_source() -> dict[str, dict[str, int]]:
    """Mentions of each constant, by branch kind."""
    hits: dict[str, dict[str, int]] = {}
    for root, _dirs, files in os.walk(SRC):
        for filename in sorted(files):
            if not filename.endswith((".cpp", ".hpp")):
                continue
            path = os.path.join(root, filename)
            # stack of (state, is_renewal_guard); state: 1 = renewal branch,
            # -1 = pre-re branch, 0 = irrelevant
            stack: list[tuple[int, bool]] = []
            for line in open(path, encoding="utf-8", errors="replace"):
                match = IFDEF.match(line)
                if match:
                    is_renewal = match.group(1) in RENEWAL_MACROS
                    stack.append((1 if is_renewal else 0, is_renewal))
                    continue
                match = IFNDEF.match(line)
                if match:
                    is_renewal = match.group(1) in RENEWAL_MACROS
                    stack.append((-1 if is_renewal else 0, is_renewal))
                    continue
                match = IF_DEFINED.match(line)
                if match:
                    macro = _macro_of(match.group(1))
                    negated = "!" in match.group(1).split("defined")[0]
                    stack.append((-1 if negated else 1, True) if macro
                                 else (0, False))
                    continue
                if ELSE.match(line) or ELIF.match(line):
                    if stack:
                        state, is_renewal = stack[-1]
                        stack[-1] = (-state if is_renewal else 0, is_renewal)
                    continue
                if ENDIF.match(line):
                    if stack:
                        stack.pop()
                    continue

                if any(s == 1 for s, _ in stack):
                    bucket = RENEWAL_ONLY
                elif any(s == -1 for s, _ in stack):
                    bucket = PRERE_ONLY
                else:
                    bucket = ALWAYS
                # The enum declaration only reserves the id.
                is_enum = (filename == "skill.hpp" and "=" not in line
                           and "," in line and "(" not in line)
                for token in SKILL_TOKEN.findall(line):
                    counts = hits.setdefault(token, {ALWAYS: 0, RENEWAL_ONLY: 0,
                                                     PRERE_ONLY: 0, ENUM: 0})
                    counts[ENUM if is_enum else bucket] += 1
    return hits


def learnable_skills() -> dict[str, list[str]]:
    """Skill -> the jobs that learn it, per the imported 3rd job trees.

    This is the scope that matters. Auditing only the entries the tool put into
    skill_db would be looking where the problem is not: db/pre-re/skill_db.yml
    ALREADY carries the full definition of almost every 3rd job skill
    (RK_SONICWAVE comes with MaxLevel 10, Type, Range...). What pre-re was
    missing was the TREE, i.e. no job could learn them.

    So what gets audited is what a 3rd job character can really learn.
    """
    if not os.path.exists(TREE_FILE):
        print(f"{TREE_FILE} is missing: run convert.py first", file=sys.stderr)
        sys.exit(1)
    out: dict[str, list[str]] = {}
    job = None
    for line in open(TREE_FILE, encoding="utf-8", errors="replace"):
        match = re.match(r"^  - Job:\s*(\S+)\s*$", line)
        if match:
            job = match.group(1)
            continue
        match = re.match(r"^      - Name:\s*(\S+)\s*$", line)
        if match and job:
            out.setdefault(match.group(1), []).append(job)
    return out


def skill_levels() -> dict[str, int]:
    """Each skill's effective MaxLevel, looking at pre-re and the overlay."""
    out: dict[str, int] = {}
    for path in (os.path.join(REPO, "db", "pre-re", "skill_db.yml"), IMPORTED):
        if not os.path.exists(path):
            continue
        for _skill_id, entry in read_entries(path)[1].items():
            name = entry.fields.get("Name")
            if name:
                out[name] = entry.get_int("MaxLevel")
    return out


# Constant prefix -> 3rd job class, used to group the report.
FAMILIES = {
    "RK_": "Rune Knight", "GC_": "Guillotine Cross", "AB_": "Arch Bishop",
    "WL_": "Warlock", "RA_": "Ranger", "NC_": "Mechanic",
    "SC_": "Shadow Chaser", "LG_": "Royal Guard", "SR_": "Sura",
    "WM_": "Minstrel/Wanderer", "SO_": "Sorcerer", "GN_": "Genetic",
    "KO_": "Kagerou/Oboro", "RL_": "Rebellion", "SJ_": "Star Emperor",
    "SP_": "Soul Reaper", "SU_": "Summoner (Doram)",
    "NV_": "Novice/expanded", "ALL_": "shared", "MH_": "Homunculus S",
    "EL_": "Elemental",
}


def family(name: str) -> str:
    for prefix, label in FAMILIES.items():
        if name.startswith(prefix):
            return label
    return lang.t("audit.family.other")


def main():
    parser = argparse.ArgumentParser(
        description="Audit which 3rd job skills work under pre-renewal.")
    parser.add_argument("-o", "--out", metavar="FILE",
                        help="write the report to a file")
    parser.add_argument("--repo", metavar="PATH", required=True,
                        help="root of the rAthena to audit")
    parser.add_argument("--lang", choices=list(lang.LANGS),
                        help="report language (default: the system's)")
    args = parser.parse_args()
    lang.use(args.lang)
    t = lang.t

    set_repo(args.repo)

    hits = scan_source()
    learnable = learnable_skills()
    levels = skill_levels()

    broken, symmetric, refined, working, data_driven, undefined = \
        [], [], [], [], [], []
    for name in sorted(learnable):
        counts = hits.get(name, {ALWAYS: 0, RENEWAL_ONLY: 0, PRERE_ONLY: 0,
                                 ENUM: 0})
        implemented = counts[ALWAYS] + counts[RENEWAL_ONLY] + counts[PRERE_ONLY]
        jobs = len(learnable[name])
        top = levels.get(name)
        if top is None:
            undefined.append((name, jobs))
        elif implemented == 0:
            data_driven.append((name, top, jobs))
        elif counts[ALWAYS] == 0 and counts[PRERE_ONLY] == 0:
            broken.append((name, top, jobs, counts[RENEWAL_ONLY]))
        elif counts[RENEWAL_ONLY] > 0 and counts[PRERE_ONLY] > 0:
            # Each mode brings ITS own implementation. That is normal and fine.
            symmetric.append((name, top, jobs, counts[RENEWAL_ONLY],
                              counts[PRERE_ONLY]))
        elif counts[RENEWAL_ONLY] > 0:
            refined.append((name, top, jobs, counts[RENEWAL_ONLY],
                            counts[ALWAYS]))
        else:
            working.append((name, top, jobs))

    out = [f"# {t('audit.title')}", "", t("audit.intro"), "",
           t("audit.scope"), "",
           t("audit.count", n=len(learnable)), "",
           f"| {t('audit.col.result')} | {t('audit.col.skills')} | "
           f"{t('audit.col.meaning')} |", "|---|---|---|",
           f"| **{t('audit.broken')}** | **{len(broken)}** | "
           f"{t('audit.broken.meaning')} |",
           f"| {t('audit.symmetric')} | {len(symmetric)} | "
           f"{t('audit.symmetric.meaning')} |",
           f"| {t('audit.refined')} | {len(refined)} | "
           f"{t('audit.refined.meaning')} |",
           f"| {t('audit.working')} | {len(working)} | "
           f"{t('audit.working.meaning')} |",
           f"| {t('audit.data')} | {len(data_driven)} | "
           f"{t('audit.data.meaning')} |",
           f"| {t('audit.undefined')} | {len(undefined)} | "
           f"{t('audit.undefined.meaning')} |", "",
           t("audit.note"), ""]

    def table(title, note, rows, columns, formatter):
        block = [f"## {title}", "", note, ""]
        by_family: dict[str, list] = {}
        for row in rows:
            by_family.setdefault(family(row[0]), []).append(row)
        for name in sorted(by_family, key=lambda k: -len(by_family[k])):
            block += [f"### {name} ({len(by_family[name])})", "",
                      "| " + " | ".join(columns) + " |",
                      "|" + "---|" * len(columns)]
            block += [formatter(row) for row in sorted(by_family[name])]
            block.append("")
        return block

    if broken:
        out += table(t("audit.broken.title"), t("audit.broken.note"), broken,
                     [t("audit.col.skill"), "MaxLevel", t("audit.col.jobs"),
                      t("audit.col.renewalmentions")],
                     lambda r: f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} |")
    if symmetric:
        out += table(t("audit.symmetric.title"), t("audit.symmetric.note"),
                     symmetric,
                     [t("audit.col.skill"), "MaxLevel", t("audit.col.jobs"),
                      "renewal-only", "prere-only"],
                     lambda r: f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")
    if refined:
        out += table(t("audit.refined.title"), t("audit.refined.note"), refined,
                     [t("audit.col.skill"), "MaxLevel", t("audit.col.jobs"),
                      "renewal-only", t("audit.col.always")],
                     lambda r: f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")
    if undefined:
        out += [f"## {t('audit.undefined.title')}", "",
                t("audit.undefined.note"), "",
                f"| {t('audit.col.skill')} | {t('audit.col.jobs')} |",
                "|---|---|"]
        out += [f"| `{name}` | {jobs} |" for name, jobs in undefined]
        out.append("")

    out += [f"## {t('audit.rest.title')}", "",
            t("audit.rest.working", n=len(working)),
            t("audit.rest.data", n=len(data_driven)), ""]

    text = "\n".join(out)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
