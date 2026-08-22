"""Spanish text for the generated markdown report."""

TEXTS = {
    "report.title": "renewal2prere - reporte de conversión",
    "report.dryrun": "> **SIMULACIÓN.** Este reporte dice lo que se HARÍA. No "
                     "se ha escrito nada en el servidor.",

    "report.plan.title": "Plan aplicado",
    "report.plan.intro": "Modificaciones activas en esta ejecución. Lo que no "
                         "aparece se dejó sin aplicar a propósito.",
    "report.plan.rule": "regla",
    "report.plan.change": "modificación",
    "report.plan.changed": "Parámetros cambiados respecto al valor por "
                           "defecto:",
    "report.plan.param": "parámetro",
    "report.plan.value": "valor",
    "report.plan.default": "por defecto",

    # ----------------------------------------------------------------- ítems
    "report.items.title": "Ítems",
    "report.items.total": "- entradas en db/re/: **{n}**",
    "report.items.kept": "- ya existen en pre-re, dejadas intactas: **{n}**",
    "report.items.imported": "- solo-renewal, importadas: **{n}**",
    "report.col.conversion": "conversión",
    "report.col.entries": "entradas",
    "report.items.r3": "Defense reescalado (R3)",
    "report.items.r1w": "WeaponLevel 5 -> 4 (R1)",
    "report.items.r1a": "ArmorLevel 2 -> 1 (R1)",
    "report.items.r8": "AegisName renombrado (R8)",
    "report.items.r15": "MATK de arma rescatado a `bonus bMatk` (R15)",
    "report.items.r16": "`bonus bAtkRate` traducido a `bAddClass` (R16)",
    "report.items.split": "Reparto por archivo",
    "report.col.file": "archivo",
    "report.col.items": "ítems",

    # ------------------------------------------------------------- monstruos
    "report.mobs.title": "Monstruos",
    "report.mobs.kept": "- ya existen en pre-re, stats intactas: **{n}**",
    "report.mobs.imported": "- solo-renewal, importados: **{n}**",
    "report.mobs.notimported": "- solo-renewal, **no importados**: {n} (la "
                               "importación de monstruos quedó desactivada en "
                               "este plan)",
    "report.mobs.r2": "Defense reescalado (R2)",
    "report.mobs.r6": "MagicDefense clampeado (R6)",
    "report.mobs.r4": "Attack/Attack2 reinterpretado (R4)",
    "report.mobs.matk": "MATK descartado, sin ataque físico",
    "report.mobs.r17": "Resistance/MagicResistance descartadas (R17)",
    "report.mobs.r7": "monstruos pre-re que reciben drops nuevos (R7)",

    # ----------------------------------------------------------------- drops
    "report.drops.title": "Drops fusionados (R7)",
    "report.drops.intro": "Solo se añaden los ítems que pre-re no tenía. Ver "
                          "`rules.merge_drops`.",
    "report.drops.new": "drops nuevos añadidos",
    "report.drops.dupes": "omitidos por duplicado (mismo ítem, otro rate)",
    "report.drops.capped": "omitidos por el tope MAX_MOB_DROP={cap}",
    "report.drops.remapped": "referencias `Item:` remapeadas (R9)",
    "report.drops.renamed":
        "Ítems que renewal renombró y pre-re conserva con el nombre viejo: "
        "**{n}**. Las referencias a esos nombres se reescriben al nombre "
        "pre-re.",

    # ----------------------------------------------------------- 3rd class
    "report.jobs.title": "3rd jobs (F6)",
    "report.jobs.intro":
        "Solo entradas que no existen en pre-re. Los alias se comparan "
        "**normalizados**: pre-re escribe `Supernovice` y renewal "
        "`Super_Novice` para el mismo job.",
    "report.col.table": "tabla",
    "report.col.inprere": "en pre-re",
    "report.col.inrenewal": "en renewal",
    "report.col.importedf": "importadas",
    "report.jobs.skills":
        "De esas {total} skills, {new} tienen id nuevo y **{gaps} rellenan un "
        "hueco** (R10): pre-re reservaba el id con una cáscara de 4 líneas, "
        "sin tipo ni fórmula de daño, así que la skill cargaba pero no hacía "
        "nada.",
    "report.jobs.tree":
        "Recorte del árbol (R11): **{levels}** niveles y {reqs} requisitos "
        "ajustados al máximo real de la skill, para las que pre-re define a "
        "propósito con menos niveles (KO_*, RL_*...).",
    "report.jobs.r12":
        "Enlace skill -> `sc_type` restaurado (R12): **{n}** skills en "
        "`db/import/skills_status_re.yml`. pre-re las define enteras pero sin "
        "el campo `Status`, así que `skill_get_sc` devolvía `SC_NONE` (-1): "
        "unas escupían *Invalid status change (-1)!* por consola y otras se "
        "gastaban el SP y el cast sin hacer nada. Solo se rellenan huecos: "
        "`RG_RAID` y `MH_STEINWAND`, donde pre-re tiene otro `Status` a "
        "propósito, no se tocan.",
    "report.col.skill": "skill",
    "report.col.more": "y {n} más",
    "report.jobs.r13":
        "Resto de huecos de mecánica (R13): **{n}** skills en "
        "`db/import/skills_mechanics_re.yml`. Sin `Type` la skill entra con "
        "`BF_NONE` y no pega; sin `TargetType` no se puede lanzar; sin `Unit` "
        "una skill de suelo no pone nada. **Solo huecos**: lo que pre-re ya "
        "trae no se toca, y los tiempos (`Cooldown`, `CastTime`, "
        "`AfterCastActDelay`) tampoco -- que falten significa que pre-re no "
        "impone ese límite, y rellenarlos sería cambiar el balance. "
        "`FixedCastTime` se omite por otra razón: sin `RENEWAL_CAST` el "
        "parser ni lo lee.",
    "report.col.field": "campo rellenado",
    "report.col.skills": "skills",
    "report.col.fields": "campos",
    "report.jobs.r14":
        "Desvíos de casteo corregidos (R14): **{n}** skills en "
        "`db/import/skills_casttype_re.yml`. `skill_get_casttype` "
        "(skill.cpp:301-321) decide con `TargetType` + `NoDamage` a qué "
        "`castend*` va la skill, y los tres métodos de `SkillImpl` son "
        "**no-op**. Estas apuntaban a uno que su clase no sobreescribe: se "
        "comían el cast, el SP y el delay sin hacer nada. Tabla revisada a "
        "mano, no una regla.",
    "report.col.was": "pre-re",
    "report.col.becomes": "pasa a",
    "report.jobs.tables":
        "Tablas de job (bloques con sub-mapa `Jobs:`; los **mixtos** traen "
        "jobs pre-re y solo-renewal a la vez, y se podan en vez de copiarse "
        "enteros):",
    "report.col.jobsinprere": "jobs en pre-re",
    "report.col.blocks": "bloques importados",
    "report.col.pruned": "de ellos podados",
    "report.jobs.statpoint":
        "`statpoint.yml` **no** se importa: pre-re ya cubre los niveles "
        "1..275, los mismos que renewal.",

    # ----------------------------------------------------------------- bases
    "report.bases.title": "Bases copiadas tal cual",
    "report.bases.intro":
        "Renewal las define pero el archivo raíz las importa con `Mode: "
        "Renewal`, así que bajo pre-re no se cargaban. Ver `passthrough.py`.",

    # ---------------------------------------------------------------- spawns
    "report.spawns.title": "Spawns",
    "report.spawns.loaded": "- archivos de spawn renewal cargados: **{n}**",
    "report.spawns.disabled":
        "- archivos pre-re desactivados (renewal cubre sus mapas): **{n}**",
    "report.spawns.untouched":
        "- archivos pre-re intactos (renewal no los cubre): **{n}**",
    "report.spawns.rescued":
        "- líneas de spawn rescatadas: **{lines}** en {maps} mapas que "
        "renewal no cubre",
    "report.spawns.wiring": "- cableado: {what}",
    "report.spawns.notwritten": "no escrito (simulación)",
    "report.spawns.layer.loaded":
        "- archivos de renewal cargados: **{n}** (cubren {maps} mapas)",
    "report.spawns.layer.disabled":
        "- archivos exclusivos de pre-re desactivados: **{n}**",
    "report.spawns.layer.untouched":
        "- archivos exclusivos de pre-re intactos: {n}",
    "report.spawns.layer.rescued": "- líneas rescatadas: {lines} en {maps} "
                                   "mapas",
    "report.spawns.layer.shared":
        "El directorio compartido no se toca: se carga en los dos modos y "
        "renewal está pensado para convivir con él.",
    "report.spawns.brasilis":
        "Brasilis reactivada: **{n}** archivos (ciudad, warps, acceso desde "
        "alberta y guía). Sin quests.",
    "report.spawns.brasilis.missing": "No encontrados: ",
    "report.spawns.withscript":
        "Archivos desactivados que traen lógica de script (verificar que su "
        "equivalente renewal la tenga):",
    "report.spawns.lines": "líneas",

    # ---------------------------------------------------------------- extras
    "report.extras.title": "Extras del servidor",

    # ---------------------------------------------------------------- muestra
    "report.sample.title": "{what} - muestra de conversiones (primeras 15 de "
                           "{total})",
    "report.col.id": "id",
    "report.col.name": "nombre",
    "report.col.renewal": "renewal",
    "report.col.prere": "pre-re",
}
