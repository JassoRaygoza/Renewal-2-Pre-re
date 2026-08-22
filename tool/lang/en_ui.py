"""English catalog. Keys must match lang/es.py exactly; tests enforce it."""

TEXTS = {
    # ------------------------------------------------------------- intro
    "app.tagline": "Brings renewal content to a pre-renewal server. The "
                   "engine's mechanics are left alone: what gets adapted is "
                   "the data, so that it fits inside them.",
    "app.tagline2": "Whatever your server already has is left untouched.",

    # ------------------------------------------------------ step 1: path
    "step.counter": "Step {n} of {total}",
    "step.server": "Which server?",
    "step.server.help": "The root folder of your rAthena: the one with db/, "
                        "npc/ and conf/ inside. You can drag it here from the "
                        "file explorer.",
    "step.server.ask": "Folder",
    "step.server.missing": "no such folder: {path}",
    "step.server.notrathena": "that is not a complete rAthena. I cannot find:",
    "step.server.found": "rAthena found: {path}",
    "renewal.on": "that server has RENEWAL TURNED ON",
    "renewal.on.1": "This tool is for pre-renewal servers. With RENEWAL on it",
    "renewal.on.2": "is not needed: the content already loads from db/re/.",
    "renewal.on.3": "Comment out '#define RENEWAL' in src/config/renewal.hpp.",
    "renewal.off": "this is a pre-renewal server (RENEWAL is off)",

    # ----------------------------------------------------- step 2: scope
    "step.scope": "What do you want to convert?",
    "step.scope.ask": "Option",
    "step.scope.badnumber": "type a number from the list",
    "quick.all": "Everything",
    "quick.all.desc": "Content, 3rd job classes, databases and maps. This is "
                      "the recommended one.",
    "quick.data": "Content only",
    "quick.data.desc": "Items, monsters and drops. Leaves classes and maps "
                       "alone.",
    "quick.classes": "3rd job classes only",
    "quick.classes.desc": "Skills, skill tree and job tables. Nothing else.",
    "quick.manual": "Pick by hand",
    "quick.manual.desc": "I show you the blocks one by one and you decide.",
    "recommended": "recommended",

    # ---------------------------------------------------------- the menu
    "menu.blocks": "The blocks",
    "menu.blocks.help1": "Type a number to turn a block on or off.",
    "menu.blocks.help2": "'open 3' opens block 3 so you can fine-tune it "
                         "change by change.",
    "menu.blocks.help3": "Press Enter when you are happy with it.",
    "menu.blocks.ask": "{n} selected",
    "menu.blocks.empty": "you have not left a single change selected",
    "menu.blocks.quit": "Quit without doing anything?",
    "menu.block.help1": "A number toggles it. 'info 2' explains change 2 in "
                        "detail.",
    "menu.block.help2": "Enter to go back to the blocks.",
    "menu.block.ask": "Option",
    "menu.block.locked": "  (needs the first one on the list)",
    "menu.cmd.open": "open",
    "menu.cmd.info": "info",
    "menu.cmd.continue": "continue",
    "menu.cmd.back": "back",
    "menu.cmd.quit": "quit",
    "menu.cmd.apply": "apply",
    "menu.cmd.cancel": "cancel",
    "menu.usage.open": "usage: open <block number>",
    "menu.usage.info": "usage: info <number>",
    "menu.dontunderstand": "I do not understand '{input}'",
    "count.changes.one": "{n} change",
    "count.changes.many": "{n} changes",
    "count.blocks.one": "{n} block",
    "count.blocks.many": "{n} blocks",
    "state.off": "off",
    "state.xofy": "{on} of {total}",

    # ------------------------------------------------------------ detail
    "detail.needs": "Needs: ",
    "detail.writes": "Writes to the server:",
    "detail.tunable": "You can tune:",
    "detail.back": "Enter to go back",

    # -------------------------------------------------------- parameters
    "params.title": "Advanced values",
    "params.none": "nothing you selected has anything to tune",
    "params.intro": "The defaults come from measuring both databases. "
                    "Changing them is a decision about your server, not a "
                    "fix. Enter keeps the current one.",
    "params.range": "between {min} and {max}",
    "params.bad": "that value will not do: {reason}",

    # ----------------------------------------------------- confirmation
    "step.confirm": "Confirm",
    "confirm.server": "Server",
    "confirm.applies": "Applying",
    "confirm.applies.value": "{changes} changes across {blocks}",
    "confirm.writes": "Writing",
    "confirm.writes.value": "server files",
    "confirm.changed": "Changed values",
    "confirm.mode": "Mode",
    "confirm.mode.dry": "DRY RUN, nothing gets written",
    "confirm.enter.apply": "Enter    apply",
    "confirm.enter.dry": "Enter    dry run",
    "confirm.enter.cancel": "Enter    cancel (because of the warning above)",
    "confirm.opt.applyanyway": "apply    do it anyway",
    "confirm.opt.files": "f        show the list of files",
    "confirm.opt.params": "t        tune the advanced values",
    "confirm.opt.dryon": "d        try a dry run first",
    "confirm.opt.dryoff": "d        apply for real",
    "confirm.opt.cancel": "c        cancel",
    "confirm.ask": "What do I do",
    "confirm.renewal.title": "WARNING: that server has RENEWAL TURNED ON",
    "confirm.renewal.body": "This layer loads in both modes, so on a renewal "
                            "server it does not just sit there: it gets in "
                            "the way. It would override renewal values with "
                            "pre-re converted ones and queue up spawns that "
                            "are already loaded (duplicate monsters).",
    "confirm.renewal.fix": "If what you want is to turn that server "
                           "pre-renewal, switch RENEWAL off in "
                           "src/config/renewal.hpp, rebuild, and run this "
                           "again.",
    "files.title": "The {n} files that get written",
    "files.footer": "Nothing else is touched: db/pre-re/ and db/re/ stay as "
                    "they are.",

    # --------------------------------------------------------- execution
    "run.tests": "Checking the tool",
    "run.tests.ok": "{what}: all good",
    "run.tests.fail": "{what}: there are failing tests ({file})",
    "run.tests.abort": "nothing gets converted while any test is red",
    "run.tests.rules": "conversion rules",
    "run.tests.plan": "plan and parameters",
    "run.tests.lang": "language catalogs",
    "run.converting": "Converting",
    "run.dry": "DRY RUN: nothing will be written to the server",
    "run.slow": "about 30,000 entries; this can take up to a minute",
    "run.items": "reading items...",
    "run.mobs": "reading monsters...",
    "run.jobs": "reading 3rd class jobs and skills...",
    "run.bases": "copying the renewal-only databases...",
    "run.spawns": "working out the spawns...",
    "run.extras": "applying the server extras...",
    "run.missingfile": "a server file is missing: {path}",
    "run.done": "converted in {seconds} s",
    "run.report": "report: {path}",
    "verify.title": "Verifying what was generated",
    "verify.needyaml": "skipped: PyYAML is required  ->  pip install pyyaml",
    "verify.ok": "all good",
    "verify.fail": "what was generated does NOT pass verification",
    "verify.fulloutput": "full output in {path}",
    "audit.title": "Auditing the 3rd job skills",
    "audit.failed": "the audit could not be completed",
    "audit.none": "0 broken skills",
    "audit.some": "{n} broken skills: see them in the report",
    "audit.report": "report: {path}",
    "done.title": "Done",
    "done.dry": "that was a dry run: your server has not been touched",
    "done.files": "{n} files generated in db/import/ ({mb} MB)",
    "done.next": "Next step",
    "done.recompile": "{n}. REBUILD the server: there is a change in "
                      "src/map/map.cpp",
    "done.startserver": "{n}. Start the map-server and read the log.",
    "done.noerrors": "There should be no [Error] at all. If there is, send it "
                     "whole:",
    "done.rerun": "this can be run again as many times as needed.",

    # ------------------------------------------------------------ cancel
    "cancelled": "cancelled, nothing has been touched",
    "cancelled.short": "cancelled",
    "crash.title": "something went wrong and the conversion stopped here",
    "crash.log": "the full details are in {path}",
    "crash.screenlog": "and everything that went to the screen, in {path}",
    "crash.sendit": "send me those two files and I will look into it.",
    "press.enter": "  Press Enter to close. ",
    "ask.yesno": "answer y or n",
    "yes.letters": "y,yes,s,si",
    "no.letters": "n,no",
    "yn.default.yes": "Y/n",
    "yn.default.no": "y/N",
    "badpath": "the path you passed is not an rAthena: {path}",
    "auto.needrepo": "-y mode needs --repo",
    "auto.notrathena": "'{path}' does not look like a convertible rAthena. "
                       "Missing:",

    # --------------------------------------------------------- undo.py
    "undo.nothing": "There is nothing from this tool to remove in {path}.",
    "undo.would": "This would be removed from {path}:",
    "undo.will": "Removing from {path}:",
    "undo.folder": "folder",
    "undo.conf": "{file}  ({n} import line(s))",
    "undo.foreign": "These are NOT touched, they do not carry the tool's "
                    "signature:",
    "undo.dryrun": "Nothing was deleted. Add --apply to do it for real.",
    "undo.done": "Removed {n} items. db/pre-re/ and db/re/ were not touched.",
    "undo.nofolder": "no such folder: {path}",

    # ------------------------------------------------------------ extras
    'extras.gitignore.absent': '.gitignore: not there, nothing to do',
    'extras.gitignore.already': '.gitignore: /db/import was already un-ignored',
    'extras.gitignore.notfound': ".gitignore: could not find the '/db/import' line; check it by hand",
    'extras.gitignore.would': '.gitignore: /db/import would be un-ignored (dry run)',
    'extras.gitignore.done': '.gitignore: /db/import is no longer ignored',
    'extras.mapcache.nosource': 'map cache: src/map/map.cpp is not there, skipped',
    'extras.mapcache.already': 'map cache: map.cpp was already patched',
    'extras.mapcache.patched': 'map cache: src/map/map.cpp patched (REBUILD REQUIRED)',
    'extras.mapcache.would': 'map cache: src/map/map.cpp would be patched (dry run)',
    'extras.mapcache.notfound': "map cache: could not find 'db/map_cache.dat' in map.cpp, skipped",
    'extras.mapcache.renamed': 'map cache: db/map_cache.dat -> db/map_cache_re.dat',
    'extras.mapcache.wouldrename': 'map cache: db/map_cache.dat would be renamed (dry run)',
}
