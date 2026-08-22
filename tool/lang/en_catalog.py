"""English text for the change catalog: blocks, changes and parameters.

Kept apart from en_ui.py because this is the part that grows every time a new
conversion rule is added, while the interface wording barely moves.

The technical *why* of each rule does not live here: it lives in rules.py, next
to the function that implements it and the rAthena source reference that backs
it. This is the summary a user reads.
"""

TEXTS = {
    # ------------------------------------------------------------ the blocks
    "group.items": "Items and gear",
    "group.items.summary":
        "The 23,000 pieces of gear, cards and consumables that renewal has "
        "and pre-re does not, with their defense, their level and their magic "
        "power adjusted to what pre-renewal understands.",
    "group.mobs": "Monsters and drops",
    "group.mobs.summary":
        "The 1,672 monsters that only exist in renewal, with their defense "
        "and their damage translated, plus the new drops on the classic "
        "monsters -- whose stats are left alone.",
    "group.skills": "3rd job classes",
    "group.skills.summary":
        "Making the 3rd job classes exist, be reachable, and have skills that "
        "actually work: skills, tree, experience tables, and the fix for the "
        "ones that loaded but did nothing.",
    "group.bases": "Databases pre-re never loads",
    "group.bases.summary":
        "Two databases renewal defines and pre-re never gets to load. "
        "Without them the new drops lose their random options.",
    "group.maps": "Maps and spawns",
    "group.maps.summary":
        "Making monsters show up where they should: renewal's spawns, warps "
        "and mapflags replace pre-re's wherever they overlap, and Brasilis is "
        "switched back on.",
    "group.extra": "Server extras",
    "group.extra.summary":
        "Installation conveniences. They convert no content, which is why "
        "they ship turned off.",

    # ----------------------------------------------------------------- items
    "mod.items.import.title": "Import the items that only exist in renewal",
    "mod.items.import.detail":
        "Copies to db/import/ the db/re/item_db_*.yml entries whose id is not "
        "in db/pre-re/, split across five files by type (gear, headgear, "
        "costumes, cards, etc/usable). Whatever pre-re already has is left "
        "alone. Without this, the other item rules have nothing to work on.",
    "mod.items.level.title": "Lower WeaponLevel 5 -> 4 and ArmorLevel 2 -> 1",
    "mod.items.level.detail":
        "itemdb.cpp:493 does not degrade gracefully: a level above the pre-re "
        "cap comes in as 0, not as the cap. Without this conversion, level 5 "
        "weapons end up as level 0 -- worse than a novice dagger.",
    "mod.items.defense.title":
        "Rescale item defense along a saturating curve",
    "mod.items.defense.detail":
        "In pre-re, gear DEF adds up towards a cap of 100 = immunity, so each "
        "piece has to be small. The curve (linear up to the knee, "
        "logarithmic after it) reproduces the median observed across the "
        "items both databases share, and it is monotonic: more renewal DEF "
        "never yields less pre-re DEF.",
    "mod.items.aegis.title": "Rename the AegisNames that collide with pre-re",
    "mod.items.aegis.detail":
        "itemdb.cpp:77-80 indexes items by AegisName and DISCARDS OUTRIGHT "
        "the second item that repeats one. Real case: pre-re has id 7635 "
        "named Sachet, and renewal gave that name to id 28341. Without this "
        "the renewal item is lost entirely; it is not a cosmetic warning.",
    "mod.items.matk.title": "Rescue the magic power of renewal weapons",
    "mod.items.matk.detail":
        "itemdb.cpp:265 reads 'MagicAttack' inside an #ifdef RENEWAL: under "
        "pre-re the field IS NOT PARSED. No warning, no error, it simply does "
        "not exist, so renewal's 829 magic weapons come in with their Attack "
        "(40-180, laughable for a staff) and zero magic power. pre-re has no "
        "weapon MATK, but it does have somewhere to put it: 'bonus bMatk' is "
        "added to matk_min and matk_max at status.cpp:6245, in the #ifndef "
        "RENEWAL branch. That bonus is appended to the weapon's Script.",
    "mod.items.atkrate.title":
        "Translate 'bonus bAtkRate', which errors out in pre-re",
    "mod.items.atkrate.detail":
        "pc.cpp:4037-4043 has SP_ATK_RATE inside an #ifdef RENEWAL, and in "
        "pre-re the #else branch calls ShowError: 'SP_ATK_RATE is not "
        "supported in Pre-Renewal mode'. Being in pc_bonus, it does not fire "
        "at start-up but EVERY TIME someone equips the item: 1,613 uses that "
        "do nothing and spam the console on top of it. They become 'bonus2 "
        "bAddClass,Class_All,N', which is how pre-re says the same thing (42 "
        "uses in its own database) and which pc.cpp:4521 handles with no mode "
        "guard. The expression is kept verbatim, so the 207 cases that "
        "compute it from the refine keep working.",

    # -------------------------------------------------------------- monsters
    "mod.mobs.import.title": "Import the monsters that only exist in renewal",
    "mod.mobs.import.detail":
        "Copies to db/import/mob_db_re.yml the db/re/mob_db.yml monsters "
        "whose id is not in pre-re. Monsters that already exist in pre-re "
        "keep their stats untouched, no matter what.",
    "mod.mobs.defense.title": "Convert monster defense to a % reduction",
    "mod.mobs.defense.detail":
        "The two formulas have nothing to do with each other: in pre-re DEF "
        "*is* the percentage of damage the monster shrugs off "
        "(battle.cpp:4873), while in renewal it comes out of a division "
        "(battle.cpp:4868). It is translated into the equivalent reduction, "
        "so the monster keeps the toughness it was designed with.",
    "mod.mobs.mdef.title": "Clamp magic defense to the pre-re maximum",
    "mod.mobs.mdef.detail":
        "The ratio measured between both databases is ~1.0, so the value "
        "passes through unchanged; the only thing applied is the DEFTYPE_MAX "
        "cap (127), which in pre-re is a signed char.",
    "mod.mobs.attack.title":
        "Reinterpret the monster's minimum and maximum damage",
    "mod.mobs.attack.detail":
        "This is not a range change, it is a MEANING change "
        "(mob.cpp:5107-5116): pre-re stores minimum/maximum while renewal "
        "stores attack/MATK. Without this conversion 85% of renewal monsters "
        "end up with a maximum lower than their minimum. The MATK is dropped "
        "because pre-re derives it from the monster's INT.",
    "mod.mobs.drops.title": "Add renewal's drops to the classic monsters",
    "mod.mobs.drops.detail":
        "Adds to the classic monsters only the items pre-re was not already "
        "giving them, and only while there is room under the cap. The pre-re "
        "rates are left alone: renewal's rate is half of it (median exactly "
        "0.500) because renewal makes up for it with RENEWAL_DROP, which is "
        "off here.",
    "mod.mobs.resistance.title":
        "Drop Resistance, which does nothing in pre-re",
    "mod.mobs.resistance.detail":
        "mob.cpp:5148-5164 puts both fields into status.res/mres with no mode "
        "guard, so pre-re loads them too. But the only two places that turn "
        "them into damage reduction (battle.cpp:5582 and 6044) sit inside "
        "#ifdef RENEWAL, and the status_get_res/mres macros are called by "
        "nobody: in pre-re the number reduces NOTHING. This is removed for "
        "hygiene, not for balance -- 143 renewal monsters would claim 471 "
        "resistance while having none, whereas pre-re's 1,004 do not even "
        "carry the field. Turning it off changes nothing in game, it just "
        "leaves the data there.",
    "mod.refs.remap.title": "Fix drops pointing at items that do not exist",
    "mod.refs.remap.detail":
        "Two cases with the same symptom (mob.cpp:4889-4891 prints 'Monster "
        "Drops item X does not exist' and the drop is lost): items renewal "
        "renamed while pre-re keeps the old name, and the ones R8 has just "
        "renamed. They are remapped to the name that actually exists.",

    # ------------------------------------------------------------- 3rd class
    "mod.skills.import.title":
        "Import the 3rd job skills and fill in the empty ones",
    "mod.skills.import.detail":
        "db/pre-re/skill_db.yml defines EVERY skill, but many 3rd job ones "
        "only as a shell: Id, Name, Description and MaxLevel, with no type "
        "and no damage formula. They reserve the id and nothing else. The "
        "ones that are missing and the ones that are only a shell are brought "
        "over whole; a skill with a real pre-re definition is respected even "
        "if renewal raises its MaxLevel.",
    "mod.skills.tree.title":
        "Import the skill tree, trimmed to what actually exists",
    "mod.skills.tree.detail":
        "Renewal's tree asks for levels that do not exist here -- 10 of "
        "KO_JYUMONJIKIRI when pre-re defines it up to 5 -- and that is 124 "
        "error lines at start-up. Trimming it in the data keeps the boot "
        "clean and the tree honest: it states what can really be learned.",
    "mod.skills.status.title":
        "Reconnect skills with the status they inflict",
    "mod.skills.status.detail":
        "Status is not balance, it is the map skill_get_sc reads. Without it "
        "the skill comes out with SC_NONE (-1): some spit 'Invalid status "
        "change' at the console and others eat the SP and the cast doing "
        "nothing at all, silently. It only fills gaps: where pre-re has a "
        "different Status on purpose (RG_RAID, MH_STEINWAND) nothing is "
        "touched.",
    "mod.skills.gaps.title":
        "Fill in the remaining mechanical gaps in the skills",
    "mod.skills.gaps.detail":
        "Without Type a skill comes in as BF_NONE and does not hit; without "
        "TargetType it cannot be cast; without Unit a ground skill places "
        "nothing. Gaps only: whatever pre-re already carries is left alone, "
        "and so are the timings (Cooldown, CastTime, delays) -- their absence "
        "means pre-re imposes no such limit, and filling them in would be "
        "changing the balance.",
    "mod.skills.casttype.title":
        "Fix the skills that get cast and do nothing",
    "mod.skills.casttype.detail":
        "skill_get_casttype uses TargetType + NoDamage to decide which "
        "castend* a skill goes to, and all three SkillImpl methods are no-ops. "
        "Seven pre-re skills point at one their class does not override: they "
        "eat the cast, the SP and the delay doing nothing. This is a "
        "hand-checked table, skill by skill, not a general rule.",
    "mod.jobs.tables.title": "Import the job tables (experience, stats, HP/SP)",
    "mod.jobs.tables.detail":
        "job_exp.yml, job_stats.yml and job_basepoints.yml, only for the jobs "
        "pre-re does not define. MIXED blocks -- the ones listing jobs from "
        "both eras at once -- are pruned instead of copied whole, or they "
        "would trample the balance of the 1st and 2nd classes. statpoint.yml "
        "is not imported: pre-re already covers the same levels.",

    # ------------------------------------------------------------- databases
    "mod.bases.randomopt.title": "Copy the random option databases",
    "mod.bases.randomopt.detail":
        "There is nothing to convert here: the problem is that the root file "
        "imports them with 'Mode: Renewal', so under pre-re they never load. "
        "Without them, every renewal drop referencing a group prints 'Unknown "
        "random option group' and comes in with no options. That was 143 "
        "warnings at start-up. The mechanic itself works in pre-re: "
        "mob.cpp:2485 is not inside any #ifdef RENEWAL.",

    # ------------------------------------------------------------------ maps
    "mod.spawns.mobs.title":
        "Replace the spawns where renewal and pre-re overlap",
    "mod.spawns.mobs.detail":
        "Detection is by MAP COVERAGE, not by file name. For each pre-re "
        "spawn file some .conf actually queues: if renewal covers all of its "
        "maps it is switched off with 'delnpc:'; if it covers some, the file "
        "is switched off and the lines for the maps renewal does not touch "
        "are rescued; if it covers none, the file is left alone.",
    "mod.spawns.warps.title": "Resolve the warps by the same criterion",
    "mod.spawns.warps.detail":
        "The shared npc/warps/ directory loads in both modes and is left "
        "alone: renewal is designed to live alongside it. Only the pre-re "
        "exclusive files whose maps renewal covers are replaced. Renewal's "
        "guildcastles.txt is excluded on purpose: it uses WoeTETimeStart(), "
        "which does not exist under pre-re and throws a parse error.",
    "mod.spawns.mapflags.title": "Resolve the mapflags by the same criterion",
    "mod.spawns.mapflags.detail":
        "Same as the warps: npc/mapflag/ is shared and left alone, and only "
        "the 4 pre-re exclusive files whose maps renewal's 21 cover get "
        "replaced.",
    "mod.spawns.brasilis.title": "Switch Brasilis back on",
    "mod.spawns.brasilis.detail":
        "pre-re disables the whole zone on purpose (it only ever existed in "
        "bRO and jRO). Since renewal's spawns DO cover brasilis and bra_dun, "
        "leaving it off would strand a pile of monsters where no player can "
        "reach them. The town, the warps, the entrance from alberta with "
        "pre-re coordinates, and the guide are switched back on. No quests: "
        "those stay out of scope.",

    # ---------------------------------------------------------------- extras
    "mod.extra.gitignore.title": "Stop ignoring /db/import in .gitignore",
    "mod.extra.gitignore.detail":
        "So the generated layer can be versioned along with the server. It "
        "changes one line of .gitignore and nothing else.",
    "mod.extra.mapcache.title":
        "Rename the map cache to free up a map slot",
    "mod.extra.mapcache.detail":
        "Renames db/map_cache.dat to db/map_cache_re.dat and patches "
        "src/map/map.cpp so the db/import/ slot is free for custom maps.",
    "mod.extra.mapcache.warn":
        "this is the ONLY change under src/ and it FORCES A REBUILD",

    # ------------------------------------------------------------ parameters
    "param.item_def_knee.label": "Knee of the item defense curve",
    "param.item_def_knee.help":
        "Below this renewal DEF the conversion is linear (def/2); above it, "
        "it saturates logarithmically. 10 is the value learned from the 878 "
        "items present in both databases; raising it makes renewal gear "
        "beefier, lowering it flattens the curve sooner.",
    "param.aegis_suffix.label": "Suffix for duplicate AegisNames",
    "param.aegis_suffix.help":
        "What gets appended to the renewal item's name when it collides with "
        "a pre-re one. It only shows up in scripts that reference the item by "
        "name.",
    "param.mob_atk_spread.label": "Spread between maximum and minimum damage",
    "param.mob_atk_spread.help":
        "In pre-re, Attack is the minimum and Attack2 the maximum; renewal "
        "only provides a base attack. The maximum is derived by multiplying "
        "by this factor. 1.28 is the median measured across the 934 monsters "
        "both databases share.",
    "param.max_mob_drop.label": "Drop cap per monster",
    "param.max_mob_drop.help":
        "The engine's MAX_MOB_DROP (mob.hpp:27) is 10, and anything beyond "
        "that the server discards on its own. Lowering it is the "
        "conservative way to leave room for your server's own drops.",
    "param.matk_scale.label": "Scale of the magic power being translated",
    "param.matk_scale.help":
        "As a percentage. 100 carries renewal's MagicAttack over as is: a "
        "150 staff yields 'bonus bMatk,150'. Lowering it softens renewal's "
        "magic weapons against pre-re gear, which has no weapon MATK to be "
        "compared with. 0 disables the translation.",
    "param.skill_status_min_id.label":
        "First skill id that gets the Status link",
    "param.skill_status_min_id.help":
        "Below this id, a missing 'Status' in pre-re is a deliberate "
        "decision rather than an oversight: classic balance rules there. 700 "
        "is where the renewal-era skill block begins.",
}
