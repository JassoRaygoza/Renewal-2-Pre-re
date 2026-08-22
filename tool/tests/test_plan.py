"""Tests for the change catalog and the parameters. Run with:

    python tests/test_plan.py

What is checked here is that PICKING one part never breaks the rest: that
dependencies propagate both ways, that parameters validate what they are given,
and that the rules stay correct with a value other than the default. No
external dependencies. Exits 1 if anything fails.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lang
import plan as P
import rules

lang.use("en")
failures = []


def check(condition, message):
    if condition:
        print(f"  ok    {message}")
    else:
        print(f"  FAIL  {message}")
        failures.append(message)


print("The catalog")
check(len({m.key for m in P.CATALOG}) == len(P.CATALOG), "no repeated keys")
check(all(m.group in P.GROUPS for m in P.CATALOG),
      "every change belongs to a known group")
check(all(r in P.BY_KEY for m in P.CATALOG for r in m.requires),
      "every dependency points at a change that exists")
check(all(k in P.PARAMS for m in P.CATALOG for k in m.params),
      "every declared parameter exists")
check(all(all(k in P.BY_KEY for k in keys) or name == "none"
          for name, keys in P.PRESETS.items()),
      "presets only cite changes that exist")
check(all(preset is None or preset in P.PRESETS
          for _name, preset in P.QUICK_CHOICES),
      "the quick choices point at real presets")

print()
print("Dependencies")
plan = P.Plan()
plan.disable("items.import")
check(not plan.on("items.defense"),
      "switching items.import off drags the item rules with it")
check(not plan.on("items.aegis"), "  ... R8 too")
check(plan.on("mobs.import"), "  ... but it leaves the monsters alone")

plan = P.Plan([])
plan.enable("skills.status")
check(plan.on("skills.import"),
      "turning R12 on pulls in the skill import it needs")

plan = P.Plan([])
plan.enable("spawns.brasilis")
check(plan.on("spawns.mobs"),
      "Brasilis pulls in the spawns: without them it re-enables nothing useful")

plan = P.Plan()
plan.disable("spawns.mobs")
check(not plan.on("spawns.brasilis"),
      "and the other way round, no spawns means no Brasilis")
check(plan.on("spawns.warps"), "  ... without taking the warps down with it")

print()
print("The plan's files and parameters")
plan = P.Plan(["mobs.import", "mobs.defense"])
check("db/import/mob_db_re.yml" in plan.files(),
      "the plan knows which files it is going to write")
check("db/import/items_equip_re.yml" not in plan.files(),
      "  ... and does not announce files for what is not applied")
check([p.key for p in P.Plan(["mobs.attack", "mobs.import"]).active_params()]
      == ["mob_atk_spread"],
      "only the parameters of what is selected get asked for")
check(P.Plan(["items.import"]).active_params() == [],
      "  ... and none at all if nothing asks for one")

print()
print("Parameter validation")
knee = P.PARAMS["item_def_knee"]
check(knee.parse("") == 10, "empty keeps the default")
check(knee.parse(" 25 ") == 25, "surrounding spaces are fine")
for bad in ("0", "500", "not-a-number"):
    try:
        knee.parse(bad)
        check(False, f"'{bad}' should have been rejected")
    except ValueError:
        check(True, f"'{bad}' is rejected")
check(P.PARAMS["mob_atk_spread"].parse("1,40") == 1.4,
      "the decimal comma is accepted: that is what a Spanish keyboard types")

plan = P.Plan()
P.apply_set(plan, "max_mob_drop=6")
check(plan.p("max_mob_drop") == 6, "--set max_mob_drop=6")
for bad in ("nope=1", "max_mob_drop", "max_mob_drop=99"):
    try:
        P.apply_set(P.Plan(), bad)
        check(False, f"'--set {bad}' should have been rejected")
    except ValueError:
        check(True, f"'--set {bad}' is rejected")

print()
print("The rules with a value other than the default")
# The item DEF curve has to stay monotonic with any knee: that was the bug the
# ratio mapping had, and the reason R3 exists in its current form.
for knee_value in (1, 5, 10, 25, 60, 200):
    previous, monotonic = 0, True
    for value in range(1, 3001):
        current = rules.item_defense(value, knee_value)
        if current < previous:
            monotonic = False
            break
        previous = current
    check(monotonic, f"item_defense stays monotonic with knee={knee_value}")
check(rules.item_defense(10, 10) == 5 and rules.item_defense(11, 10) == 5,
      "the curve is continuous at the knee (no jump)")

check(rules.mob_attack(100, 1.5) == (100, 150),
      "mob_attack honours the spread it is given")
check(rules.mob_attack(100)[1] == 128,
      "  ... and without one it uses the measured median (1.28)")

taken = {"Sachet"}
check(rules.dedupe_aegisname("Sachet", taken, "_XX") == "Sachet_XX",
      "dedupe_aegisname uses the chosen suffix")
check(rules.dedupe_aegisname("Other", taken, "_XX") == "Other",
      "  ... and leaves alone what does not collide")

# R12 with the id cut-off moved: a skill below the cut-off is not patched.
check(rules.skill_status_backfill(750, None, "Freeze", 700),
      "R12 patches above the cut-off")
check(not rules.skill_status_backfill(750, None, "Freeze", 800),
      "  ... and not below it once the cut-off is raised")

check(rules.merge_drops(["a"], ["b", "c", "d"], 3) == ([0, 1], 0, 1),
      "merge_drops honours the cap it is given")

check(rules.item_magic_attack(150, 50) == 75,
      "matk_scale 50 halves the translated magic power")

print()
print("Building the plan from the CLI")


class Args:
    only = skip = add = set = None
    preset = "complete"


import convert  # noqa: E402  (after Args, only for plan_from_args)

args = Args()
args.only = ["items.defense"]
plan = convert.plan_from_args(args)
check(plan.on("items.defense") and plan.on("items.import"),
      "--only pulls in the dependencies of what was asked for")
check(not plan.on("mobs.import"), "  ... and turns on nothing else")

args = Args()
args.add = ["extra.gitignore"]
plan = convert.plan_from_args(args)
check(plan.on("extra.gitignore") and plan.on("items.import"),
      "--add adds to the preset instead of replacing it")

args = Args()
args.skip = ["items.import"]
args.set = ["mob_atk_spread=1.5"]
plan = convert.plan_from_args(args)
check(not plan.on("items.defense"), "--skip drags what depended on it")
check(plan.p("mob_atk_spread") == 1.5, "--set reaches the plan")

print()
if failures:
    print(f"{len(failures)} tests FAILED")
    sys.exit(1)
print("all tests passed")
