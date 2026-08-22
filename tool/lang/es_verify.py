"""Spanish text for verify.py, the independent check of what was generated."""

TEXTS = {
    "v.missingfile": "falta el archivo {path}",
    "v.unreadable": "{path} no se puede leer: {error}",

    "v.1": "Los {n} archivos generados parsean como YAML válido",
    "v.2": "Header Type/Version coinciden con los de db/pre-re/",
    "v.2.prere": "(pre-re usa v{v})",
    "v.3": "Cada 'Path' de Footer/Imports apunta a un archivo que existe",
    "v.4": "AegisName único entre db/pre-re/ y lo generado "
           "(itemdb.cpp:77-80)",
    "v.4.names": "{n} ítems generados, 0 AegisName repetidos "
                 "(repetidos: {clashes})",
    "v.4.ids": "ningún id generado pisa uno de pre-re (pisados: {clashes})",
    "v.5": "Niveles de equipo dentro del tope pre-re (mmo.hpp:136-139)",
    "v.5.weapon": "ningún WeaponLevel por encima de 4 ({bad})",
    "v.5.armor": "ningún ArmorLevel por encima de 1 ({bad})",
    "v.5.defense": "ningún Defense por encima de DEFTYPE_MAX 127 ({bad})",
    "v.6": "Monstruos: Attack2 >= Attack y DEF/MDEF en rango (R2/R4/R6)",
    "v.6.inverted": "{n} monstruos, 0 con máximo por debajo del mínimo ({bad})",
    "v.6.range": "ninguno con DEF/MDEF por encima de 127 ({bad})",
    "v.6.resistance": "R17: ninguno conserva Resistance/MagicResistance, que "
                      "pre-re carga pero no usa ({bad}); en db/pre-re/ son {n}",
    "v.7": "Drops fusionados: ninguno pasa de MAX_MOB_DROP=10 (mob.hpp:27)",
    "v.7.orphans": "todos los monstruos parcheados existen en pre-re ({bad})",
    "v.7.overcap": "ninguno pasa de 10 drops ({bad})",
    "v.7.duplicated": "ningún ítem duplicado sobre el mismo monstruo ({bad})",
    "v.8": "Las referencias 'Item:' de los drops existen (mob.cpp:4889)",
    "v.8.unknown": "0 drops apuntan a un ítem inexistente ({bad})",
    "v.9": "Skills: el árbol no pide más nivel del que la skill tiene (R11)",
    "v.9.undefined": "toda skill del árbol tiene entrada en skill_db ({bad})",
    "v.9.overmax": "ningún nivel por encima del máximo real ({bad})",
    "v.10": "Parches quirúrgicos: solo campos, nunca una skill redefinida",
    "v.10.only": "{file}: solo {fields} ({bad})",
    "v.10.gapsonly": "skills_mechanics_re.yml solo rellena huecos, no pisa "
                     "nada ({bad})",
    "v.10.existing": "los parches solo caen sobre skills que pre-re ya define "
                     "({bad})",
    "v.11": "Jobs: no se pisa ningún job que pre-re ya define",
    "v.11.clash": "{file}: {n} jobs, 0 chocan con pre-re ({bad})",
    "v.12": "npc/: todas las rutas del conf generado existen",
    "v.12.paths": "{npc} 'npc:' y {delnpc} 'delnpc:', todas apuntando a un "
                  "archivo real ({bad})",
    "v.12.once": "scripts_custom.conf importa el conf una sola vez",
    "v.13": "Todo lo generado se cuelga de la cadena de carga del servidor",
    "v.13.chain": "{root} importa {expected}",
    "v.14": "R15/R16: lo que renewal guarda donde pre-re ni mira",
    "v.14.atkrate": "0 ítems conservan bAtkRate, que en pre-re da error "
                    "({bad})",
    "v.14.matk": "las {n} armas con MagicAttack llevan su bonus bMatk ({bad})",
    "v.14.addclass": "{n} ítems usan ya el bAddClass equivalente",
    "v.summary.ok": "{ok} comprobaciones pasadas, 0 fallidas",
    "v.summary.bad": "{ok} comprobaciones pasadas, {bad} FALLIDAS:",
}
