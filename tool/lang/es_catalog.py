"""Spanish text for the change catalog: blocks, changes and parameters.

Kept apart from es_ui.py because this is the part that grows every time a new
conversion rule is added, while the interface wording barely moves.

The technical *why* of each rule does not live here: it lives in rules.py, next
to the function that implements it and the rAthena source reference that backs
it. This is the summary a user reads.
"""

TEXTS = {
    # ---------------------------------------------------------- los bloques
    "group.items": "Ítems y equipo",
    "group.items.summary":
        "Las 23.000 piezas de equipo, cartas y consumibles que renewal tiene "
        "y pre-re no, con su defensa, su nivel y su poder mágico ajustados a "
        "lo que pre-renewal entiende.",
    "group.mobs": "Monstruos y drops",
    "group.mobs.summary":
        "Los 1.672 monstruos que solo existen en renewal, con su defensa y su "
        "daño traducidos, más los drops nuevos sobre los monstruos clásicos "
        "-- a esos no se les tocan las stats.",
    "group.skills": "Clases de 3rd job",
    "group.skills.summary":
        "Que las clases de 3rd job existan, se puedan alcanzar y sus skills "
        "funcionen de verdad: skills, árbol, tablas de experiencia y el "
        "arreglo de las que cargaban sin hacer nada.",
    "group.bases": "Bases que pre-re no llega a cargar",
    "group.bases.summary":
        "Dos bases que renewal define y pre-re no llega a cargar nunca. Sin "
        "ellas, los drops nuevos pierden sus opciones aleatorias.",
    "group.maps": "Mapas y spawns",
    "group.maps.summary":
        "Que los monstruos aparezcan donde toca: los spawns, warps y mapflags "
        "de renewal sustituyen a los de pre-re donde se solapan, y se "
        "reactiva Brasilis.",
    "group.extra": "Extras del servidor",
    "group.extra.summary":
        "Comodidades de instalación. No convierten contenido, y por eso "
        "vienen apagadas.",

    # ---------------------------------------------------------------- ítems
    "mod.items.import.title": "Importar los ítems que solo existen en renewal",
    "mod.items.import.detail":
        "Copia a db/import/ las entradas de db/re/item_db_*.yml cuyo id no "
        "está en db/pre-re/, repartidas en cinco archivos por tipo (equipo, "
        "headgear, costumes, cartas, etc/usables). Lo que ya existe en pre-re "
        "no se toca. Sin esto, el resto de reglas de ítem no tienen sobre qué "
        "trabajar.",
    "mod.items.level.title": "Bajar WeaponLevel 5 -> 4 y ArmorLevel 2 -> 1",
    "mod.items.level.detail":
        "itemdb.cpp:493 no degrada con gracia: un nivel por encima del tope "
        "pre-re entra como 0, no como el tope. Sin esta conversión las armas "
        "de nivel 5 quedan como nivel 0, peor que una daga de novato.",
    "mod.items.defense.title":
        "Reescalar la defensa de los ítems con curva saturante",
    "mod.items.defense.detail":
        "En pre-re el DEF del equipo suma hacia un tope de 100 = inmunidad, "
        "así que cada pieza tiene que ser chica. La curva (lineal hasta la "
        "rodilla, logarítmica después) reproduce la mediana observada en los "
        "ítems comunes y es monótona: más DEF renewal nunca da menos DEF "
        "pre-re.",
    "mod.items.aegis.title": "Renombrar los AegisName que chocan con pre-re",
    "mod.items.aegis.detail":
        "itemdb.cpp:77-80 indexa por AegisName y DESCARTA ENTERO el segundo "
        "ítem que repita uno. Caso real: pre-re tiene el id 7635 llamado "
        "Sachet y renewal le dio ese nombre al id 28341. Sin esto se pierde "
        "el ítem renewal entero; no es un aviso cosmético.",
    "mod.items.matk.title": "Rescatar el poder mágico de las armas de renewal",
    "mod.items.matk.detail":
        "itemdb.cpp:265 lee 'MagicAttack' dentro de un #ifdef RENEWAL: bajo "
        "pre-re el campo NO SE PARSEA. Ni warning ni error, simplemente no "
        "existe, así que las 829 armas mágicas de renewal entran con su "
        "Attack (40-180, ridículo para un báculo) y cero poder mágico. pre-re "
        "no tiene MATK de arma, pero sí tiene por dónde meterlo: 'bonus "
        "bMatk' lo suma a matk_min y matk_max en status.cpp:6245, en la rama "
        "#ifndef RENEWAL. Se añade ese bonus al Script del arma.",
    "mod.items.atkrate.title":
        "Traducir 'bonus bAtkRate', que en pre-re da error",
    "mod.items.atkrate.detail":
        "pc.cpp:4037-4043 tiene SP_ATK_RATE dentro de un #ifdef RENEWAL, y en "
        "pre-re la rama #else llama a ShowError: 'SP_ATK_RATE is not "
        "supported in Pre-Renewal mode'. Como es en pc_bonus, no salta al "
        "arrancar sino CADA VEZ que alguien equipa el ítem: 1.613 usos que no "
        "hacen nada y además ensucian la consola. Se cambian por 'bonus2 "
        "bAddClass,Class_All,N', que es como pre-re expresa lo mismo (42 usos "
        "en su propia db) y que pc.cpp:4521 atiende sin guarda de modo. La "
        "expresión se conserva tal cual, así que los 207 casos que la "
        "calculan según el refine siguen funcionando.",

    # ------------------------------------------------------------- monstruos
    "mod.mobs.import.title":
        "Importar los monstruos que solo existen en renewal",
    "mod.mobs.import.detail":
        "Copia a db/import/mob_db_re.yml los mobs de db/re/mob_db.yml cuyo id "
        "no está en pre-re. Los mobs que ya existen en pre-re conservan sus "
        "stats intactas pase lo que pase.",
    "mod.mobs.defense.title":
        "Convertir la defensa del monstruo a % de reducción",
    "mod.mobs.defense.detail":
        "Las dos fórmulas no tienen nada que ver: en pre-re el DEF *es* el "
        "porcentaje de daño que se come el mob (battle.cpp:4873), en renewal "
        "sale de una división (battle.cpp:4868). Se traduce a la reducción "
        "equivalente, así que el mob conserva la dureza que tenía por diseño.",
    "mod.mobs.mdef.title": "Limitar la defensa mágica al máximo de pre-re",
    "mod.mobs.mdef.detail":
        "El ratio medido entre las dos bases es ~1.0, así que el valor pasa "
        "sin cambio; lo único que se aplica es el tope de DEFTYPE_MAX (127), "
        "que en pre-re es un signed char.",
    "mod.mobs.attack.title":
        "Reinterpretar el daño mínimo y máximo del monstruo",
    "mod.mobs.attack.detail":
        "No es un cambio de rango, es de SIGNIFICADO (mob.cpp:5107-5116): "
        "pre-re guarda mínimo/máximo y renewal guarda ataque/MATK. Sin esta "
        "conversión el 85% de los mobs renewal queda con máximo menor que "
        "mínimo. El MATK se descarta porque pre-re lo deriva del INT del mob.",
    "mod.mobs.drops.title":
        "Añadir los drops de renewal a los monstruos clásicos",
    "mod.mobs.drops.detail":
        "Añade a los mobs clásicos solo los ítems que pre-re no les daba, y "
        "solo mientras quede hueco bajo el tope. Los rates pre-re no se "
        "tocan: el rate renewal es la mitad (mediana 0.500 exacta) porque "
        "renewal lo compensa con RENEWAL_DROP, que aquí está apagado.",
    "mod.mobs.resistance.title":
        "Quitar la resistencia, que en pre-re no hace nada",
    "mod.mobs.resistance.detail":
        "mob.cpp:5148-5164 mete los dos campos en status.res/mres sin guarda "
        "de modo, así que en pre-re también se cargan. Pero los dos únicos "
        "sitios que los convierten en reducción de daño (battle.cpp:5582 y "
        "6044) están dentro de #ifdef RENEWAL, y las macros "
        "status_get_res/mres no las llama nadie: en pre-re el número NO "
        "reduce nada. Se quita por higiene, no por balance -- 143 mobs de "
        "renewal dirían que tienen 471 de resistencia cuando no tienen "
        "ninguna, mientras los 1.004 de pre-re ni traen el campo. Apagarla no "
        "cambia el juego, solo deja el dato ahí.",
    "mod.refs.remap.title":
        "Arreglar los drops que apuntan a ítems inexistentes",
    "mod.refs.remap.detail":
        "Dos casos con el mismo síntoma (mob.cpp:4889-4891 tira 'Monster "
        "Drops item X does not exist' y el drop se pierde): ítems que renewal "
        "renombró y pre-re conserva con el nombre viejo, y los que R8 acaba "
        "de renombrar. Se remapean al nombre que existe de verdad.",

    # ----------------------------------------------------------- 3rd class
    "mod.skills.import.title":
        "Importar las skills de 3rd job y rellenar las vacías",
    "mod.skills.import.detail":
        "db/pre-re/skill_db.yml define TODAS las skills, pero muchas de 3rd "
        "job solo como cáscara: Id, Name, Description y MaxLevel, sin tipo ni "
        "fórmula de daño. Reservan el id y nada más. Se traen enteras las que "
        "no están y las que están solo como hueco; una skill con definición "
        "real en pre-re se respeta aunque renewal le suba el MaxLevel.",
    "mod.skills.tree.title":
        "Importar el árbol de skills, recortado a lo que existe",
    "mod.skills.tree.detail":
        "El árbol de renewal pide niveles que aquí no existen -- 10 de "
        "KO_JYUMONJIKIRI cuando pre-re la define hasta 5 -- y eso son 124 "
        "líneas de error al arrancar. Recortar en el dato deja el arranque "
        "limpio y el árbol honesto: dice lo que de verdad se puede aprender.",
    "mod.skills.status.title":
        "Reconectar las skills con el estado que provocan",
    "mod.skills.status.detail":
        "Status no es balance, es el mapa que lee skill_get_sc. Sin él la "
        "skill sale con SC_NONE (-1): unas escupen 'Invalid status change' "
        "por consola y otras se gastan el SP y el cast sin hacer nada, en "
        "silencio. Solo rellena huecos: donde pre-re tiene otro Status a "
        "propósito (RG_RAID, MH_STEINWAND) no se toca.",
    "mod.skills.gaps.title":
        "Rellenar el resto de huecos de mecánica de las skills",
    "mod.skills.gaps.detail":
        "Sin Type la skill entra con BF_NONE y no pega; sin TargetType no se "
        "puede lanzar; sin Unit una skill de suelo no pone nada. Solo huecos: "
        "lo que pre-re ya trae no se toca, y los tiempos (Cooldown, CastTime, "
        "delays) tampoco, porque que falten significa que pre-re no impone "
        "ese límite y rellenarlos sería cambiar el balance.",
    "mod.skills.casttype.title":
        "Corregir las skills que se lanzan y no hacen nada",
    "mod.skills.casttype.detail":
        "skill_get_casttype decide con TargetType + NoDamage a qué castend* "
        "va la skill, y los tres métodos de SkillImpl son no-op. Siete skills "
        "de pre-re apuntan a uno que su clase no sobreescribe: se comen el "
        "cast, el SP y el delay sin hacer nada. Es una tabla revisada a mano, "
        "skill por skill, no una regla general.",
    "mod.jobs.tables.title":
        "Importar las tablas de job (experiencia, stats, HP/SP)",
    "mod.jobs.tables.detail":
        "job_exp.yml, job_stats.yml y job_basepoints.yml, solo para los jobs "
        "que pre-re no define. Los bloques MIXTOS -- los que listan jobs de "
        "las dos eras a la vez -- se podan en vez de copiarse enteros, o "
        "pisarían el balance de las clases 1st y 2nd. statpoint.yml no se "
        "importa: pre-re ya cubre los mismos niveles.",

    # ---------------------------------------------------------------- bases
    "mod.bases.randomopt.title": "Copiar las bases de opciones aleatorias",
    "mod.bases.randomopt.detail":
        "Aquí no hay nada que convertir: el problema es que el archivo raíz "
        "las importa con 'Mode: Renewal', así que bajo pre-re no se cargan "
        "nunca. Sin ellas, cada drop renewal que referencie un grupo suelta "
        "'Unknown random option group' y entra sin opciones. Eran 143 avisos "
        "al arrancar. La mecánica en sí funciona en pre-re: mob.cpp:2485 no "
        "está dentro de ningún #ifdef RENEWAL.",

    # ----------------------------------------------------------------- mapa
    "mod.spawns.mobs.title":
        "Sustituir los spawns donde renewal y pre-re se solapan",
    "mod.spawns.mobs.detail":
        "Se detecta por COBERTURA DE MAPAS, no por nombre de archivo. De cada "
        "archivo de spawn pre-re que algún .conf encola de verdad: si renewal "
        "cubre todos sus mapas se desactiva con 'delnpc:', si cubre algunos "
        "se desactiva y se rescatan las líneas de los mapas que renewal no "
        "toca, y si no cubre ninguno se deja intacto.",
    "mod.spawns.warps.title": "Resolver los warps con el mismo criterio",
    "mod.spawns.warps.detail":
        "El directorio compartido npc/warps/ se carga en los dos modos y no "
        "se toca: renewal está pensado para convivir con él. Solo se "
        "sustituyen los archivos exclusivos de pre-re cuyos mapas cubre "
        "renewal. El guildcastles.txt de renewal se excluye a propósito: usa "
        "WoeTETimeStart(), que bajo pre-re no existe y da error de parseo.",
    "mod.spawns.mapflags.title": "Resolver los mapflags con el mismo criterio",
    "mod.spawns.mapflags.detail":
        "Igual que los warps: npc/mapflag/ es compartido y no se toca, y solo "
        "se sustituyen los 4 archivos exclusivos de pre-re cuyos mapas cubren "
        "los 21 de renewal.",
    "mod.spawns.brasilis.title": "Reactivar Brasilis",
    "mod.spawns.brasilis.detail":
        "pre-re desactiva la zona entera a propósito (solo existió en bRO y "
        "jRO). Como los spawns de renewal SÍ cubren brasilis y bra_dun, sin "
        "reactivarla quedaría un montón de mobs donde el jugador no puede "
        "llegar. Se reactivan ciudad, warps, el acceso desde alberta con las "
        "coordenadas pre-re y la guía. Sin quests: quedan fuera del alcance.",

    # --------------------------------------------------------------- extras
    "mod.extra.gitignore.title":
        "Dejar de ignorar /db/import en el .gitignore",
    "mod.extra.gitignore.detail":
        "Para poder versionar la capa generada junto al servidor. Cambia una "
        "línea de .gitignore y nada más.",
    "mod.extra.mapcache.title":
        "Renombrar el map cache para liberar un hueco de mapas",
    "mod.extra.mapcache.detail":
        "Renombra db/map_cache.dat a db/map_cache_re.dat y parchea "
        "src/map/map.cpp para dejar libre el slot de db/import/ como sitio "
        "donde poner mapas custom.",
    "mod.extra.mapcache.warn":
        "es el ÚNICO cambio en src/ y OBLIGA A RECOMPILAR el servidor",

    # ----------------------------------------------------------- parametros
    "param.item_def_knee.label": "Rodilla de la curva de defensa de ítem",
    "param.item_def_knee.help":
        "Por debajo de este DEF renewal la conversión es lineal (def/2); por "
        "encima satura logarítmicamente. 10 es el valor aprendido de los 878 "
        "ítems que existen en las dos bases; subirlo hace el equipo renewal "
        "más tocho, bajarlo lo aplana antes.",
    "param.aegis_suffix.label": "Sufijo para los AegisName duplicados",
    "param.aegis_suffix.help":
        "Lo que se le pega al nombre del ítem renewal cuando choca con uno de "
        "pre-re. Solo se ve en scripts que referencien el ítem por nombre.",
    "param.mob_atk_spread.label": "Reparto entre daño máximo y mínimo",
    "param.mob_atk_spread.help":
        "En pre-re Attack es el mínimo y Attack2 el máximo; renewal solo da "
        "un ataque base. El máximo se deriva multiplicando por este factor. "
        "1.28 es la mediana medida sobre los 934 mobs comunes a las dos "
        "bases.",
    "param.max_mob_drop.label": "Tope de drops por monstruo",
    "param.max_mob_drop.help":
        "MAX_MOB_DROP del motor (mob.hpp:27) es 10 y lo que pase de ahí lo "
        "descarta el propio servidor. Bajarlo es la forma conservadora de "
        "dejar sitio libre para drops propios del servidor.",
    "param.matk_scale.label": "Escala del poder mágico que se traduce",
    "param.matk_scale.help":
        "En porcentaje. 100 traslada el MagicAttack de renewal tal cual: un "
        "báculo de 150 da 'bonus bMatk,150'. Bajarlo suaviza las armas "
        "mágicas de renewal frente al equipo pre-re, que no tiene MATK de "
        "arma con el que compararse. 0 desactiva la traducción.",
    "param.skill_status_min_id.label":
        "Primer id de skill que recibe el enlace Status",
    "param.skill_status_min_id.help":
        "Por debajo de este id la ausencia de 'Status' en pre-re es una "
        "decisión deliberada, no un olvido: ahí manda el balance clásico. 700 "
        "es donde empieza el bloque de skills de la era renewal.",
}
