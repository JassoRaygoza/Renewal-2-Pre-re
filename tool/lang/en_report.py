"""English text for the generated markdown report."""

TEXTS = {
    "report.title": "renewal2prere - conversion report",
    "report.dryrun": "> **DRY RUN.** This report says what it WOULD do. "
                     "Nothing has been written to the server.",

    "report.plan.title": "Plan applied",
    "report.plan.intro": "Changes active in this run. Anything not listed was "
                         "deliberately left out.",
    "report.plan.rule": "rule",
    "report.plan.change": "change",
    "report.plan.changed": "Parameters moved away from their default:",
    "report.plan.param": "parameter",
    "report.plan.value": "value",
    "report.plan.default": "default",

    # ----------------------------------------------------------------- items
    "report.items.title": "Items",
    "report.items.total": "- entries in db/re/: **{n}**",
    "report.items.kept": "- already in pre-re, left untouched: **{n}**",
    "report.items.imported": "- renewal-only, imported: **{n}**",
    "report.col.conversion": "conversion",
    "report.col.entries": "entries",
    "report.items.r3": "Defense rescaled (R3)",
    "report.items.r1w": "WeaponLevel 5 -> 4 (R1)",
    "report.items.r1a": "ArmorLevel 2 -> 1 (R1)",
    "report.items.r8": "AegisName renamed (R8)",
    "report.items.r15": "weapon MATK rescued into `bonus bMatk` (R15)",
    "report.items.r16": "`bonus bAtkRate` translated to `bAddClass` (R16)",
    "report.items.split": "Split by file",
    "report.col.file": "file",
    "report.col.items": "items",

    # -------------------------------------------------------------- monsters
    "report.mobs.title": "Monsters",
    "report.mobs.kept": "- already in pre-re, stats untouched: **{n}**",
    "report.mobs.imported": "- renewal-only, imported: **{n}**",
    "report.mobs.notimported": "- renewal-only, **not imported**: {n} "
                               "(monster import was off in this plan)",
    "report.mobs.r2": "Defense rescaled (R2)",
    "report.mobs.r6": "MagicDefense clamped (R6)",
    "report.mobs.r4": "Attack/Attack2 reinterpreted (R4)",
    "report.mobs.matk": "MATK dropped, no physical attack",
    "report.mobs.r17": "Resistance/MagicResistance dropped (R17)",
    "report.mobs.r7": "pre-re monsters receiving new drops (R7)",

    # ----------------------------------------------------------------- drops
    "report.drops.title": "Merged drops (R7)",
    "report.drops.intro": "Only the items pre-re did not already give are "
                          "added. See `rules.merge_drops`.",
    "report.drops.new": "new drops added",
    "report.drops.dupes": "skipped as duplicates (same item, different rate)",
    "report.drops.capped": "skipped over the MAX_MOB_DROP={cap} cap",
    "report.drops.remapped": "`Item:` references remapped (R9)",
    "report.drops.renamed":
        "Items renewal renamed while pre-re keeps the old name: **{n}**. "
        "References to those names are rewritten to the pre-re name.",

    # ------------------------------------------------------------- 3rd class
    "report.jobs.title": "3rd jobs (F6)",
    "report.jobs.intro":
        "Only entries pre-re does not have. Job aliases are compared "
        "**normalised**: pre-re writes `Supernovice` and renewal "
        "`Super_Novice` for the same job.",
    "report.col.table": "table",
    "report.col.inprere": "in pre-re",
    "report.col.inrenewal": "in renewal",
    "report.col.importedf": "imported",
    "report.jobs.skills":
        "Of those {total} skills, {new} have a brand new id and **{gaps} fill "
        "a gap** (R10): pre-re reserved the id with a 4-line shell, no type "
        "and no damage formula, so the skill loaded but did nothing.",
    "report.jobs.tree":
        "Tree trimming (R11): **{levels}** levels and {reqs} requirements "
        "brought down to each skill's real maximum, for the ones pre-re "
        "deliberately defines with fewer levels (KO_*, RL_*...).",
    "report.jobs.r12":
        "skill -> `sc_type` link restored (R12): **{n}** skills in "
        "`db/import/skills_status_re.yml`. pre-re defines them fully but "
        "without the `Status` field, so `skill_get_sc` returned `SC_NONE` "
        "(-1): some printed *Invalid status change (-1)!* to the console and "
        "others burned the SP and the cast doing nothing. Gaps only: "
        "`RG_RAID` and `MH_STEINWAND`, where pre-re has a different `Status` "
        "on purpose, are left alone.",
    "report.col.skill": "skill",
    "report.col.more": "and {n} more",
    "report.jobs.r13":
        "Remaining mechanical gaps (R13): **{n}** skills in "
        "`db/import/skills_mechanics_re.yml`. Without `Type` a skill comes in "
        "as `BF_NONE` and does not hit; without `TargetType` it cannot be "
        "cast; without `Unit` a ground skill places nothing. **Gaps only**: "
        "whatever pre-re already carries is left alone, and so are the "
        "timings (`Cooldown`, `CastTime`, `AfterCastActDelay`) -- their "
        "absence means pre-re imposes no such limit, and filling them in "
        "would be changing the balance. `FixedCastTime` is skipped for a "
        "different reason: without `RENEWAL_CAST` the parser does not even "
        "read it.",
    "report.col.field": "field filled",
    "report.col.skills": "skills",
    "report.col.fields": "fields",
    "report.jobs.r14":
        "Cast routing fixed (R14): **{n}** skills in "
        "`db/import/skills_casttype_re.yml`. `skill_get_casttype` "
        "(skill.cpp:301-321) uses `TargetType` + `NoDamage` to decide which "
        "`castend*` a skill goes to, and all three `SkillImpl` methods are "
        "**no-ops**. These pointed at one their class does not override: they "
        "ate the cast, the SP and the delay doing nothing. Hand-checked "
        "table, not a rule.",
    "report.col.was": "pre-re",
    "report.col.becomes": "becomes",
    "report.jobs.tables":
        "Job tables (blocks with a `Jobs:` sub-map; the **mixed** ones carry "
        "pre-re and renewal-only jobs at once, and get pruned instead of "
        "copied whole):",
    "report.col.jobsinprere": "jobs in pre-re",
    "report.col.blocks": "blocks imported",
    "report.col.pruned": "of those, pruned",
    "report.jobs.statpoint":
        "`statpoint.yml` is **not** imported: pre-re already covers levels "
        "1..275, the same ones renewal does.",

    # ------------------------------------------------------------- databases
    "report.bases.title": "Databases copied as-is",
    "report.bases.intro":
        "Renewal defines them but the root file imports them with `Mode: "
        "Renewal`, so under pre-re they never loaded. See `passthrough.py`.",

    # ---------------------------------------------------------------- spawns
    "report.spawns.title": "Spawns",
    "report.spawns.loaded": "- renewal spawn files loaded: **{n}**",
    "report.spawns.disabled":
        "- pre-re files switched off (renewal covers their maps): **{n}**",
    "report.spawns.untouched":
        "- pre-re files left alone (renewal does not cover them): **{n}**",
    "report.spawns.rescued":
        "- spawn lines rescued: **{lines}** across {maps} maps renewal does "
        "not cover",
    "report.spawns.wiring": "- wiring: {what}",
    "report.spawns.notwritten": "not written (dry run)",
    "report.spawns.layer.loaded":
        "- renewal files loaded: **{n}** (covering {maps} maps)",
    "report.spawns.layer.disabled":
        "- pre-re exclusive files switched off: **{n}**",
    "report.spawns.layer.untouched": "- pre-re exclusive files left alone: {n}",
    "report.spawns.layer.rescued":
        "- lines rescued: {lines} across {maps} maps",
    "report.spawns.layer.shared":
        "The shared directory is left alone: it loads in both modes and "
        "renewal is designed to live alongside it.",
    "report.spawns.brasilis":
        "Brasilis switched back on: **{n}** files (town, warps, entrance from "
        "alberta and guide). No quests.",
    "report.spawns.brasilis.missing": "Not found: ",
    "report.spawns.withscript":
        "Files switched off that carry script logic (check their renewal "
        "counterpart has it too):",
    "report.spawns.lines": "lines",

    # ---------------------------------------------------------------- extras
    "report.extras.title": "Server extras",

    # ---------------------------------------------------------------- sample
    "report.sample.title": "{what} - sample conversions (first 15 of {total})",
    "report.col.id": "id",
    "report.col.name": "name",
    "report.col.renewal": "renewal",
    "report.col.prere": "pre-re",
}
