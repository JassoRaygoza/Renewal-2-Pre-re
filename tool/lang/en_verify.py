"""English text for verify.py, the independent check of what was generated."""

TEXTS = {
    "v.missingfile": "the file {path} is missing",
    "v.unreadable": "{path} cannot be read: {error}",

    "v.1": "The {n} generated files parse as valid YAML",
    "v.2": "Header Type/Version match db/pre-re/",
    "v.2.prere": "(pre-re uses v{v})",
    "v.3": "Every Footer/Imports 'Path' points at a file that exists",
    "v.4": "AegisName unique across db/pre-re/ and what was generated "
           "(itemdb.cpp:77-80)",
    "v.4.names": "{n} items generated, 0 repeated AegisNames "
                 "(repeated: {clashes})",
    "v.4.ids": "no generated id overrides a pre-re one (overridden: {clashes})",
    "v.5": "Gear levels within the pre-re cap (mmo.hpp:136-139)",
    "v.5.weapon": "no WeaponLevel above 4 ({bad})",
    "v.5.armor": "no ArmorLevel above 1 ({bad})",
    "v.5.defense": "no Defense above DEFTYPE_MAX 127 ({bad})",
    "v.6": "Monsters: Attack2 >= Attack and DEF/MDEF in range (R2/R4/R6)",
    "v.6.inverted": "{n} monsters, 0 with maximum below minimum ({bad})",
    "v.6.range": "none with DEF/MDEF above 127 ({bad})",
    "v.6.resistance": "R17: none keeps Resistance/MagicResistance, which "
                      "pre-re loads but never uses ({bad}); in db/pre-re/ "
                      "there are {n}",
    "v.7": "Merged drops: no monster goes past MAX_MOB_DROP=10 (mob.hpp:27)",
    "v.7.orphans": "every patched monster exists in pre-re ({bad})",
    "v.7.overcap": "none goes past 10 drops ({bad})",
    "v.7.duplicated": "no item duplicated on the same monster ({bad})",
    "v.8": "The drops' 'Item:' references exist (mob.cpp:4889)",
    "v.8.unknown": "0 drops point at a non-existent item ({bad})",
    "v.9": "Skills: the tree never asks for more level than the skill has (R11)",
    "v.9.undefined": "every skill in the tree has a skill_db entry ({bad})",
    "v.9.overmax": "no level above the real maximum ({bad})",
    "v.10": "Surgical patches: fields only, never a redefined skill",
    "v.10.only": "{file}: only {fields} ({bad})",
    "v.10.gapsonly": "skills_mechanics_re.yml only fills gaps, it overrides "
                     "nothing ({bad})",
    "v.10.existing": "the patches only land on skills pre-re already defines "
                     "({bad})",
    "v.11": "Jobs: no job pre-re already defines gets overridden",
    "v.11.clash": "{file}: {n} jobs, 0 clash with pre-re ({bad})",
    "v.12": "npc/: every path in the generated conf exists",
    "v.12.paths": "{npc} 'npc:' and {delnpc} 'delnpc:', all pointing at a real "
                  "file ({bad})",
    "v.12.once": "scripts_custom.conf imports the conf exactly once",
    "v.13": "Everything generated hangs off the server's load chain",
    "v.13.chain": "{root} imports {expected}",
    "v.14": "R15/R16: what renewal stores where pre-re does not even look",
    "v.14.atkrate": "0 items keep bAtkRate, which errors out in pre-re ({bad})",
    "v.14.matk": "the {n} weapons with MagicAttack carry their bonus bMatk "
                 "({bad})",
    "v.14.addclass": "{n} items already use the equivalent bAddClass",
    "v.summary.ok": "{ok} checks passed, 0 failed",
    "v.summary.bad": "{ok} checks passed, {bad} FAILED:",
}
