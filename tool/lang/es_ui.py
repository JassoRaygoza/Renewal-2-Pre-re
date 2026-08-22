"""Spanish catalog. Keys must match lang/en.py exactly; tests enforce it."""

TEXTS = {
    # ------------------------------------------------------------ portada
    "app.tagline": "Trae el contenido de renewal a un servidor pre-renewal. "
                   "Las mecánicas del motor no se tocan: lo que se adapta son "
                   "los datos, para que quepan dentro de ellas.",
    "app.tagline2": "Lo que ya existe en tu servidor se deja intacto.",

    # ------------------------------------------------------- paso 1: ruta
    "step.counter": "Paso {n} de {total}",
    "step.server": "¿Qué servidor?",
    "step.server.help": "La carpeta raíz de tu rAthena: la que tiene dentro "
                        "db/, npc/ y conf/. Puedes arrastrarla aquí desde el "
                        "explorador.",
    "step.server.ask": "Carpeta",
    "step.server.missing": "no existe esa carpeta: {path}",
    "step.server.notrathena": "ahí no hay un rAthena completo. No encuentro:",
    "step.server.found": "rAthena encontrado: {path}",
    "renewal.on": "ese servidor tiene RENEWAL ENCENDIDO",
    "renewal.on.1": "Esta herramienta es para servidores pre-renewal. Con "
                    "RENEWAL",
    "renewal.on.2": "puesto no hace falta: el contenido ya carga solo desde "
                    "db/re/.",
    "renewal.on.3": "Comenta '#define RENEWAL' en src/config/renewal.hpp.",
    "renewal.off": "es un servidor pre-renewal (RENEWAL está apagado)",

    # -------------------------------------------------- paso 2: alcance
    "step.scope": "¿Qué quieres convertir?",
    "step.scope.ask": "Opción",
    "step.scope.badnumber": "escribe un número de la lista",
    "quick.all": "Todo",
    "quick.all.desc": "Contenido, clases de 3rd job, bases y mapas. Es lo "
                      "recomendado.",
    "quick.data": "Solo el contenido",
    "quick.data.desc": "Ítems, monstruos y drops. No toca las clases ni los "
                       "mapas.",
    "quick.classes": "Solo las clases de 3rd job",
    "quick.classes.desc": "Skills, árbol de skills y tablas de job. Nada más.",
    "quick.manual": "Elegir a mano",
    "quick.manual.desc": "Te enseño los bloques uno a uno y decides.",
    "recommended": "recomendado",

    # ----------------------------------------------------------- el menu
    "menu.blocks": "Los bloques",
    "menu.blocks.help1": "Escribe un número para encender o apagar un bloque.",
    "menu.blocks.help2": "'ver 3' abre el bloque 3 y te deja afinarlo cambio "
                         "a cambio.",
    "menu.blocks.help3": "Enter cuando lo tengas.",
    "menu.blocks.ask": "{n} seleccionados",
    "menu.blocks.empty": "no has dejado ningún cambio seleccionado",
    "menu.blocks.quit": "¿Salir sin hacer nada?",
    "menu.block.help1": "Un número enciende o apaga. 'info 2' explica el "
                        "cambio 2 en detalle.",
    "menu.block.help2": "Enter para volver a los bloques.",
    "menu.block.ask": "Opción",
    "menu.block.locked": "  (necesita el primero de la lista)",
    "menu.cmd.open": "ver",
    "menu.cmd.info": "info",
    "menu.cmd.continue": "seguir",
    "menu.cmd.back": "volver",
    "menu.cmd.quit": "salir",
    "menu.cmd.apply": "aplicar",
    "menu.cmd.cancel": "cancelar",
    "menu.usage.open": "uso: ver <número de bloque>",
    "menu.usage.info": "uso: info <número>",
    "menu.dontunderstand": "no entiendo '{input}'",
    "count.changes.one": "{n} cambio",
    "count.changes.many": "{n} cambios",
    "count.blocks.one": "{n} bloque",
    "count.blocks.many": "{n} bloques",
    "state.off": "apagado",
    "state.xofy": "{on} de {total}",

    # ---------------------------------------------------------- detalle
    "detail.needs": "Necesita: ",
    "detail.writes": "Escribe en el servidor:",
    "detail.tunable": "Se puede ajustar:",
    "detail.back": "Enter para volver",

    # -------------------------------------------------------- parametros
    "params.title": "Valores avanzados",
    "params.none": "lo que has seleccionado no tiene nada que ajustar",
    "params.intro": "Los valores por defecto salen de medir las dos bases de "
                    "datos. Cambiarlos es una decisión de tu servidor, no un "
                    "arreglo. Enter deja el que está.",
    "params.range": "entre {min} y {max}",
    "params.bad": "ese valor no vale: {reason}",

    # ------------------------------------------------------ confirmacion
    "step.confirm": "Confirmar",
    "confirm.server": "Servidor",
    "confirm.applies": "Se aplican",
    "confirm.applies.value": "{changes} cambios en {blocks}",
    "confirm.writes": "Se escriben",
    "confirm.writes.value": "archivos del servidor",
    "confirm.changed": "Valores cambiados",
    "confirm.mode": "Modo",
    "confirm.mode.dry": "SIMULACIÓN, no se escribe nada",
    "confirm.enter.apply": "Enter    aplicar",
    "confirm.enter.dry": "Enter    simular",
    "confirm.enter.cancel": "Enter    cancelar (por el aviso de arriba)",
    "confirm.opt.applyanyway": "aplicar  hacerlo de todas formas",
    "confirm.opt.files": "a        ver la lista de archivos",
    "confirm.opt.params": "v        ajustar los valores avanzados",
    "confirm.opt.dryon": "s        probar primero en simulación",
    "confirm.opt.dryoff": "s        aplicar de verdad",
    "confirm.opt.cancel": "n        cancelar",
    "confirm.ask": "Qué hago",
    "confirm.renewal.title": "ATENCIÓN: ese servidor tiene RENEWAL ENCENDIDO",
    "confirm.renewal.body": "Esta capa se carga en los dos modos, así que en "
                            "un servidor renewal no sobra: estorba. Pisaría "
                            "los valores renewal con los convertidos a pre-re "
                            "y volvería a cargar spawns que ya están cargados "
                            "(mobs duplicados).",
    "confirm.renewal.fix": "Si lo que quieres es pasar ese servidor a "
                           "pre-renewal, apaga RENEWAL en "
                           "src/config/renewal.hpp, recompila y vuelve a "
                           "ejecutar esto.",
    "files.title": "Los {n} archivos que se escriben",
    "files.footer": "Nada más se toca: db/pre-re/ y db/re/ se quedan como "
                    "están.",

    # -------------------------------------------------------- ejecucion
    "run.tests": "Comprobando la herramienta",
    "run.tests.ok": "{what}: todo correcto",
    "run.tests.fail": "{what}: hay pruebas que fallan ({file})",
    "run.tests.abort": "no se convierte nada mientras haya pruebas en rojo",
    "run.tests.rules": "reglas de conversión",
    "run.tests.plan": "plan y parámetros",
    "run.tests.lang": "catálogos de idioma",
    "run.converting": "Convirtiendo",
    "run.dry": "SIMULACIÓN: no se va a escribir nada en el servidor",
    "run.slow": "son unas 30.000 entradas; puede tardar hasta un minuto",
    "run.items": "leyendo ítems...",
    "run.mobs": "leyendo monstruos...",
    "run.jobs": "leyendo jobs y skills de 3rd class...",
    "run.bases": "copiando las bases renewal-only...",
    "run.spawns": "resolviendo spawns...",
    "run.extras": "aplicando los extras del servidor...",
    "run.missingfile": "falta un archivo en el servidor: {path}",
    "run.done": "convertido en {seconds} s",
    "run.report": "reporte: {path}",
    "verify.title": "Verificando lo generado",
    "verify.needyaml": "se salta: hace falta PyYAML  ->  pip install pyyaml",
    "verify.ok": "todo correcto",
    "verify.fail": "lo generado NO pasa la verificación",
    "verify.fulloutput": "salida completa en {path}",
    "audit.title": "Auditando las skills de 3rd job",
    "audit.failed": "la auditoría no se pudo completar",
    "audit.none": "0 skills rotas",
    "audit.some": "{n} skills rotas: míralas en el informe",
    "audit.report": "informe: {path}",
    "done.title": "Listo",
    "done.dry": "era una simulación: tu servidor no se ha tocado",
    "done.files": "{n} archivos generados en db/import/ ({mb} MB)",
    "done.next": "Siguiente paso",
    "done.recompile": "{n}. RECOMPILAR el servidor: hay un cambio en "
                      "src/map/map.cpp",
    "done.startserver": "{n}. Arrancar el map-server y mirar el log.",
    "done.noerrors": "No debería salir ningún [Error]. Si sale, mándalo "
                     "entero:",
    "done.rerun": "esto se puede volver a ejecutar tantas veces como haga "
                  "falta.",

    # --------------------------------------------------------- cancelar
    "cancelled": "cancelado, no se ha tocado nada",
    "cancelled.short": "cancelado",
    "crash.title": "algo ha fallado y la conversión se ha parado aquí",
    "crash.log": "el detalle completo está en {path}",
    "crash.screenlog": "y todo lo que salió por pantalla, en {path}",
    "crash.sendit": "mándame esos dos archivos y lo miro.",
    "press.enter": "  Pulsa Enter para cerrar. ",
    "ask.yesno": "responde s o n",
    "yes.letters": "s,si,sí,y,yes",
    "no.letters": "n,no",
    "yn.default.yes": "S/n",
    "yn.default.no": "s/N",
    "badpath": "la ruta que pasaste no es un rAthena: {path}",
    "auto.needrepo": "en modo -y hace falta --repo",
    "auto.notrathena": "'{path}' no parece un rAthena convertible. Falta:",

    # -------------------------------------------------------- undo.py
    "undo.nothing": "En {path} no hay nada de la herramienta que quitar.",
    "undo.would": "Se quitaría de {path}:",
    "undo.will": "Se quita de {path}:",
    "undo.folder": "carpeta",
    "undo.conf": "{file}  ({n} línea(s) de import)",
    "undo.foreign": "Estos NO se tocan, no llevan la firma de la herramienta:",
    "undo.dryrun": "No se ha borrado nada. Añade --aplicar para hacerlo de "
                   "verdad.",
    "undo.done": "Quitados {n} elementos. db/pre-re/ y db/re/ no se han "
                 "tocado.",
    "undo.nofolder": "no existe la carpeta: {path}",

    # ------------------------------------------------------------ extras
    'extras.gitignore.absent': '.gitignore: no existe, no se toca',
    'extras.gitignore.already': '.gitignore: /db/import ya estaba desmarcado',
    'extras.gitignore.notfound': ".gitignore: no encontré la línea '/db/import'; revísalo a mano",
    'extras.gitignore.would': '.gitignore: se desmarcaría /db/import (simulación)',
    'extras.gitignore.done': '.gitignore: /db/import ya no se ignora',
    'extras.mapcache.nosource': 'map cache: no existe src/map/map.cpp, se omite',
    'extras.mapcache.already': 'map cache: map.cpp ya estaba parcheado',
    'extras.mapcache.patched': 'map cache: src/map/map.cpp parcheado (HAY QUE RECOMPILAR)',
    'extras.mapcache.would': 'map cache: se parchearía src/map/map.cpp (simulación)',
    'extras.mapcache.notfound': "map cache: no encontré 'db/map_cache.dat' en map.cpp, se omite",
    'extras.mapcache.renamed': 'map cache: db/map_cache.dat -> db/map_cache_re.dat',
    'extras.mapcache.wouldrename': 'map cache: se renombraría db/map_cache.dat (simulación)',
}
