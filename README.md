# renewal2prere

Brings rAthena's **renewal** content to a **pre-renewal** server, by writing an
overlay layer into `db/import/`.

*[Léeme en español](README.es.md)*

**Guiding principle:** pre-renewal mechanics are not touched. Zero changes under
`src/`. All renewal content is adapted *in the data* so that it fits inside
those mechanics.

**Master rule:** whatever already exists in `db/pre-re/` is left **alone** — it
is already balanced. Only what exists solely in renewal gets converted.

---

## What you get

| | |
|---|---|
| **23,187** items | gear, headgear, costumes, cards, consumables — with their defense, level and magic power translated |
| **1,672** monsters | with their defense and damage translated to pre-re's formulas |
| **433** classic monsters | receiving renewal's new drops, without their stats being touched |
| **506** skills + **98** skill trees | the 3rd job classes exist, are reachable, and their skills actually work |
| **187** spawn files | renewal's spawns, warps and mapflags replacing pre-re's wherever they overlap |

Verified on a clean upstream rAthena: the map-server boots with **0 errors**,
and the audit reports **0 broken skills**.

## Requirements

- Python 3.10+
- PyYAML — *optional*, only for the post-conversion verification
  (`pip install pyyaml`)

Nothing else. No installation, no build step.

## Where this tool lives

**Outside the server, on purpose.** It is not installed inside the rAthena
folder and leaves no copy of itself there: it runs from wherever it is and
points at the server with `-Path` / `--repo`. That way the server's repository
holds only what was generated (`db/import/`, `npc/renewal2prere/`), not the
generator.

One copy of the tool serves any number of servers.

## Layout

```
Convert-Renewal2Prere.ps1   ← the launcher; the only thing you need to run
tool/                       ← the code
    renewal2prere.py          the program
    ui.py  plan.py  convert.py  rules.py  …
    lang/                     every word it can print, in en and es
    tests/                    test_rules.py, test_plan.py, test_lang.py
reports/                    ← what it produces
    last-report.md            what was converted, with the numbers
    third-job-audit.md        which 3rd job skills really work
    last-run.log              everything that went to the screen
```

## Usage

```powershell
.\Convert-Renewal2Prere.ps1              # the launcher
python tool\renewal2prere.py             # the same thing, directly
```

**It is three questions.** Anyone who wants the whole conversion answers three
things and is done:

1. **Which server?** The root folder of your rAthena — you can drag it in from
   the file explorer. It checks that it is one, and warns if `RENEWAL` is still
   switched on.
2. **What do you want to convert?** Four answers: *Everything* (recommended),
   *Content only*, *3rd job classes only*, or *Pick by hand*.
3. **Confirm.** How many changes, how many files, and across which blocks. From
   here you can list the files (`f`), tune the advanced values (`t`) or try a
   dry run first (`d`).

Then: tests, conversion, verification of what was written, audit, summary.

### Picking by hand

You pick **blocks**, not individual rules. Six blocks with one sentence each:

```
    1  [✓] Items and gear   6 changes
    2  [✓] Monsters and drops   7 changes
    3  [✓] 3rd job classes   6 changes
    4  [✓] Databases pre-re never loads   1 change
    5  [✓] Maps and spawns   4 changes
    6  [ ] Server extras   off
```

A number turns a whole block on or off. `open 3` opens that block and lets you
fine-tune it change by change; inside, `info 2` explains change 2 — what it
does, why, which files it writes and what can be tuned. Enter goes back.

Dependencies propagate both ways on their own: turning R12 on turns on the
skill import it needs, and turning the spawns off turns Brasilis off.

### Language

The interface, the reports and the audit all speak English and Spanish. The
system language is used by default; `--lang en` / `--lang es` forces it.

### Unattended, for automation

```bash
python tool/renewal2prere.py --repo D:/rathena -y                  # everything
python tool/renewal2prere.py --repo D:/rathena -y --preset classes
python tool/renewal2prere.py --repo D:/rathena -y --skip spawns.warps
python tool/renewal2prere.py --repo D:/rathena -y --add extra.gitignore
python tool/renewal2prere.py --repo D:/rathena -y --set max_mob_drop=8
python tool/renewal2prere.py --repo D:/rathena -y --dry-run        # dry run
python tool/renewal2prere.py --list                                # what exists
```

| flag | what for |
|---|---|
| `--preset NAME` | starting set (`complete`, `data`, `classes`, `maps`, `none`) |
| `--only KEYS` | apply only those, with their dependencies |
| `--add KEYS` | add them to the preset |
| `--skip KEYS` | drop them (and whatever depended on them) |
| `--set KEY=VALUE` | tune a parameter |
| `--lang en\|es` | force the language |
| `--dry-run` | say what it would do, write nothing |
| `--no-test` / `--no-audit` | skip the tests / the final audit |

From PowerShell the equivalents are `-Preset`, `-Language`, `-Gitignore`,
`-RenameMapCache`, `-DryRun` and `-Unattended`.

### The pieces on their own

```bash
python tool/convert.py --repo D:/rathena --dry-run   # just the converter
python tool/verify.py --repo D:/rathena              # verify what was written
python tool/audit.py --repo D:/rathena               # the skill audit
python tool/undo.py --repo D:/rathena                # undo a conversion
python tool/tests/test_rules.py                      # the rule tests
python tool/tests/test_plan.py                       # the plan tests
python tool/tests/test_lang.py                       # the language tests
```

It is idempotent: run it again after updating rAthena to regenerate the overlay
from scratch.

## The changes, by key

Each one can be switched on and off independently. `python
tool/renewal2prere.py --list` prints this same table.

| key | rule | what it does |
|---|---|---|
| `items.import` | — | imports the items that only exist in renewal |
| `items.level` | R1 | WeaponLevel 5 → 4, ArmorLevel 2 → 1 |
| `items.defense` | R3 | rescales item defense along a saturating curve |
| `items.aegis` | R8 | renames the `AegisName`s that collide with pre-re |
| `items.matk` | R15 | rescues weapon MATK into `bonus bMatk` |
| `items.atkrate` | R16 | translates `bonus bAtkRate`, which errors out in pre-re |
| `mobs.import` | — | imports the monsters that only exist in renewal |
| `mobs.defense` | R2 | monster DEF → percentage reduction |
| `mobs.mdef` | R6 | clamps MDEF to pre-re's maximum |
| `mobs.attack` | R4 | reinterprets `Attack`/`Attack2` |
| `mobs.drops` | R7 | merges renewal's drops onto existing monsters |
| `mobs.resistance` | R17 | drops `Resistance`, which pre-re loads but never uses |
| `refs.remap` | R9 | rewrites `Item:` references that do not exist here |
| `skills.import` | R10 | brings the 3rd class skills and fills the empty shells |
| `skills.tree` | R11 | the skill tree, trimmed to what really exists |
| `skills.status` | R12 | restores the skill → `sc_type` link |
| `skills.gaps` | R13 | fills the remaining mechanical gaps |
| `skills.casttype` | R14 | fixes cast routing that points at an empty handler |
| `jobs.tables` | F6 | `job_exp`, `job_stats` and `job_basepoints` |
| `bases.randomopt` | — | copies the random option databases |
| `spawns.mobs` | — | replaces pre-re spawns with renewal's |
| `spawns.warps` | — | same for the warps |
| `spawns.mapflags` | — | same for the mapflags |
| `spawns.brasilis` | — | switches Brasilis back on |
| `extra.gitignore` | — | stops ignoring `/db/import` (off by default) |
| `extra.mapcache` | — | renames the map cache; **touches `src/`, forces a rebuild** (off by default) |

## Parameters

| parameter | default | what it affects |
|---|---|---|
| `item_def_knee` | 10 | knee of the item defense curve (R3) |
| `aegis_suffix` | `_RE` | suffix for renamed `AegisName`s (R8) |
| `matk_scale` | 100 | % of weapon MATK carried over (R15) |
| `mob_atk_spread` | 1.28 | monster max/min attack ratio (R4) |
| `max_mob_drop` | 10 | drop cap per monster; the engine discards past 10 (R7) |
| `skill_status_min_id` | 700 | first skill id that gets the `Status` link (R12) |

The defaults come from measuring the real data; changing them is a decision
about your server, not a fix. `tests/test_plan.py` checks the rules stay correct
(monotonic, continuous, in range) with values other than the defaults.

## What it generates

| file | contents |
|---|---|
| `items_equip_re.yml` | weapons, armor, shields, accessories, footgear, garments |
| `items_headgear_re.yml` | headgear low / mid / top |
| `items_costume_re.yml` | costumes |
| `cards_re.yml` | cards |
| `items_etc_re.yml` | etc and usable |
| `mob_db_re.yml` | monsters that only exist in renewal, converted |
| `mob_drops_re.yml` | renewal drops added onto monsters pre-re already has (their stats are **not** touched) |
| `skills_3rd_re.yml` | 3rd class skills |
| `skills_status_re.yml`, `skills_mechanics_re.yml`, `skills_casttype_re.yml` | surgical patches (R12, R13, R14) |
| `skill_tree_re.yml` | the 3rd job skill trees, trimmed |
| `job_stats_re.yml`, `job_exp_re.yml`, `job_basepoints_re.yml` | job tables |
| `item_randomopt_db.yml`, `item_randomopt_group.yml` | verbatim copies of `db/re/` |
| `item_db.yml`, `mob_db.yml`, `skill_db.yml`, … | entry points chaining the above through `Footer: Imports:` |
| `npc/renewal2prere/spawns.conf` | the spawn, warp and mapflag resolution |

Arbitrary file names work because `YamlDatabase::parseImports`
(`src/common/database.cpp:176-186`) accepts any path in `Footer: Imports:`. The
full load chain is:

```
db/item_db.yml  ->  db/pre-re/item_db.yml   (Mode: Prerenewal)
                ->  db/import/item_db.yml   ->  the split above
```

Since the import loads *after* `pre-re`, the overlay adds without overriding.

## The conversion rules

They all live in `rules.py`, as pure functions carrying the rAthena source
reference that justifies them. `tests/test_rules.py` validates them against the
real data.

### R1 — Gear level

`itemdb.cpp:493` does not degrade gracefully: a level above the pre-re cap comes
in as **0**, not as the cap. Level 5 weapons would end up worse than a novice
dagger. Converted in the data: 5 → 4 for weapons, 2 → 1 for armor.

### R2 — Monster DEF

The two formulas have nothing to do with each other:

```
pre-re : damage * (100 - def) / 100                  battle.cpp:4873
renewal: damage * (4000 + def) / (4000 + 10*def)     battle.cpp:4868
```

So the equivalent pre-re DEF is the reduction the monster **already had**:
`9D / (4000 + 10D)`. This preserves the monster's designed toughness instead of
applying an arbitrary divisor. Across the 1,423 renewal-only monsters that gives
a median of 20 and a maximum of 64.

### R3 — Item DEF

A saturating, monotonic curve: linear below the knee (`def/2`), logarithmic
above it. Learned from the 878 items present in both databases — the linear
stretch reproduces the observed median exactly at every strong data point.

Above the knee it saturates because in pre-re gear DEF adds up towards a cap of
100 = immunity, so each piece has to be small: 87% of pre-re items with `Def>0`
sit in the 1–5 range. Renewal DEF 1000 → 13, 5000 → 16.

A piecewise ratio mapping did **not** work: it was not monotonic. Crossing the
knee, DEF 20 gave 11 and DEF 25 gave 3.

### R4 — Monster Attack / Attack2 (a **semantic** divergence)

```
pre-re : Attack = minimum,  Attack2 = maximum
renewal: Attack = base atk, Attack2 = base MATK      mob.cpp:5107-5116
```

Not a range change, a **meaning** change. Without converting it, 85% of renewal
monsters end up with a maximum below their minimum. Renewal's MATK is discarded
because pre-re derives it from the monster's INT (`status.cpp:2511-2516`).

The maximum is *written* even when renewal carries no `Attack2` at all — 13
monsters. Otherwise they load with `atk2 = 0` and `battle.cpp:2484`
(`rnd_value`, which swaps the ends around) rolls their damage between 0 and
their minimum: half of what it should be.

### R5 — The hard cap

`DEFTYPE_MAX` is 127 in pre-re (`signed char`, `src/config/const.hpp:53-55`).
Every DEF conversion clamps there.

### R6 — Monster MDEF

The measured ratio between both databases is ~1.0, so the value passes through
unchanged; only the `DEFTYPE_MAX` clamp applies.

### R7 — Merging drops onto monsters pre-re already has

Three things go wrong if renewal's drops are added raw:

1. **Duplicates.** `mob.cpp:4844` does not replace, it `push_back`s. Of the
   4,850 renewal drops landing on pre-re monsters, 3,984 are the same item at a
   different rate — the probabilities would stack.
2. **Overflow.** `MAX_MOB_DROP` is 10 (`mob.hpp:27`). 593 monsters went past it
   and the engine dropped 3,063 entries in arrival order.
3. **Rate nerf.** Renewal's rate is half of pre-re's (median exactly 0.500).
   Renewal makes up for it with `RENEWAL_DROP`, which is off here.

So only the items pre-re did not have are added, and only while there is room.

### R8 — AegisName reassigned by renewal

`itemdb.cpp:77-80` indexes items by AegisName and **discards outright** the
second item repeating one. Real case: pre-re has id 7635 named `Sachet`; renewal
renamed it to `Perfume_Pouch` and gave `Sachet` to id 28341. Since pre-re is not
touched, renewal's item is the one that gets a suffix.

### R9 — `Item:` references to names that do not exist here

`mob.cpp:4889-4891` prints *Monster Drops item X does not exist, skipping* and
the drop is lost. Two cases: items renewal renamed while pre-re keeps the old
name (83 of them), and the ones R8 has just renamed. Both are remapped to the
name that actually exists.

The comparison in R7 happens on the **canonical** name, i.e. after this remap.
Otherwise the two rules trip over each other and a monster ends up with the same
card twice.

### R10 — Skill gaps in pre-re

`db/pre-re/skill_db.yml` defines every skill, but many 3rd job ones only as a
shell: `Id`, `Name`, `Description`, `MaxLevel` — no type, no damage formula.
They reserve the id and nothing else. Those get replaced by renewal's real
definition; skills pre-re defines properly are respected even if renewal raises
their `MaxLevel`.

### R11 — Trimming the tree's levels

Renewal's tree asks for levels that do not exist here — 10 of
`KO_JYUMONJIKIRI` when pre-re defines it up to 5 — which was 124 error lines at
boot. Trimming it in the data keeps the boot clean and the tree honest.

### R12 — The skill → `sc_type` link missing in pre-re

`Status` is not balance, it is the map `skill_get_sc` reads. Without it a skill
comes out with `SC_NONE` (-1): some print *Invalid status change (-1)!* and
others burn the SP and the cast doing nothing, silently
(`skills/skill_impl.cpp:61-63`).

That it is not balance can be measured: of the 322 skills both databases define
with `Status`, only 2 disagree. Those two already have a value in pre-re, so
this rule does not touch them — it only fills gaps.

### R13 — The remaining mechanical gaps

Without `Type` a skill comes in as `BF_NONE` and does not hit; without
`TargetType` it cannot be cast; without `Unit` a ground skill places nothing.
Gaps only: whatever pre-re carries is left alone, and so are the timings —
their absence means pre-re imposes no such limit.

`R13b` handles single missing sub-keys of `Flags`/`DamageFlags`. The case that
started it: `GC_CLOAKINGEXCEED` lacks `Toggleable`, and without that bit
switching the skill off **charges you the SP again** (`skill.cpp:14632`).

### R14 — Cast routing into an empty `castend*`

`skill_get_casttype` (`skill.cpp:301-321`) uses `TargetType` + `NoDamage` to
decide which `castend*` a skill goes to, and all three `SkillImpl` methods are
**no-ops**. Seven pre-re skills point at one their class does not override: they
eat the cast, the SP and the delay doing nothing.

This is a hand-checked table, not a rule. Skills that land on an implemented
handler are left alone even when renewal configures them differently.

### R15 — The weapon MATK pre-re never reads

`itemdb.cpp:265` reads `MagicAttack` inside an `#ifdef RENEWAL`: under pre-re
the field **is not parsed**. No warning, no error. Renewal's **829** magic
weapons come in with their `Attack` (40–180, laughable for a staff) and zero
magic power.

pre-re has no weapon MATK, but it has somewhere to put it: `bonus bMatk`
(`SP_EMATK`) is added to `matk_min`/`matk_max` at `status.cpp:6245`, inside the
`#ifndef RENEWAL` branch. That bonus is appended to the weapon's `Script`.

### R16 — `bonus bAtkRate`, which errors out in pre-re

`pc.cpp:4037-4043` has `SP_ATK_RATE` inside an `#ifdef RENEWAL`, and the pre-re
branch calls `ShowError`. Being in `pc_bonus`, it fires **every time somebody
equips the item** — 1,613 uses that do nothing and spam the console.

The pre-re equivalent is already in use: `bonus2 bAddClass,Class_All,N` is how
`db/pre-re/item_db_equip.yml` expresses "+N% physical damage" (42 uses), and
renewal uses it too (243 uses). The substitution is syntactic and keeps the
expression verbatim, so the 207 cases computing it from the refine keep working.

### R17 — Monster `Resistance` / `MagicResistance`

The opposite case to R15: pre-re *reads* the field and never uses it.
`mob.cpp:5148-5164` stores it with no mode guard, but the only two places that
turn it into damage reduction (`battle.cpp:5582` and `6044`) sit inside
`#ifdef RENEWAL`, and the `status_get_res`/`mres` macros are called by nobody.

So the number unbalances nothing. It is removed for hygiene: 143 renewal
monsters would claim 471 resistance while having none, and pre-re's 1,004 do not
carry the field at all.

### How R15, R16 and R17 were found

By walking the emulator while tracking the preprocessor state and asking three
questions:

1. **Which database fields are only read under `RENEWAL`?** Exactly two —
   `MagicAttack` (R15) and `FixedCastTime`, which was already skipped on
   purpose because without `RENEWAL_CAST` the parser does not even read it.
2. **Which script bonuses only exist under `RENEWAL`?** `SP_ATK_RATE` is the
   only one that **errors** (R16).
3. **Which fields are parsed in both modes but only *used* in one?** That is
   where R17 came from.

What stays out are whole **systems**, not formulas: 4th job and the trait stats
(POW/STA/WIS/SPL/CON/CRT). Bringing those in is not adapting data, it is porting
the system.

## Verification and audit

After writing, two independent passes run:

**`verify.py`** re-reads what was written with a real YAML parser (PyYAML) and
checks 93 invariants the engine takes for granted — id and AegisName
uniqueness, caps, drop counts, every `Footer: Imports:` path existing, the tree
never exceeding a skill's real level, and the surgical patches touching fields
only. It deliberately shares no code with the tool: it checks the *result*, not
the process.

It is not decoration. The first time it ran it found two real bugs that neither
the unit tests nor the server's boot reported: 13 monsters with a damage maximum
of 0, and Orc Baby dropping its card twice.

**`audit.py`** walks `src/map/` tracking the preprocessor state and classifies
every learnable 3rd job skill by whether its implementation compiles under
pre-re. Current result: **0 broken**, 10 symmetric, 25 with a renewal refinement
that does not apply, 699 implemented, 1 data-driven.

## Undoing it

```bash
python tool/undo.py --repo D:/rathena           # says what it would remove
python tool/undo.py --repo D:/rathena --apply   # removes it
```

Only files carrying the tool's signature are deleted, `items_custom.yml` is kept
if it has content of your own, and `db/pre-re/` and `db/re/` are never touched.

The main reason it exists: applying the conversion to a server that is still
**RENEWAL**. There the `db/import/` layer does not sit unused, it gets in the
way — it loads in both modes, so it overrides correct renewal values with pre-re
converted ones and re-queues spawns that are already loaded. The program warns
about this and refuses to apply on Enter alone, but if it already happened, this
is how to reverse it.

## Design

| file | what it is |
|---|---|
| `tool/renewal2prere.py` | the program: the order of the questions, little else |
| `tool/ui.py` | the console: the three steps, the block menu, the detail view. Decides nothing |
| `tool/plan.py` | the catalog of changes and parameters — **the single source of truth about what the tool does** |
| `tool/lang/` | every word it can print, in `en` and `es`, with matching keys |
| `tool/convert.py` | items, monsters, drops, and orchestration of the rest |
| `tool/rules.py` | the rules, as pure functions with the rAthena source references |
| `tool/jobs.py`, `spawns.py`, `passthrough.py`, `extras.py` | the other converters |
| `tool/dbfile.py` | the block-level reader/writer for the YAML databases |
| `tool/verify.py`, `audit.py`, `undo.py` | verification, audit and rollback |
| `tool/tests/` | tests, no external dependencies |

The interface reads `plan.py` to draw its menus and the converters query it with
`plan.on("some.key")` before touching anything. **Adding a rule means adding one
catalog entry and one query in the converter**: the interface, the report, the
CLI and the list of files it will write all pick it up on their own.

Both paths — interactive and `-y` — end up calling `convert.run()` with the same
`Plan`, so they do exactly the same thing.

**The file format.** `dbfile.py` works at **block** level, not with a full YAML
parser. Each entry runs from `  - Id: N` to just before the next one; it is
copied verbatim and only the scalar lines of the converted fields are rewritten.

That is deliberate: rAthena's databases carry embedded scripts in `|` blocks,
useful comments, and a field order that matters when reading them by hand.
Re-parsing and re-emitting all of it would destroy that and risk subtle semantic
changes. With the block approach, everything not converted comes out byte for
byte identical.

**Adding a language.** Copy `tool/lang/en_*.py` to `xx_*.py`, translate the
values, add `"xx"` to `LANGS`, and create `tool/lang/xx.py` merging the parts.
`tests/test_lang.py` will tell you about any key you missed, any empty string
and any placeholder that does not match.

## What it does not do

- It does not touch `src/` (except the optional, off-by-default map cache rename).
- It does not touch `db/pre-re/` or `db/re/`.
- It does not import renewal quests (deliberately out of scope).
- It does not rewrite item names inside `Script:` blocks (see R9's limitation).
- It does not fix the 35 partial skills: that would mean touching `src/`.
- It does not bring in 4th job or the trait stats (POW/STA/…, and the monster
  `Resistance`/`MagicResistance` that goes with them): those are whole systems,
  not adaptable formulas.
- It does not fill in `FixedCastTime`: without `RENEWAL_CAST` the parser does
  not read it.

## License

MIT — see [LICENSE](LICENSE).

This tool is independent of rAthena: it reads and writes rAthena's data files
and cites its source for the reasoning behind each rule, but it contains no
rAthena code. rAthena itself is GPL-3.0 and keeps its own licence.
