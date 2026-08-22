"""The renewal -> pre-renewal conversion rules.

Pure functions, no I/O, so they can be tested and audited on their own. Each
rule carries the rAthena source reference that justifies it.

This is where the *why* of every rule lives. plan.py only holds the summary the
user reads; the reasoning belongs next to the code that implements it.
"""
import re


# src/config/const.hpp:53-55 -> in pre-re "typedef signed char defType", so
# DEFTYPE_MAX == CHAR_MAX. itemdb.cpp:285 and mob.cpp:5126 clamp there.
DEFTYPE_MAX = 127

# src/common/mmo.hpp:136-139 (the #else branch, i.e. pre-re)
MAX_WEAPON_LEVEL_PRERE = 4
MAX_ARMOR_LEVEL_PRERE = 1

# src/map/mob.hpp:27 and :31. They do not depend on RENEWAL, but they are hard
# caps: mob.cpp:4873 silently drops -- with a warning -- anything beyond.
MAX_MOB_DROP = 10
MAX_MVP_DROP = 3

# src/common/mmo.hpp -- itemdb.cpp:73-75 truncates longer AegisNames.
ITEM_NAME_LENGTH = 50

# Suffix used to disambiguate an AegisName renewal reassigned to another item.
AEGIS_DEDUPE_SUFFIX = "_RE"

# Median of the max/min attack spread measured across the 934 monsters that
# exist in both databases.
MOB_ATK_SPREAD = 1.28

# Knee of the item DEF mapping. Below it the relation is linear (re/2); above
# it, it saturates logarithmically. See item_defense().
ITEM_DEF_KNEE = 10


def _round_half_up(x: float) -> int:
    """Commercial rounding. Python's round() does banker's rounding, which on
    the .5 values -- very common here -- drifts away from the observed median.
    """
    import math
    return math.floor(x + 0.5)


def mob_defense(def_re: int) -> int:
    """R2 - renewal monster DEF -> pre-re DEF.

    In pre-re, DEF *is* the damage reduction percentage:
        battle.cpp:4873  ->  if (def1 > 100) def1 = 100;  damage * (100-def1)/100
    In renewal the reduction comes out of:
        battle.cpp:4868  ->  damage * (4000+def1)/(4000+10*def1)

    So the equivalent pre-re DEF is the reduction the monster ALREADY had:
        red(D) = 1 - (4000+D)/(4000+10D) = 9D/(4000+10D)

    This preserves the monster's designed toughness instead of applying an
    arbitrary divisor. Across the 1,423 renewal-only monsters it gives a median
    of 20 and a maximum of 64.
    """
    if def_re <= 0:
        return 0
    return min(DEFTYPE_MAX,
               _round_half_up(100.0 * 9.0 * def_re / (4000.0 + 10.0 * def_re)))


def mob_magic_defense(mdef_re: int) -> int:
    """R6 - monster MDEF. The ratio measured between both databases is ~1.0, so
    it passes through unchanged; only the DEFTYPE_MAX clamp is applied."""
    return min(DEFTYPE_MAX, max(0, mdef_re))


def mob_attack(atk_re: int, spread: float = MOB_ATK_SPREAD) -> tuple[int, int]:
    """R4 - monster Attack/Attack2. Returns (minimum, maximum).

    CAREFUL, this is a SEMANTIC divergence, not a range one
    (mob.cpp:5107-5116):
        pre-re : Attack = minimum,   Attack2 = maximum
        renewal: Attack = base atk,  Attack2 = base MATK

    Renewal's MATK is DISCARDED: status.cpp:2511-2516 shows pre-re derives the
    monster's MATK from its INT rather than reading it from the database.

    Without this conversion, 85% of renewal monsters would end up with a
    maximum below their minimum.

    `spread` is tunable from the interface: MOB_ATK_SPREAD is the measured
    median, but a server may want a wider or narrower damage range without
    changing anything else.
    """
    if atk_re <= 0:
        return 0, 0
    return atk_re, _round_half_up(atk_re * spread)


def item_defense(def_re: int, knee: int = ITEM_DEF_KNEE) -> int:
    """R3 - renewal item DEF -> pre-re. A SATURATING, monotonic curve.

        def_re <= 10 :  pre = def_re / 2
        def_re >  10 :  pre = 5 + 4*log10(def_re / 10)

    Learned from the 878 items present in both databases. The linear stretch
    reproduces EXACTLY the observed median at every strong data point (n
    between 16 and 117):

        re  1 2 3 4 5 6 8 10   ->   pre  1 1 2 2 3 3 4 5

    Above 10 the relation saturates: in pre-re, gear DEF adds up towards a cap
    of 100 = immunity, so each piece has to be small. In fact 87% of pre-re
    items with Def>0 sit in the 1-5 range (median 3, 99th percentile 10). The
    log curve keeps that: renewal DEF 1000 -> 13, 5000 -> 16, barely above the
    best pre-re gear.

    A piecewise ratio mapping (the previous attempt) did NOT work: it was not
    monotonic. Crossing the knee, DEF 20 gave 11 and DEF 25 gave 3.

    `knee` is tunable from the interface. The log stretch starts where the
    linear one leaves off (knee/2), so the curve stays continuous and
    monotonic with any knee.
    """
    if def_re <= 0:
        return 0
    import math
    if def_re <= knee:
        value = def_re / 2.0
    else:
        value = knee / 2.0 + 4.0 * math.log10(def_re / float(knee))
    return min(DEFTYPE_MAX, max(1, _round_half_up(value)))


def weapon_level(lv_re: int) -> int:
    """R1 - WeaponLevel 5 -> 4.

    itemdb.cpp:493 does NOT degrade gracefully: a level above the cap comes in
    as 0, not as the cap. That is why it has to be converted in the data.
    """
    return min(lv_re, MAX_WEAPON_LEVEL_PRERE)


def armor_level(lv_re: int) -> int:
    """R1 - ArmorLevel 2 -> 1. Same reason as weapon_level (itemdb.cpp:517)."""
    return min(lv_re, MAX_ARMOR_LEVEL_PRERE)


# R17 - a monster's Resistance / MagicResistance.
#
# This is the opposite case to R15: it is not that pre-re does not read the
# field, it is that it reads it and never uses it. mob.cpp:5148-5164 puts both
# values into status.res and status.mres with NO mode guard, so pre-re loads
# them too.
#
# But the only TWO places that turn them into damage reduction sit inside
# #ifdef RENEWAL:
#     battle.cpp:5582   physical  (inside the #ifdef RENEWAL at 5492)
#     battle.cpp:6044   magical   (inside the #ifdef RENEWAL at 6042)
# And the status_get_res / status_get_mres macros (status.hpp:3623) are called
# by nobody. Of the 22 uses that do compile under pre-re, not one touches
# damage: they are the parsing, the script getters (getunitdata,
# getmonsterinfo), the packet that tells a client its own stats, and player
# bonuses.
#
# So the number does NOT unbalance anything. It is removed for hygiene, not for
# balance, which is why this rule can be switched off with no consequences:
#
#   - the 143 renewal monsters carrying it would claim 471 resistance while
#     having none, and pre-re's 1,004 monsters do not carry the field at all
#     (zero out of zero): the database would be saying two different things,
#   - a script reading getunitdata(UMOB_RES) would read that phantom number and
#     could make decisions with it,
#   - if a future rAthena moves that calculation out of the #ifdef, it would
#     switch itself on, silently.
#
# Same criterion R4 applies to the monster's MATK: what pre-re does not use is
# not copied.
MOB_RENEWAL_ONLY_FIELDS = ("Resistance", "MagicResistance")


def mob_fields_to_drop(present_fields) -> list[str]:
    """R17 - which of the monster's fields are renewal-only."""
    return [f for f in MOB_RENEWAL_ONLY_FIELDS if f in present_fields]


# ---------------------------------------------------------------------------
# R15 and R16 - what renewal stores where pre-re does not even look.
#
# Both came out of the same sweep of the emulator: which database fields and
# which script bonuses exist ONLY under RENEWAL. There are exactly two and one,
# and all three can be expressed with mechanics pre-re already has.
# ---------------------------------------------------------------------------

# R15 - an item's 'MagicAttack'.
#
# itemdb.cpp:265 reads the field inside an #ifdef RENEWAL: under pre-re it IS
# NOT PARSED. No warning, no error, it simply does not exist. Renewal's 829
# magic weapons come in with their Attack (usually laughable, 40-180) and ZERO
# magic power: an endgame staff hits softer than a novice one.
#
# pre-re has no weapon MATK -- MATK comes from INT (status.cpp) -- but it DOES
# have somewhere to put it: 'bonus bMatk,N' (SP_EMATK) is added to matk_min and
# matk_max at status.cpp:6245, inside the #ifndef RENEWAL branch. The mechanic
# is right there; all that was missing was somebody writing the number.
#
# The translation is 1:1 on purpose: there is nothing to learn from the data
# here, because pre-re does not have a single item with weapon MATK to compare
# against. What is preserved is the item's INTENT ("this staff gives 150 magic
# power"), the same way R2 preserves a monster's toughness. Anyone who wants to
# soften it has the matk_scale parameter.
MATK_BONUS_SCALE = 100


def item_magic_attack(matk_re: int, scale: int = MATK_BONUS_SCALE) -> int:
    """R15 - renewal weapon MATK -> the value for 'bonus bMatk,N'.

    Returns 0 when there is nothing to convert, so the caller does not emit a
    useless bonus.
    """
    if matk_re <= 0 or scale <= 0:
        return 0
    return max(1, _round_half_up(matk_re * scale / 100.0))


def matk_bonus_line(value: int) -> str:
    """The script line appended to the item, already indented."""
    return f"      bonus bMatk,{value};"


# R16 - 'bonus bAtkRate' in a script.
#
# This one is not silent: pc.cpp:4037-4043 has the SP_ATK_RATE case inside an
# #ifdef RENEWAL, and the #else branch calls ShowError:
#
#     pc_bonus: SP_ATK_RATE is not supported in Pre-Renewal mode.
#
# And since it is in pc_bonus, it does not fire at start-up but EVERY TIME
# somebody equips the item. That is 1,613 uses spread over some 1,400 renewal
# items: the bonus does nothing and spams the console in game on top of it.
#
# The pre-re equivalent does not have to be invented, it is already in use:
# 'bonus2 bAddClass,Class_All,N' is how db/pre-re/item_db_equip.yml expresses
# "+N% physical damage" (42 uses), and renewal itself uses it too (243 uses)
# alongside bAtkRate. pc.cpp:4521 handles it with no mode guard whatsoever.
#
# The substitution is SYNTACTIC: the bonus name changes and the expression is
# left exactly as it was, be it a number, '.@r', a ternary or a call to
# getskilllv(). That is what keeps the 207 cases that compute the value from
# the refine working.
#
# It is not an exact numeric equivalence -- bAtkRate scales the weapon's ATK
# and bAddClass the final physical damage -- but it is the only way pre-re has
# of saying the same thing, and it leaves the item doing something close to
# what it promises instead of nothing at all.
ATKRATE_RE = re.compile(r"\bbonus\s+bAtkRate\s*,", re.IGNORECASE)
ATKRATE_PRERE = "bonus2 bAddClass,Class_All,"


def rewrite_atkrate(line: str) -> tuple[str, int]:
    """R16 - returns (converted_line, number_of_substitutions)."""
    return ATKRATE_RE.subn(ATKRATE_PRERE, line)


def merge_drops(pre_items: list[str], re_items: list[str],
                max_drops: int = MAX_MOB_DROP) -> tuple[list[int], int, int]:
    """R7 - merging drops onto a monster that ALREADY exists in pre-re.

    Returns (indices_of_re_items_to_add, duplicates, no_room).

    Three things go wrong if renewal's drops are added raw, and this rule
    handles all three:

    1. DUPLICATES. mob.cpp:4844 parseDropNode does NOT replace: without an
       explicit 'Index:' it push_backs onto the list the monster already has.
       Of the 4,850 renewal drops landing on pre-re monsters, 3,984 are the
       SAME item at a different rate, so the monster would end up with two
       entries for it and the probabilities would stack. Scorpion would have
       both 'Boody_Red 70' and 'Boody_Red 35'.

    2. OVERFLOW. MAX_MOB_DROP is 10 (mob.hpp:27). 593 monsters went past that
       and the engine dropped 3,063 entries in arrival order, i.e. at random
       from the content's point of view.

    3. RATE NERF. Renewal's rate is half of pre-re's (median exactly 0.500
       across the 3,984 shared items; lower in 80% of cases). Renewal makes up
       for it with RENEWAL_DROP, which is off here. Adopting renewal's rates
       would mean cutting the drop rate by ~50% on every classic monster.

    Hence only the items pre-re did NOT have are added, and only while there is
    room under the cap. The pre-re table is left intact, which is the master
    rule.
    """
    already = set(pre_items)
    room = max_drops - len(pre_items)
    keep: list[int] = []
    duplicates = no_room = 0
    for index, name in enumerate(re_items):
        if name in already:
            duplicates += 1
            continue
        if len(keep) >= room:
            no_room += 1
            continue
        keep.append(index)
        already.add(name)  # also guards against dupes within renewal's own list
    return keep, duplicates, no_room


def dedupe_aegisname(name: str, taken: set[str],
                     suffix: str = AEGIS_DEDUPE_SUFFIX) -> str:
    """R8 - an AegisName renewal reassigned to a different item.

    itemdb.cpp:77-80 indexes items by AegisName and DISCARDS ENTIRELY the
    second item that repeats one. This is not a cosmetic warning: the item is
    lost.

    Real case: pre-re has id 7635 named 'Sachet'. Renewal renamed it to
    'Perfume_Pouch' and gave 'Sachet' to id 28341. Since pre-re is not touched,
    the one that has to give way is renewal's.
    """
    if name not in taken:
        return name
    base = name[: ITEM_NAME_LENGTH - 1 - len(suffix)]
    candidate = base + suffix
    n = 2
    while candidate in taken:
        numbered = f"{suffix}{n}"
        candidate = name[: ITEM_NAME_LENGTH - 1 - len(numbered)] + numbered
        n += 1
    return candidate


# Fields that are pure identity for a skill. A db/pre-re/skill_db.yml entry
# carrying only these is a GAP reserving the id, not a playable skill.
SKILL_IDENTITY_FIELDS = frozenset({"Id", "Name", "Description", "MaxLevel"})


def skill_is_placeholder(pre_keys: set, re_keys: set,
                         pre_max: int, re_max: int) -> bool:
    """R10 - the pre-re entry is a gap and renewal's has to be brought in.

    db/pre-re/skill_db.yml defines EVERY skill, 3rd job ones included, but many
    only as a shell: Id, Name, Description and MaxLevel, with no type, no
    damage formula and no requirements. They reserve the id and the name,
    nothing more.

    The project's general rule -- "if the id already exists in pre-re, do not
    touch it" -- breaks down right here: it would leave 95 3rd job skills
    loaded but useless, at MaxLevel 1 and with no effect. SU_SCRATCH is the
    example: pre-re carries it as 4 lines at MaxLevel 1, while renewal defines
    it properly at MaxLevel 3.

    It only counts as a gap if pre-re contributes no gameplay field at all. A
    skill with a real pre-re definition (KO_JYUMONJIKIRI, RL_D_TAIL...) is
    respected even if renewal raises its MaxLevel: that is deliberate pre-re
    balance, and clamp_skill_level handles it in the tree.
    """
    if not pre_keys <= SKILL_IDENTITY_FIELDS:
        return False
    # renewal contributes gameplay fields, or at least more levels
    return len(re_keys) > len(pre_keys) or re_max > pre_max


def clamp_skill_level(level: int, skill_max: int) -> int:
    """R11 - trim a skill tree level down to the skill's real maximum.

    skill_tree_db.cpp warns and trims only when the tree asks for more level
    than the skill has. The in-game result is the same, but renewal's tree asks
    for levels that do not exist here -- it asks for 10 of KO_JYUMONJIKIRI and
    pre-re defines it up to 5 -- so booting spat out 124 error lines.

    Trimming it in the data keeps the boot clean and the tree honest: it states
    what can really be learned. It is the corollary of section 0 of the design:
    convert the data, do not raise the cap.
    """
    if skill_max <= 0:
        return level
    return min(level, skill_max)


# First id of the renewal-era skill block. Below it are 1st/2nd class, the
# classic NPC skills and the guild ones: pre-re rules there and nothing is
# touched.
SKILL_STATUS_MIN_ID = 700

# The three skills below the cut-off where renewal defines 'Status' and pre-re
# deliberately does NOT. They are documented even though the id cut-off already
# excludes them, because they are the proof that a missing 'Status' CAN be
# deliberate:
#
#   243 AM_CALLHOMUN     homunculus.cpp:1162 starts SC_HOMUN_TIME by hand.
#   304 BD_ADAPTATION    skills/archer/amp.cpp: without RENEWAL it breaks
#                        SC_DANCING and never applies SC_ADAPTATION.
#   507 GS_MAGICALBULLET skill_factory_gunslinger.cpp:89-94: without RENEWAL it
#                        is a WeaponSkillImpl, not a StatusSkillImpl.
SKILL_STATUS_PRERE_DELIBERATE = {243, 304, 507}


def skill_status_backfill(skill_id: int, pre_status, re_status,
                          min_id: int = SKILL_STATUS_MIN_ID) -> bool:
    """R12 - the pre-re skill is missing the 'Status' that links it to its SC.

    'Status' is not a balance field: it is the skill -> sc_type map that
    skill_get_sc reads (skill.cpp:223, 'skill_db.find(id)->sc').
    db/pre-re/skill_db.yml comes from the old skill_db.txt, which had no such
    column, and it was never filled in for renewal-era skills. The result: 3rd
    jobs, Kagerou/Oboro, Rebellion, Star Emperor, Summoner, homunculus S and
    elementals all load with sc == SC_NONE (-1).

    That breaks in two ways, only one of which is visible:

      - skills/thief/cloakingexceed.cpp:29 and every other unfiltered sc_start
        call passes that -1 down to status_change_start, which prints
        "Invalid status change (-1)!" to the console.
      - StatusSkillImpl::castendNoDamageId (skills/skill_impl.cpp:61-63) does
        'if (type == SC_NONE) return;'. There the skill burns the SP, the delay
        and the cast, and does absolutely nothing. Silently.

    That it is not a balance field can be measured: of the 322 skills both
    databases define with 'Status', only 2 disagree -- RG_RAID (pre-re Stun,
    renewal Raid) and MH_STEINWAND (Safetywall / Stone_Wall). Those two already
    have a value in pre-re, so this rule does not touch them: it only fills
    gaps, never overwrites an existing 'Status'.

    The id cut-off and SKILL_STATUS_PRERE_DELIBERATE close the other flank:
    below 700, a missing 'Status' is a pre-re decision rather than an oversight.
    """
    if pre_status is not None or re_status is None:
        return False
    if skill_id < min_id or skill_id in SKILL_STATUS_PRERE_DELIBERATE:
        return False
    return True


# Renewal-era id bands: pre-re defines them but does not maintain them.
# Everything outside is pre-re content with its own balance and is NOT touched:
#   <700       1st/2nd class and the classic NPC skills
#   1000-1999  classic quest/platinum skills (KN_CHARGEATK, CR_SHRINK...)
#   8001-8018  classic homunculi (HLIF_*, HAMI_*, HVAN_*, HFLI_*)
SKILL_GAP_RANGES = ((700, 999), (2000, 7999), (8019, 8999))

# Timing fields. Their absence is NOT a gap: it means pre-re imposes no such
# limit. Filling them in would add cooldowns and delays that do not exist
# today, i.e. change the balance. They are left as they are.
SKILL_TIMING_FIELDS = frozenset({
    "Cooldown", "CastTime", "AfterCastActDelay", "AfterCastWalkDelay",
})

# FixedCastTime is separate because it is not balance, it is a no-op:
# skill.cpp:15225-15233 only parses it under RENEWAL_CAST, and
# src/config/renewal.hpp:37 has that commented out. It is 130 gaps that would
# change absolutely nothing.
SKILL_NOOP_FIELDS = frozenset({"FixedCastTime"})

# Identity plus whatever other rules carry. MaxLevel is left out on purpose: it
# is the reference clamp_skill_level (R11) uses.
SKILL_GAP_NEVER = frozenset({
    "Id", "Name", "Description", "MaxLevel", "Status",
}) | SKILL_TIMING_FIELDS | SKILL_NOOP_FIELDS

# Bit maps: the parser merges them bit by bit instead of replacing them
# (skill.cpp:14882-14931, set/reset per sub-key), so a single sub-key can be
# added without losing the ones pre-re already had.
SKILL_BITSET_FIELDS = ("DamageFlags", "Flags")

# NoDamage is not a flag, it is a REROUTE: skill_get_casttype
# (skill.cpp:318-320) uses it to send the skill to castend_nodamage_id instead
# of castend_damage_id. See skill_gap_bitset_keys.
SKILL_ROUTING_KEY = "NoDamage"


def skill_in_gap_scope(skill_id: int) -> bool:
    """R13 - the id falls in a renewal-era band (see SKILL_GAP_RANGES)."""
    return any(low <= skill_id <= high for low, high in SKILL_GAP_RANGES)


def skill_gap_fields(pre_keys: set, re_keys: set) -> list[str]:
    """R13 - mechanical fields renewal defines and pre-re never mentions.

    Sister to R12, same cause: `db/pre-re/skill_db.yml` comes from the old
    `skill_db.txt` and was never completed for renewal-era content. R12 fixes
    the skill -> sc_type link; this fixes the rest of the mechanics.

    Without `Type` the skill comes in as `BF_NONE` and does not hit. Without
    `TargetType` it cannot be cast. Without `HitCount` it lands no hits.
    Without `Unit` a ground skill places nothing. Without `Duration1` the
    status R12 has just linked lasts 0.

    It only fills **gaps**: a field pre-re already carries is never touched,
    whatever renewal says. There pre-re has an opinion -- 69 `Requires`, 48
    `CastTime`, 47 `Duration1`... -- and that opinion is the balance this
    project preserves.

    That partial patching is safe comes from the parser itself: with the `Id`
    already existing, every absent field falls into an `if (!exists)` that does
    nothing (skill.cpp:14934-14940 and friends). What the block does not name
    is not touched.
    """
    return sorted(k for k in re_keys
                  if k not in pre_keys and k not in SKILL_GAP_NEVER)


def skill_gap_bitset_keys(field: str, pre_keys: set, re_keys: set) -> list[str]:
    """R13b - sub-keys missing from a `Flags`/`DamageFlags` that already exists.

    This is the case the owner reported: `GC_CLOAKINGEXCEED` has `Flags` in
    pre-re, but without `Toggleable`. Without that bit, `skill_disable_check`
    (skill.cpp:14632) does not recognise the skill as active and **switching it
    off charges you the SP again**. Same for `RA_WUGDASH`, `RA_CAMOUFLAGE` and
    `KO_YAMIKUMO`.

    Two brakes, each with a real case behind it:

    1. **Never `NoDamage`.** It is not a flag, it is a reroute:
       `skill_get_casttype` (skill.cpp:318-320) uses it to decide whether the
       skill goes to `castend_damage_id` or `castend_nodamage_id`.
       `SR_TIGERCANNON` proves it -- pre-re defines it `TargetType: Attack`
       with no `NoDamage`, renewal `TargetType: Self` with `NoDamage`; they are
       **two coherent configurations**. Adding just the bit would leave the mix:
       it would route to nodamage, and `SkillTigerCannon` is a
       `WeaponSkillImpl` that only implements `castendDamageId`. The skill
       would stop working. (In `WM_VOICEOFSIREN` the bit is redundant: it
       already routes there through `TargetType: Self`.)

    2. **If pre-re has any sub-key renewal does not, nothing is touched.** That
       is not a half-filled gap, it is a different configuration: `RL_D_TAIL`
       is `NoDamage`+`Splash` in pre-re and `IgnoreElement`+`IgnoreDefense` in
       renewal. Merging them would produce something that exists in neither
       database.

    When the field is missing **entirely** it does not come through here;
    skill_gap_fields copies it as-is: there pre-re has no configuration to
    break, so renewal's complete and coherent one is brought over.
    """
    if pre_keys - re_keys:
        return []
    return sorted(k for k in re_keys - pre_keys if k != SKILL_ROUTING_KEY)


# R14 - skills whose pre-re configuration points at a handler that DOES NOT
# EXIST.
#
# skill_get_casttype (skill.cpp:301-321) decides where a skill comes out:
#
#     TargetType Ground   -> CAST_GROUND    -> impl->castendPos2
#     TargetType Support  -> CAST_NODAMAGE  -> impl->castendNoDamageId
#     TargetType Self     -> CAST_NODAMAGE  (unless the NoTargetSelf flag)
#     DamageFlags NoDamage-> CAST_NODAMAGE
#     everything else     -> CAST_DAMAGE    -> impl->castendDamageId
#
# And all three SkillImpl methods are **no-ops** (skills/skill_impl.cpp:17-27).
# Which means that if pre-re sends a skill to a castend its class does not
# override, the skill eats the cast, the SP and the delay and nothing happens.
# Silently, just like R12's case.
#
# This is NOT a general rule -- it is a hand-checked table, skill by skill,
# verifying which castend* each class overrides. The ones that DO land on an
# implemented handler in pre-re are left alone even if renewal configures them
# differently: RK_WINDCUTTER, LG_OVERBRAND and LG_RAYOFGENESIS are Ground in
# pre-re and Self in renewal, and all three implement castendPos2;
# SR_TIGERCANNON is Attack in pre-re and Self+NoDamage in renewal, and
# implements both. Four configurations different from renewal's, and all four
# work.
#
# 'NoDamage: False' is not a no-op: skill.cpp:14901-14904 reset()s the bit when
# the value is false, so it is how you take it away.
SKILL_CASTTYPE_FIX = {
    2203: ({"TargetType": "Ground"},
           "WL_FROSTMISTY: Self -> NODAMAGE, and SkillFrostyMisty only has "
           "castendDamageId and castendPos2"),
    2204: ({"TargetType": "Attack"},
           "WL_JACKFROST: Self -> NODAMAGE, and SkillJackFrost inherits from "
           "SkillImplRecursiveDamageSplash (damage + pos2)"),
    2231: ({"TargetType": "Passive"},
           "WL_READING_SB: pre-re leaves it castable (Self, 40 SP, 5s cast) "
           "and it has NO class in any factory. Renewal made it passive: the "
           "one actually read today is WL_READING_SB_READING, and of this one "
           "only the level is queried with pc_checkskill "
           "(skills/mage/readingspellbook.cpp:16)"),
    2414: ({"TargetType": "Attack", "NoDamage": False},
           "WM_REVERBERATION: Ground -> castendPos2, which SkillReverberation "
           "does not override. pre-re's 'Unit: Reverberation' does not save it "
           "-- skill_castend_pos2 (skill.cpp:5445-5450) only calls the impl, "
           "it does not build the unit itself. It only implements "
           "castendDamageId"),
    2490: ({"TargetType": "Self"},
           "GN_HELLS_PLANT: Ground -> castendPos2, and SkillHellsPlant "
           "inherits from StatusSkillImpl, which only brings "
           "castendNoDamageId. Its 'Unit' does not save it either, for the "
           "same reason as WM_REVERBERATION. The damage comes from "
           "GN_HELLS_PLANT_ATK, which does have its own class"),
    2429: ({"TargetType": "Self"},
           "WM_SOUND_OF_DESTRUCTION: Ground -> castendPos2, which "
           "SkillSoundOfDestruction does not override. It only implements "
           "castendNoDamageId, and Self already routes there without touching "
           "NoDamage"),
    2566: ({"TargetType": "Attack", "NoDamage": False},
           "RL_D_TAIL: Self+NoDamage -> NODAMAGE, and SkillDragonTail "
           "inherits from SkillImplRecursiveDamageSplash (damage + pos2)"),
}


def skill_casttype_fix(skill_id: int, pre_target, pre_nodamage):
    """R14 - the routing patch, if pre-re points at an empty handler.

    None if the skill is not in the table, or if pre-re is already right (for
    instance because a future rAthena version fixed it upstream).
    """
    entry = SKILL_CASTTYPE_FIX.get(skill_id)
    if entry is None:
        return None
    fix, _why = entry
    if pre_target == fix["TargetType"] and \
            ("NoDamage" not in fix or bool(pre_nodamage) == fix["NoDamage"]):
        return None
    return fix


# ---------------------------------------------------------------------------
# The table the converter consumes: field -> (function, scope)
# The scope decides which kind of file each rule applies to.
FIELD_RULES = {
    "mob": {
        "Defense": mob_defense,
        "MagicDefense": mob_magic_defense,
    },
    "item": {
        "Defense": item_defense,
        "WeaponLevel": weapon_level,
        "ArmorLevel": armor_level,
    },
}
