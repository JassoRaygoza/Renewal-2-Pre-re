"""Tests for the conversion rules. Run with:

    python tests/test_rules.py

No external dependencies. Exits 1 if any test fails.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rules

failures = []


def check(condition, message):
    if condition:
        print(f"  ok    {message}")
    else:
        print(f"  FAIL  {message}")
        failures.append(message)


print("R3 - item DEF")
# Medians observed across the 878 shared items, at points with n>=16.
OBSERVED = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 8: 4, 10: 5}
for renewal_def, expected in OBSERVED.items():
    got = rules.item_defense(renewal_def)
    check(got == expected, f"item_defense({renewal_def}) == {expected} (got {got})")

# Monotonicity: the bug the two-ratio mapping had.
previous, monotonic = 0, True
for value in range(1, 5001):
    current = rules.item_defense(value)
    if current < previous:
        monotonic = False
        print(f"        not monotonic at DEF {value}: {previous} -> {current}")
        break
    previous = current
check(monotonic, "item_defense is monotonically increasing over 1..5000")
check(rules.item_defense(5000) <= 20,
      f"item_defense(5000) stays small (got {rules.item_defense(5000)})")

print("\nR2 - monster DEF")
# The formula has to reproduce renewal's percentage reduction.
for value, percent in ((100, 18), (200, 30), (500, 50), (999, 64)):
    got = rules.mob_defense(value)
    check(abs(got - percent) <= 1, f"mob_defense({value}) ~ {percent}% (got {got})")
check(rules.mob_defense(999) < 100,
      "no monster reaches DEF 100 (= immunity in pre-re)")
previous, monotonic = 0, True
for value in range(1, 1000):
    current = rules.mob_defense(value)
    if current < previous:
        monotonic = False
        break
    previous = current
check(monotonic, "mob_defense is monotonically increasing")

print("\nR4 - monster Attack/Attack2")
low, high = rules.mob_attack(100)
check(low == 100 and high == 128, f"mob_attack(100) == (100, 128) (got {low, high})")
check(all(rules.mob_attack(a)[1] >= rules.mob_attack(a)[0]
          for a in range(1, 5000)),
      "the maximum never lands below the minimum")

print("\nR1 - gear levels")
check(rules.weapon_level(5) == 4, "weapon_level(5) == 4")
check(rules.weapon_level(3) == 3, "weapon_level(3) is left alone")
check(rules.armor_level(2) == 1, "armor_level(2) == 1")
check(rules.armor_level(1) == 1, "armor_level(1) is left alone")

print("\nR5 - the hard cap")
check(rules.DEFTYPE_MAX == 127, "DEFTYPE_MAX == 127 (signed char in pre-re)")
check(all(rules.item_defense(d) <= 127 for d in (1000, 5000, 99999)),
      "item DEF never exceeds DEFTYPE_MAX")
check(all(rules.mob_defense(d) <= 127 for d in (999, 5000, 99999)),
      "monster DEF never exceeds DEFTYPE_MAX")

print("\nR7 - merging drops")
# Real case: Scorpion (1001). Renewal repeats 7 of the 8 items and adds
# Wing_Of_Fly.
PRE = ["Boody_Red", "Scorpion's_Tail", "Elunium_Stone", "Solid_Shell",
       "Fine_Grit", "Yellow_Herb", "Lusty_Iron", "Scorpion_Card"]
RENEWAL = ["Boody_Red", "Scorpion's_Tail", "Elunium_Stone", "Solid_Shell",
           "Wing_Of_Fly", "Fine_Grit", "Lusty_Iron", "Scorpion_Card"]
keep, duplicates, no_room = rules.merge_drops(PRE, RENEWAL)
check(keep == [4], f"Scorpion only adds Wing_Of_Fly (got {keep})")
check(duplicates == 7, f"the 7 duplicates are skipped (got {duplicates})")
check(no_room == 0, "it fits without overflowing")

# The result can never go past the cap.
check(len(PRE) + len(keep) <= rules.MAX_MOB_DROP, "the total honours MAX_MOB_DROP")
full = [f"It{i}" for i in range(10)]
keep, duplicates, no_room = rules.merge_drops(full, ["New1", "New2"])
check(keep == [] and no_room == 2, "with the pre-re list full, nothing is added")

# It must never duplicate within renewal's own list.
keep, duplicates, no_room = rules.merge_drops(["A"], ["B", "B", "C"])
check(keep == [0, 2], f"B is not repeated within renewal's list (got {keep})")

# With no pre-re drops, everything that fits should get in.
keep, duplicates, no_room = rules.merge_drops([], [f"It{i}" for i in range(12)])
check(len(keep) == 10 and no_room == 2, "12 drops on an empty monster -> 10 get in")

print("\nR8 - duplicate AegisName")
# Real case: pre-re 7635 = Sachet; renewal gives that name to 28341.
check(rules.dedupe_aegisname("Sachet", {"Sachet"}) == "Sachet_RE",
      "Sachet collides -> Sachet_RE")
check(rules.dedupe_aegisname("Apple", {"Sachet"}) == "Apple",
      "no collision, left alone")
check(rules.dedupe_aegisname("Sachet", {"Sachet", "Sachet_RE"}) == "Sachet_RE2",
      "second collision -> _RE2")
long_name = "X" * rules.ITEM_NAME_LENGTH
check(len(rules.dedupe_aegisname(long_name, {long_name})) < rules.ITEM_NAME_LENGTH,
      "the rename honours ITEM_NAME_LENGTH")

print("\nR10 - a skill gap in pre-re")
IDENTITY = {"Id", "Name", "Description", "MaxLevel"}
FULL = IDENTITY | {"Type", "TargetType", "Range", "Hit"}
# Real case SU_SCRATCH: pre-re has identity only and MaxLevel 1; renewal
# defines it properly.
check(rules.skill_is_placeholder(IDENTITY, FULL, 1, 3),
      "SU_SCRATCH: pre-re is a shell -> renewal's is imported")
# Real case NV_BREAKTHROUGH: both minimal, but renewal gives more levels.
check(rules.skill_is_placeholder(IDENTITY, IDENTITY, 1, 5),
      "same shape but renewal raises MaxLevel -> imported")
# Real case KO_JYUMONJIKIRI: pre-re DOES define it, with fewer levels on
# purpose.
check(not rules.skill_is_placeholder(FULL, FULL, 5, 10),
      "a real pre-re definition is NOT touched even if renewal raises the level")
check(not rules.skill_is_placeholder(IDENTITY, IDENTITY, 5, 5),
      "identical and no improvement: not imported")

print("\nR11 - trimming the tree's levels")
check(rules.clamp_skill_level(10, 5) == 5, "tree asks 10, skill gives 5 -> 5")
check(rules.clamp_skill_level(3, 5) == 3, "if it fits, it is left alone")
check(rules.clamp_skill_level(10, 0) == 10,
      "unknown skill (max 0): left as is, nothing invented")

print("\nR12 - the skill -> sc_type link missing in pre-re")
# Real case GC_CLOAKINGEXCEED: pre-re defines it whole but without Status, so
# sc_start received SC_NONE and status_change_start printed "(-1)".
check(rules.skill_status_backfill(2033, None, "CloakingExceed"),
      "GC_CLOAKINGEXCEED: a Status gap -> filled")
check(rules.skill_status_backfill(2035, None, "HallucinationWalk"),
      "GC_HALLUCINATIONWALK: same")
# Real case RG_RAID: pre-re says Stun and renewal Raid. That is balance, not a
# gap.
check(not rules.skill_status_backfill(214, "Stun", "Raid"),
      "RG_RAID: pre-re already has its own Status -> not overridden")
check(not rules.skill_status_backfill(8033, "Safetywall", "Stone_Wall"),
      "MH_STEINWAND: same")
# Renewal does not define it either: nothing to copy.
check(not rules.skill_status_backfill(2034, None, None),
      "GC_PHANTOMMENACE: renewal has no Status either -> nothing to do")
# The three 1st/2nd class ones where the absence is deliberate.
for skill_id, status in ((243, "Homun_Time"), (304, "Adaptation"),
                         (507, "MagicalBullet")):
    check(not rules.skill_status_backfill(skill_id, None, status),
          f"id {skill_id}: pre-re omits Status on purpose -> left alone")
# The id cut-off guards against any 1st/2nd class skill added in the future.
check(not rules.skill_status_backfill(rules.SKILL_STATUS_MIN_ID - 1, None, "X"),
      "below SKILL_STATUS_MIN_ID nothing is patched")
check(rules.skill_status_backfill(rules.SKILL_STATUS_MIN_ID, None, "X"),
      "the cut-off is inclusive from above")

print("\nR13 - mechanical gaps")
# Bands: inside is the renewal era, outside is what pre-re really balances.
check(rules.skill_in_gap_scope(2033), "3rd job (2033) is in scope")
check(rules.skill_in_gap_scope(708), "renewal NPC_ (708) is in scope")
check(rules.skill_in_gap_scope(8019), "homunculus S (8019) is in scope")
check(not rules.skill_in_gap_scope(1001),
      "KN_CHARGEATK (1001) is a classic quest skill -> out")
check(not rules.skill_in_gap_scope(8001),
      "HLIF_HEAL (8001) is a classic homunculus -> out")
check(not rules.skill_in_gap_scope(507), "1st/2nd class -> out")

# Real case NPC_COMET: pre-re leaves it with no Type and no TargetType, so it
# cannot be used at all.
PRE_COMET = {"Id", "Name", "Description", "MaxLevel", "Flags"}
RE_COMET = PRE_COMET | {"Type", "TargetType", "Unit", "HitCount", "Cooldown",
                        "FixedCastTime", "Status"}
got = rules.skill_gap_fields(PRE_COMET, RE_COMET)
check(got == ["HitCount", "TargetType", "Type", "Unit"],
      f"NPC_COMET: mechanics only, no timings and no Status (got {got})")
check("Cooldown" not in got, "Cooldown is not filled: its absence is more permissive")
check("FixedCastTime" not in got,
      "FixedCastTime is not filled: it is a no-op without RENEWAL_CAST")
check("Status" not in got, "Status is R12's job, not duplicated here")
check("MaxLevel" not in got, "MaxLevel is left alone: it is R11's reference")
# A field pre-re already carries is not touched even if renewal says otherwise.
check(rules.skill_gap_fields({"Range"}, {"Range"}) == [],
      "a field present in both is not a gap")

print("\nR13b - Flags / DamageFlags sub-keys")
# Real case GC_CLOAKINGEXCEED: it lacks Toggleable and switching it off charges
# the SP again.
check(rules.skill_gap_bitset_keys(
        "Flags", {"IgnoreKagehumi", "IgnoreWugBite"},
        {"IgnoreKagehumi", "IgnoreWugBite", "Toggleable"}) == ["Toggleable"],
      "GC_CLOAKINGEXCEED: Toggleable is added")
# Real case SR_TIGERCANNON: NoDamage reroutes the skill to another castend.
check(rules.skill_gap_bitset_keys(
        "DamageFlags", {"Splash", "IgnoreFlee"},
        {"Splash", "IgnoreFlee", "NoDamage"}) == [],
      "SR_TIGERCANNON: NoDamage is never added to an existing DamageFlags")
check(rules.skill_gap_bitset_keys(
        "Flags", {"A"}, {"A", "NoDamage", "Toggleable"}) == ["Toggleable"],
      "the other sub-keys do get in; only NoDamage is dropped")
# Real case RL_D_TAIL: pre-re has bits renewal does not. Another configuration.
check(rules.skill_gap_bitset_keys(
        "DamageFlags", {"NoDamage", "Splash"},
        {"IgnoreElement", "IgnoreDefense"}) == [],
      "RL_D_TAIL: pre-re has bits of its own -> nothing is merged")
check(rules.skill_gap_bitset_keys("Flags", {"A"}, {"A"}) == [],
      "with no new sub-keys nothing is emitted")

print("\nR14 - cast routing to an empty castend*")
# Real case WM_REVERBERATION: Ground -> castendPos2, which its class lacks.
fix = rules.skill_casttype_fix(2414, "Ground", True)
check(fix == {"TargetType": "Attack", "NoDamage": False},
      f"WM_REVERBERATION: becomes Attack and loses NoDamage (got {fix})")
check(rules.skill_casttype_fix(2203, "Self", False) == {"TargetType": "Ground"},
      "WL_FROSTMISTY: becomes Ground")
check(rules.skill_casttype_fix(2429, "Ground", False) == {"TargetType": "Self"},
      "WM_SOUND_OF_DESTRUCTION: becomes Self, NoDamage untouched")
# If pre-re is already right, nothing is emitted: the patch disables itself.
check(rules.skill_casttype_fix(2203, "Ground", False) is None,
      "if pre-re already says Ground, there is no patch")
check(rules.skill_casttype_fix(2414, "Attack", False) is None,
      "same once it no longer has NoDamage either")
check(rules.skill_casttype_fix(2414, "Attack", True) is not None,
      "right TargetType but NoDamage set: there is a patch")
# The ones that DO land on an implemented handler in pre-re are not in the table.
for skill_id, name in ((2005, "RK_WINDCUTTER"), (2317, "LG_OVERBRAND"),
                       (2321, "LG_RAYOFGENESIS"), (2330, "SR_TIGERCANNON")):
    check(rules.skill_casttype_fix(skill_id, "Ground", False) is None,
          f"{name}: a different but valid pre-re configuration -> left alone")

print()
print("R4 - the damage maximum is WRITTEN even when renewal has no Attack2")
# Found while verifying the conversion against a clean rathena: 13 renewal
# monsters (the GMs, Monster 3/4/5...) carry 'Attack' and no 'Attack2'. Since
# rewrite() did not insert absent fields, they loaded with atk2 = 0 and
# battle.cpp:2484 (rnd_value, which swaps the ends around) rolled their damage
# between 0 and their minimum: half of what it should be.
from dbfile import Entry  # noqa: E402

entry = Entry(id=2000, lines=["  - Id: 2000", "    Name: Male Game Master",
                              "    Attack: 25", "    Defense: 10"],
              fields={"Attack": "25", "Defense": "10"})
low, high = rules.mob_attack(25)
out = entry.rewrite({"Attack": low, "Attack2": high}, {"Attack2": "Attack"})
check("    Attack2: 32" in out, f"the missing Attack2 is inserted ({high})")
check(out.index("    Attack2: 32") == out.index("    Attack: 25") + 1,
      "and it lands right behind Attack, so it still reads well by hand")
check(len(out) == len(entry.lines) + 1, "no line is lost or duplicated")

existing = Entry(id=1, lines=["  - Id: 1", "    Attack: 10", "    Attack2: 99"],
                 fields={"Attack": "10", "Attack2": "99"})
out = existing.rewrite({"Attack": 10, "Attack2": 13}, {"Attack2": "Attack"})
check(out == ["  - Id: 1", "    Attack: 10", "    Attack2: 13"],
      "if the field was there, it is rewritten in place and not duplicated")
out = existing.rewrite({"Attack2": None})
check(out == ["  - Id: 1", "    Attack: 10"],
      "None still deletes the line rather than inserting it")

print()
print("R7 + R9 - the drop merge compares the CANONICAL name")
# Orc Baby: pre-re has 'Orc_Baby_Card' and renewal 'Orc_Baby_Card_Card' for the
# SAME item (id 4375). Compared raw, the drop looked new, got in, and R9
# renamed it afterwards: the card ended up twice and the rate doubled.
renames = {"Orc_Baby_Card_Card": "Orc_Baby_Card"}
pre = ["Large_Jellopy", "Pacifier", "Orc_Baby_Card"]
raw = ["Wing_Of_Fly", "Orc_Baby_Card_Card"]
canonical = [renames.get(n, n) for n in raw]
keep, duplicates, _ = rules.merge_drops(pre, canonical)
check(keep == [0] and duplicates == 1,
      "with the canonical name, the card is skipped as a duplicate")
keep_raw, duplicates_raw, _ = rules.merge_drops(pre, raw)
check(keep_raw == [0, 1] and duplicates_raw == 0,
      "  (compared raw it got in: that was the bug)")

print()
print("R17 - monster Resistance / MagicResistance: pre-re loads and ignores them")
check(rules.mob_fields_to_drop({"Id": "1", "Resistance": "471",
                                "MagicResistance": "278"})
      == ["Resistance", "MagicResistance"], "both are detected")
check(rules.mob_fields_to_drop({"Id": "1", "Resistance": "471"}) == ["Resistance"],
      "and only the one the monster carries")
check(rules.mob_fields_to_drop({"Id": "1", "Defense": "10"}) == [],
      "a monster without them produces no change at all")

monster = Entry(id=20920,
                lines=["  - Id: 20920", "    Name: Lavaeter", "    Defense: 10",
                       "    Resistance: 471", "    MagicResistance: 278",
                       "    Str: 120"],
                fields={"Defense": "10", "Resistance": "471",
                        "MagicResistance": "278", "Str": "120"})
out = monster.rewrite({f: None for f in rules.mob_fields_to_drop(monster.fields)})
check(out == ["  - Id: 20920", "    Name: Lavaeter", "    Defense: 10",
              "    Str: 120"],
      "both lines are deleted and nothing else is touched")

print()
print("R15 - renewal weapon MATK -> bonus bMatk")
check(rules.item_magic_attack(150) == 150, "unscaled it passes through as is")
check(rules.item_magic_attack(150, 50) == 75, "matk_scale 50 halves it")
check(rules.item_magic_attack(1, 20) == 1, "it never drops below 1 if there was MATK")
check(rules.item_magic_attack(0) == 0 and rules.item_magic_attack(150, 0) == 0,
      "no MATK, or scale 0, emits no bonus")
check(rules.matk_bonus_line(110) == "      bonus bMatk,110;",
      "the line comes out at the Script body's indentation")

import convert  # noqa: E402
from collections import Counter  # noqa: E402

stats = Counter()
lines = ["  - Id: 1320", "    Type: Weapon", "    Script: |",
         "      .@r = getrefine();", "      if (.@r>=7) {",
         "         bonus bBaseAtk,30;", "      }", "    EquipLevelMin: 150"]
out = convert.add_matk_bonus(lines, 110, stats)
check(out[6] == "      }" and out[7] == "      bonus bMatk,110;",
      "the bonus lands at the END of the Script, not inside the if")
check(out[8] == "    EquipLevelMin: 150",
      "and whatever came after the Script stays behind it")
no_script = ["  - Id: 1199", "    Type: Weapon", "    Attack: 250"]
out = convert.add_matk_bonus(no_script, 150, stats)
check(out[-2:] == ["    Script: |", "      bonus bMatk,150;"],
      "if the weapon had no Script, one is created")
check(stats["matk_script_created"] == 1 and stats["matk_bonus_added"] == 1,
      "the two cases are counted separately")

print()
print("R16 - bonus bAtkRate -> bonus2 bAddClass,Class_All")
for before, after in (
        ("      bonus bAtkRate,5;", "      bonus2 bAddClass,Class_All,5;"),
        ("      bonus bAtkRate,-10;", "      bonus2 bAddClass,Class_All,-10;"),
        ("   bonus bAtkRate,3*(.@r/5);",
         "   bonus2 bAddClass,Class_All,3*(.@r/5);"),
        ("bonus bAtkRate,(readparam(bAgi)>=110) ? 6 : 3;",
         "bonus2 bAddClass,Class_All,(readparam(bAgi)>=110) ? 6 : 3;")):
    got, count = rules.rewrite_atkrate(before)
    check(got == after and count == 1, f"{before.strip()}  ->  {got.strip()}")
# The expression travels verbatim, which is what saves the 207 refine cases.
check(rules.rewrite_atkrate("bonus bMatkRate,5;") == ("bonus bMatkRate,5;", 0),
      "no other similar bonus is touched")
check(rules.rewrite_atkrate("bonus2 bAddClass,Class_All,5;")[1] == 0,
      "it is idempotent: over already translated text it does nothing")

print()
if failures:
    print(f"{len(failures)} tests FAILED")
    sys.exit(1)
print("all tests passed")
