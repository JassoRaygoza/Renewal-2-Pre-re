"""The catalog of changes, and the plan for one run.

This module is the single source of truth about WHAT the tool does. Every
conversion rule appears here exactly once, with:

    - its identifier (R1..R17, F6...),
    - the files it writes,
    - the parameters it exposes and the sane range for each,
    - which other change it depends on.

The interface (ui.py) reads it to draw the menus, and the converters query it
with plan.on("some.key") / plan.p("some_param") to decide whether to act.
Adding a rule means adding an entry here and one query in the converter: the
interface, the report, the CLI and the "files that will be written" list all
pick it up on their own.

Two things deliberately live elsewhere:

    - the *wording* is in lang/, so the tool can speak more than one language,
    - the *why* of each rule is in rules.py, next to the function that
      implements it and the rAthena source reference that backs it.
"""
from dataclasses import dataclass

import lang


# ---------------------------------------------------------------- parameters
@dataclass(frozen=True)
class Param:
    """A tunable value belonging to one or more changes."""
    key: str
    kind: str                 # "int" | "float" | "text"
    default: object
    minimum: float | None = None
    maximum: float | None = None

    @property
    def label(self) -> str:
        return lang.t(f"param.{self.key}.label")

    @property
    def help(self) -> str:
        return lang.t(f"param.{self.key}.help")

    def parse(self, text: str):
        """Convert and validate what the user typed. Raises ValueError."""
        text = text.strip()
        if not text:
            return self.default
        if self.kind == "int":
            value = int(text)
        elif self.kind == "float":
            # A Spanish keyboard types the decimal comma; accept both.
            value = float(text.replace(",", "."))
        else:
            return text
        if self.minimum is not None and value < self.minimum:
            raise ValueError(f">= {self.minimum}")
        if self.maximum is not None and value > self.maximum:
            raise ValueError(f"<= {self.maximum}")
        return value

    def format(self, value) -> str:
        return f"{value:g}" if self.kind == "float" else str(value)


PARAMS = {
    "item_def_knee": Param("item_def_knee", "int", 10, minimum=1, maximum=200),
    "aegis_suffix": Param("aegis_suffix", "text", "_RE"),
    "mob_atk_spread": Param("mob_atk_spread", "float", 1.28,
                            minimum=1.0, maximum=3.0),
    "max_mob_drop": Param("max_mob_drop", "int", 10, minimum=1, maximum=10),
    "matk_scale": Param("matk_scale", "int", 100, minimum=0, maximum=500),
    "skill_status_min_id": Param("skill_status_min_id", "int", 700,
                                 minimum=1, maximum=10000),
}


# ------------------------------------------------------------------- changes
@dataclass(frozen=True)
class Mod:
    """One change the user can turn on or off."""
    key: str
    group: str
    rule: str                        # "R3", "F6", "-"
    writes: tuple = ()               # files it writes, relative to the repo
    params: tuple = ()               # keys into PARAMS
    requires: tuple = ()             # keys into POR_KEY
    on_by_default: bool = True
    has_warning: bool = False        # printed in red on the confirm screen

    @property
    def title(self) -> str:
        return lang.t(f"mod.{self.key}.title")

    @property
    def detail(self) -> str:
        return lang.t(f"mod.{self.key}.detail")

    @property
    def warning(self) -> str:
        return lang.t(f"mod.{self.key}.warn") if self.has_warning else ""


G_ITEMS, G_MOBS, G_SKILLS = "items", "mobs", "skills"
G_BASES, G_MAPS, G_EXTRA = "bases", "maps", "extra"
GROUPS = [G_ITEMS, G_MOBS, G_SKILLS, G_BASES, G_MAPS, G_EXTRA]


def group_name(group: str) -> str:
    return lang.t(f"group.{group}")


def group_summary(group: str) -> str:
    return lang.t(f"group.{group}.summary")


CATALOG = [
    # ----------------------------------------------------------------- items
    Mod("items.import", G_ITEMS, "-",
        writes=("db/import/items_equip_re.yml",
                "db/import/items_headgear_re.yml",
                "db/import/items_costume_re.yml", "db/import/cards_re.yml",
                "db/import/items_etc_re.yml", "db/import/item_db.yml",
                "db/import/items_custom.yml")),
    Mod("items.level", G_ITEMS, "R1", requires=("items.import",)),
    Mod("items.defense", G_ITEMS, "R3",
        params=("item_def_knee",), requires=("items.import",)),
    Mod("items.aegis", G_ITEMS, "R8",
        params=("aegis_suffix",), requires=("items.import",)),
    Mod("items.matk", G_ITEMS, "R15",
        params=("matk_scale",), requires=("items.import",)),
    Mod("items.atkrate", G_ITEMS, "R16", requires=("items.import",)),

    # -------------------------------------------------------------- monsters
    Mod("mobs.import", G_MOBS, "-",
        writes=("db/import/mob_db_re.yml", "db/import/mob_db.yml")),
    Mod("mobs.defense", G_MOBS, "R2", requires=("mobs.import",)),
    Mod("mobs.mdef", G_MOBS, "R6", requires=("mobs.import",)),
    Mod("mobs.attack", G_MOBS, "R4",
        params=("mob_atk_spread",), requires=("mobs.import",)),
    Mod("mobs.drops", G_MOBS, "R7",
        writes=("db/import/mob_drops_re.yml",), params=("max_mob_drop",)),
    Mod("mobs.resistance", G_MOBS, "R17", requires=("mobs.import",)),
    Mod("refs.remap", G_MOBS, "R9"),

    # ------------------------------------------------------------- 3rd class
    Mod("skills.import", G_SKILLS, "R10",
        writes=("db/import/skills_3rd_re.yml", "db/import/skill_db.yml")),
    Mod("skills.tree", G_SKILLS, "R11",
        writes=("db/import/skill_tree_re.yml", "db/import/skill_tree.yml")),
    Mod("skills.status", G_SKILLS, "R12",
        writes=("db/import/skills_status_re.yml",),
        params=("skill_status_min_id",), requires=("skills.import",)),
    Mod("skills.gaps", G_SKILLS, "R13",
        writes=("db/import/skills_mechanics_re.yml",),
        requires=("skills.import",)),
    Mod("skills.casttype", G_SKILLS, "R14",
        writes=("db/import/skills_casttype_re.yml",),
        requires=("skills.import",)),
    Mod("jobs.tables", G_SKILLS, "F6",
        writes=("db/import/job_stats_re.yml", "db/import/job_exp_re.yml",
                "db/import/job_basepoints_re.yml", "db/import/job_stats.yml")),

    # ------------------------------------------------------------- databases
    Mod("bases.randomopt", G_BASES, "-",
        writes=("db/import/item_randomopt_db.yml",
                "db/import/item_randomopt_group.yml")),

    # ------------------------------------------------------------------ maps
    Mod("spawns.mobs", G_MAPS, "-",
        writes=("npc/renewal2prere/spawns.conf",
                "npc/renewal2prere/prere_only_spawns.txt",
                "npc/scripts_custom.conf")),
    Mod("spawns.warps", G_MAPS, "-",
        writes=("npc/renewal2prere/prere_only_warps.txt",
                "npc/renewal2prere/spawns.conf", "npc/scripts_custom.conf")),
    Mod("spawns.mapflags", G_MAPS, "-",
        writes=("npc/renewal2prere/prere_only_mapflags.txt",
                "npc/renewal2prere/spawns.conf", "npc/scripts_custom.conf")),
    Mod("spawns.brasilis", G_MAPS, "-", requires=("spawns.mobs",)),

    # ---------------------------------------------------------------- extras
    Mod("extra.gitignore", G_EXTRA, "-",
        writes=(".gitignore",), on_by_default=False),
    Mod("extra.mapcache", G_EXTRA, "-",
        writes=("db/map_cache_re.dat", "src/map/map.cpp"),
        on_by_default=False, has_warning=True),
]

BY_KEY = {m.key: m for m in CATALOG}


# ------------------------------------------------------------------- presets
PRESETS = {
    "complete": [m.key for m in CATALOG if m.on_by_default],
    "data": ["items.import", "items.level", "items.defense", "items.aegis",
             "items.matk", "items.atkrate",
             "mobs.import", "mobs.defense", "mobs.mdef", "mobs.attack",
             "mobs.drops", "mobs.resistance", "refs.remap",
             "bases.randomopt"],
    "classes": ["skills.import", "skills.tree", "skills.status",
                "skills.gaps", "skills.casttype", "jobs.tables"],
    "maps": ["spawns.mobs", "spawns.warps", "spawns.mapflags",
             "spawns.brasilis"],
    "none": [],
}

# The four answers to "what do you want to convert?". The last one, with no
# preset behind it, opens the block menu.
QUICK_CHOICES = [
    ("all", "complete"),
    ("data", "data"),
    ("classes", "classes"),
    ("manual", None),
]


# ---------------------------------------------------------------------- plan
class Plan:
    """Which changes run, and with which parameters."""

    def __init__(self, active=None, params=None):
        self.active = set(active if active is not None else PRESETS["complete"])
        self.params = {k: p.default for k, p in PARAMS.items()}
        if params:
            self.params.update(params)

    # ---- queries (this is what the converters use)
    def on(self, key: str) -> bool:
        """True if the change is active AND so is everything it needs."""
        if key not in self.active:
            return False
        mod = BY_KEY.get(key)
        if mod is None:
            return True
        return all(self.on(r) for r in mod.requires)

    def any_of(self, *keys) -> bool:
        return any(self.on(k) for k in keys)

    def p(self, key: str):
        return self.params[key]

    # ---- editing
    def toggle(self, key: str) -> None:
        self.disable(key) if key in self.active else self.enable(key)

    def enable(self, key: str) -> None:
        """Turn it on, pulling in whatever it needs to be of any use."""
        self.active.add(key)
        for required in BY_KEY[key].requires:
            if required not in self.active:
                self.enable(required)

    def disable(self, key: str) -> None:
        """Turn it off, and everything that depended on it."""
        self.active.discard(key)
        for mod in CATALOG:
            if key in mod.requires and mod.key in self.active:
                self.disable(mod.key)

    def preset(self, name: str) -> None:
        self.active = set(PRESETS[name])

    def set_param(self, key: str, value) -> None:
        self.params[key] = value

    # ---- summaries
    def selected(self) -> list:
        return [m for m in CATALOG if self.on(m.key)]

    def active_params(self) -> list:
        """Parameters that actually affect the selection, without repeats."""
        seen, out = set(), []
        for mod in self.selected():
            for key in mod.params:
                if key not in seen:
                    seen.add(key)
                    out.append(PARAMS[key])
        return out

    def files(self) -> list:
        """Server files that will be written, without repeats."""
        seen, out = set(), []
        for mod in self.selected():
            for path in mod.writes:
                if path not in seen:
                    seen.add(path)
                    out.append(path)
        return out

    def warnings(self) -> list:
        return [(m.title, m.warning) for m in self.selected() if m.has_warning]

    def changed_params(self) -> list:
        """Parameters the user moved away from the default."""
        return [(PARAMS[k], self.params[k]) for k in PARAMS
                if self.params[k] != PARAMS[k].default]

    def report_lines(self) -> list:
        """The markdown block documenting this plan inside the report."""
        out = [f"## {lang.t('report.plan.title')}", "",
               lang.t("report.plan.intro"), "",
               f"| {lang.t('report.plan.rule')} | "
               f"{lang.t('report.plan.change')} |", "|---|---|"]
        for mod in self.selected():
            out.append(f"| {mod.rule if mod.rule != '-' else ''} | "
                       f"{mod.title} |")
        changed = self.changed_params()
        if changed:
            out += ["", lang.t("report.plan.changed"), "",
                    f"| {lang.t('report.plan.param')} | "
                    f"{lang.t('report.plan.value')} | "
                    f"{lang.t('report.plan.default')} |", "|---|---|---|"]
            for param, value in changed:
                out.append(f"| `{param.key}` | {param.format(value)} | "
                           f"{param.format(param.default)} |")
        out.append("")
        return out


# ------------------------------------------------------------- CLI helpers
def valid_keys(text: str) -> list:
    """Split 'a,b,c' into keys and check they exist. Raises ValueError."""
    out = []
    for part in text.replace(" ", "").split(","):
        if not part:
            continue
        if part not in BY_KEY:
            raise ValueError(f"no such change '{part}'")
        out.append(part)
    return out


def apply_set(plan: Plan, assignment: str) -> None:
    """Apply one '--set key=value'. Raises ValueError if it does not add up."""
    if "=" not in assignment:
        raise ValueError(f"expected key=value, got '{assignment}'")
    key, value = assignment.split("=", 1)
    key = key.strip()
    if key not in PARAMS:
        raise ValueError(f"no such parameter '{key}'")
    plan.set_param(key, PARAMS[key].parse(value))
