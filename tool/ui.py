"""The console interface.

No external dependencies, and no decisions: everything this module draws comes
from plan.py, and every word it prints comes from lang/.

Two ideas drive the design:

1. The short path has to be short. Anyone who wants the whole conversion
   answers three things -- folder, "everything", "yes" -- and that is it. The
   26 changes and the 6 parameters are there for whoever wants them, not in
   the way of everyone else.

2. Blocks come before rules. A flat list of 26 lines with keys like
   'skills.casttype' tells nobody anything; six blocks with one sentence each
   do. Inside a block, whoever wants to can fine-tune.

Colour is plain ANSI, which the Windows 10 console only understands once
ENABLE_VIRTUAL_TERMINAL_PROCESSING is switched on. If that fails, or if the
output is being redirected to a file, colour is dropped and the symbols fall
back to ASCII; the text still reads fine.
"""
import os
import shutil
import sys
import textwrap
import unicodedata

import lang
import plan as P

# ------------------------------------------------------------------- console
_COLOR = False
_UNICODE = False

RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BLUE = "\033[94m"
GREY = "\033[90m"

# Symbols, with an ASCII fallback for consoles that cannot do UTF-8.
_SYMBOLS = {
    "on": ("✓", "x"),
    "off": (" ", " "),
    "rule": ("─", "-"),
    "bullet": ("•", "*"),
    "arrow": ("→", "->"),
}


def enable_console() -> None:
    """Switch on colour and UTF-8 if the terminal can take them."""
    global _COLOR, _UNICODE
    if os.name == "nt":
        try:
            import ctypes
            kernel = ctypes.windll.kernel32
            handle = kernel.GetStdHandle(-11)
            mode = ctypes.c_uint32()
            if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel.SetConsoleMode(handle, mode.value | 0x0004)
                _COLOR = True
            kernel.SetConsoleOutputCP(65001)
        except Exception:
            pass
    else:
        _COLOR = sys.stdout.isatty()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        _UNICODE = True
    except Exception:
        _UNICODE = False
    if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
        _COLOR = False


_ANSI = None


class _Tee:
    """Writes to the console and to a file, without the colour codes.

    It exists for one concrete reason: if the window closes -- because the
    program crashes, because somebody closes it, because Windows decides it is
    done -- the user is left with no idea what happened. With this, the full
    log is always in reports/.
    """

    def __init__(self, console, handle):
        self.console = console
        self.handle = handle

    def write(self, text):
        self.console.write(text)
        try:
            self.handle.write(_ANSI.sub("", text))
            self.handle.flush()
        except Exception:
            pass
        return len(text)

    def flush(self):
        self.console.flush()

    def isatty(self):
        return self.console.isatty()

    def __getattr__(self, name):
        return getattr(self.console, name)


def log_to(path: str) -> None:
    """Start mirroring everything printed into a log file."""
    global _ANSI
    import re
    _ANSI = re.compile(r"\033\[[0-9;]*m")
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        handle = open(path, "w", encoding="utf-8", newline="\n")
    except Exception:
        return
    sys.stdout = _Tee(sys.stdout, handle)


def sym(name: str) -> str:
    unicode_form, ascii_form = _SYMBOLS[name]
    return unicode_form if _UNICODE else ascii_form


def plain(text: str) -> str:
    """Strip accents when the console cannot render them."""
    if _UNICODE:
        return text
    return "".join(ch for ch in unicodedata.normalize("NFD", text)
                   if unicodedata.category(ch) != "Mn")


def color(text: str, *codes: str) -> str:
    if not _COLOR or not codes:
        return text
    return "".join(codes) + text + RESET


def width() -> int:
    return max(64, min(shutil.get_terminal_size((92, 25)).columns, 92))


class Cancelled(Exception):
    """The user bailed out (Ctrl-C, Ctrl-Z or 'quit')."""


# ---------------------------------------------------------------- primitives
def paragraph(text: str, indent: int = 6, tone: str = GREY) -> None:
    for line in textwrap.wrap(plain(text), width=width() - indent) or [""]:
        print(" " * indent + color(line, tone))


def heading(text: str) -> None:
    """Header for one phase of the run."""
    print()
    print(color("  " + plain(text), BOLD))
    print(color("  " + sym("rule") * (width() - 4), GREY))


def step(number: int, total: int, text: str) -> None:
    """Header for one step of the wizard, with the progress in plain sight."""
    print()
    print(color(f"  {lang.t('step.counter', n=number, total=total)}  ", GREY)
          + color(plain(text), BOLD, CYAN))
    print(color("  " + sym("rule") * (width() - 4), GREY))


def ok(text: str) -> None:
    print(f"  {color('ok', GREEN, BOLD)}    {plain(text)}")


def warn(text: str) -> None:
    print(f"  {color('!', YELLOW, BOLD)}     {plain(text)}")


def error(text: str) -> None:
    print(f"  {color('ERROR', RED, BOLD)} {plain(text)}")


def info(text: str) -> None:
    print(f"        {color(plain(text), GREY)}")


def ask(text: str, default: str = "") -> str:
    hint = color(f" [{default}]", GREY) if default else ""
    try:
        answer = input(color("  > ", CYAN, BOLD) + plain(text) + hint + ": ")
    except (EOFError, KeyboardInterrupt):
        print()
        raise Cancelled()
    return answer.strip() or default


def yes_no(text: str, default: bool = True) -> bool:
    hint = lang.t("yn.default.yes") if default else lang.t("yn.default.no")
    yes = set(lang.t("yes.letters").split(","))
    no = set(lang.t("no.letters").split(","))
    while True:
        answer = ask(f"{text} ({hint})").lower()
        if not answer:
            return default
        if answer in yes:
            return True
        if answer in no:
            return False
        warn(lang.t("ask.yesno"))


def _count(n: int, what: str) -> str:
    """'1 change' / '3 changes', in whichever language is loaded."""
    key = f"count.{what}.{'one' if n == 1 else 'many'}"
    return lang.t(key, n=n)


def _number(text: str, top: int):
    text = text.strip()
    if text.isdigit() and 1 <= int(text) <= top:
        return int(text)
    return None


def _command(text: str, key: str) -> bool:
    """True if `text` is that command, in the current language or in English.

    Accepting both means a Spanish user can still type 'open' after copying it
    from the README, and vice versa.
    """
    from lang import en_ui
    return text in (lang.t(key), en_ui.TEXTS.get(key, ""))


# --------------------------------------------------------------------- intro
def intro() -> None:
    print()
    print(color("  renewal2prere", BOLD, CYAN))
    print(color("  " + sym("rule") * 13, CYAN))
    paragraph(lang.t("app.tagline"), indent=2)
    paragraph(lang.t("app.tagline2"), indent=2)


# ------------------------------------------------------------- step 1: path
def ask_path(initial: str, check) -> tuple:
    """Ask for the rAthena folder. Returns (path, renewal_is_on)."""
    step(1, 3, lang.t("step.server"))
    print()
    paragraph(lang.t("step.server.help"), indent=2)
    print()
    path = initial
    while True:
        if not path:
            path = ask(lang.t("step.server.ask"))
        path = path.strip().strip('"').strip("'")
        if not path:
            continue
        if not os.path.isdir(path):
            error(lang.t("step.server.missing", path=path))
            path = ""
            continue
        path = os.path.abspath(path)
        missing = check(path)
        if missing:
            error(lang.t("step.server.notrathena"))
            for item in missing:
                print(f"        {sym('bullet')} {item}")
            path = ""
            continue
        print()
        ok(lang.t("step.server.found", path=path))
        return path, _renewal_warning(path)


def _renewal_warning(repo: str) -> bool:
    """True if the server still has RENEWAL switched on.

    This matters more than it looks: db/import/ loads in BOTH modes, which is
    the very trick the whole tool leans on. On a renewal server that layer does
    not just sit there unused, it gets in the way -- it overrides correct
    renewal values with pre-re converted ones and re-queues spawns that are
    already loaded. Hence the warning is repeated on the confirm screen.
    """
    header = os.path.join(repo, "src", "config", "renewal.hpp")
    if not os.path.exists(header):
        return False
    import re
    is_on = any(re.match(r"^\s*#define\s+RENEWAL\s*$", line)
                for line in open(header, encoding="utf-8", errors="replace"))
    if is_on:
        warn(lang.t("renewal.on"))
        info(lang.t("renewal.on.1"))
        info(lang.t("renewal.on.2"))
        info(lang.t("renewal.on.3"))
        return True
    ok(lang.t("renewal.off"))
    return False


# ------------------------------------------------------------ step 2: scope
def choose_scope(plan) -> None:
    """Ask what to convert. Four answers; the last one opens the menu."""
    step(2, 3, lang.t("step.scope"))
    print()
    for index, (name, preset) in enumerate(P.QUICK_CHOICES, 1):
        count = (color(f"  ({_count(len(P.PRESETS[preset]), 'changes')})", GREY)
                 if preset else "")
        badge = "   " + color(lang.t("recommended"), GREEN) if index == 1 else ""
        print(f"    {color(str(index), BOLD, CYAN)}  "
              f"{color(plain(lang.t('quick.' + name)), BOLD)}{count}{badge}")
        paragraph(lang.t(f"quick.{name}.desc"), indent=7)
        print()
    while True:
        answer = ask(lang.t("step.scope.ask"), "1")
        number = _number(answer, len(P.QUICK_CHOICES))
        if number:
            _name, preset = P.QUICK_CHOICES[number - 1]
            if preset:
                plan.preset(preset)
            else:
                block_menu(plan)
            return
        warn(lang.t("step.scope.badnumber"))


# ------------------------------------------------------- the two-level menu
def _tally(plan, group) -> tuple:
    mods = [m for m in P.CATALOG if m.group == group]
    return sum(1 for m in mods if m.key in plan.active), len(mods)


def _checkbox(is_on: bool) -> str:
    return (color(f"[{sym('on')}]", GREEN, BOLD) if is_on
            else color(f"[{sym('off')}]", GREY))


def block_menu(plan) -> None:
    """Level 1: the six blocks. A number turns one on or off."""
    while True:
        print()
        print(color("  " + plain(lang.t("menu.blocks")), BOLD))
        print(color("  " + sym("rule") * (width() - 4), GREY))
        print()
        for index, group in enumerate(P.GROUPS, 1):
            on, total = _tally(plan, group)
            if 0 < on < total:
                state = lang.t("state.xofy", on=on, total=total)
            elif on:
                state = _count(total, "changes")
            else:
                state = lang.t("state.off")
            print(f"    {color(str(index), BOLD, CYAN)}  {_checkbox(on > 0)} "
                  f"{color(plain(P.group_name(group)), BOLD)}   "
                  f"{color(state, GREY)}")
            paragraph(P.group_summary(group), indent=8)
            print()
        print(color("  " + plain(lang.t("menu.blocks.help1")), GREY))
        print(color("  " + plain(lang.t("menu.blocks.help2")), GREY))
        print(color("  " + plain(lang.t("menu.blocks.help3")), GREY))
        selected = plan.selected()
        answer = ask(lang.t("menu.blocks.ask",
                            n=_count(len(selected), "changes")),
                     lang.t("menu.cmd.continue")).lower()

        if _command(answer, "menu.cmd.continue") or answer == "":
            if not selected:
                warn(lang.t("menu.blocks.empty"))
                if yes_no(lang.t("menu.blocks.quit"), False):
                    raise Cancelled()
                continue
            return
        if _command(answer, "menu.cmd.quit"):
            raise Cancelled()

        verb, _, rest = answer.partition(" ")
        if _command(verb, "menu.cmd.open"):
            number = _number(rest, len(P.GROUPS))
            if number:
                one_block(plan, P.GROUPS[number - 1])
            else:
                warn(lang.t("menu.usage.open"))
            continue
        number = _number(answer, len(P.GROUPS))
        if number:
            mods = [m for m in P.CATALOG if m.group == P.GROUPS[number - 1]]
            turn_on = not all(m.key in plan.active for m in mods)
            for mod in mods:
                plan.enable(mod.key) if turn_on else plan.disable(mod.key)
        else:
            warn(lang.t("menu.dontunderstand", input=answer))


def one_block(plan, group: str) -> None:
    """Level 2: the changes inside one block, one by one."""
    mods = [m for m in P.CATALOG if m.group == group]
    while True:
        print()
        print(color("  " + plain(P.group_name(group)), BOLD))
        print(color("  " + sym("rule") * (width() - 4), GREY))
        paragraph(P.group_summary(group), indent=2)
        print()
        for index, mod in enumerate(mods, 1):
            is_on = plan.on(mod.key)
            locked = not all(r in plan.active for r in mod.requires)
            note = color(lang.t("menu.block.locked"), GREY) if locked else ""
            title = plain(mod.title)
            print(f"    {color(str(index), BOLD, CYAN)}  {_checkbox(is_on)} "
                  f"{title if is_on else color(title, GREY)}{note}")
        print()
        print(color("  " + plain(lang.t("menu.block.help1")), GREY))
        print(color("  " + plain(lang.t("menu.block.help2")), GREY))
        answer = ask(lang.t("menu.block.ask"), lang.t("menu.cmd.back")).lower()

        if _command(answer, "menu.cmd.back") or answer == "":
            return
        verb, _, rest = answer.partition(" ")
        if _command(verb, "menu.cmd.info"):
            number = _number(rest, len(mods))
            if number:
                show_detail(mods[number - 1])
            else:
                warn(lang.t("menu.usage.info"))
            continue
        number = _number(answer, len(mods))
        if number:
            plan.toggle(mods[number - 1].key)
        else:
            warn(lang.t("menu.dontunderstand", input=answer))


def show_detail(mod) -> None:
    print()
    badge = f"{mod.rule} {sym('arrow')} " if mod.rule != "-" else ""
    print(color(f"  {badge}{plain(mod.title)}", BOLD, CYAN))
    print(color("  " + sym("rule") * (width() - 4), GREY))
    print()
    paragraph(mod.detail, indent=2, tone="")
    if mod.requires:
        print()
        print(color("  " + lang.t("detail.needs"), GREY)
              + ", ".join(plain(P.BY_KEY[r].title) for r in mod.requires))
    if mod.writes:
        print()
        print(color("  " + lang.t("detail.writes"), GREY))
        for path in mod.writes:
            print(f"      {path}")
    if mod.params:
        print()
        print(color("  " + lang.t("detail.tunable"), GREY))
        for key in mod.params:
            param = P.PARAMS[key]
            print(f"      {color(plain(param.label), BLUE)} = "
                  f"{param.format(param.default)}")
            paragraph(param.help, indent=8)
    if mod.has_warning:
        print()
        warn(mod.warning)
    print()
    ask(lang.t("detail.back"), " ")


# ---------------------------------------------------------------- parameters
def ask_params(plan) -> None:
    """Only reached when the user asks for it."""
    params = plan.active_params()
    print()
    print(color("  " + plain(lang.t("params.title")), BOLD))
    print(color("  " + sym("rule") * (width() - 4), GREY))
    if not params:
        print()
        info(lang.t("params.none"))
        return
    paragraph(lang.t("params.intro"), indent=2)
    for param in params:
        print()
        print(f"  {color(plain(param.label), BOLD)}")
        paragraph(param.help, indent=4)
        if param.minimum is not None:
            info(lang.t("params.range", min=param.format(param.minimum),
                        max=param.format(param.maximum)))
        while True:
            answer = ask(param.label, param.format(plan.p(param.key)))
            try:
                plan.set_param(param.key, param.parse(answer))
                break
            except ValueError as exc:
                warn(lang.t("params.bad", reason=exc))


# ------------------------------------------------------------ step 3: confirm
def _show_files(plan) -> None:
    files = plan.files()
    print()
    print(color("  " + plain(lang.t("files.title", n=len(files))), BOLD))
    print(color("  " + sym("rule") * (width() - 4), GREY))
    for path in files:
        print(f"    {path}")
    print()
    info(lang.t("files.footer"))
    print()
    ask(lang.t("detail.back"), " ")


def confirm(plan, repo: str, report: str, can_audit: bool,
            renewal_on: bool = False) -> dict:
    """The last screen. Returns how to run, or raises Cancelled."""
    dry = False
    while True:
        step(3, 3, lang.t("step.confirm"))
        print()
        blocks = [g for g in P.GROUPS
                  if any(m.group == g for m in plan.selected())]
        label = 22
        print(f"    {color(lang.t('confirm.server'), GREY):<{label}} {repo}")
        print(f"    {color(lang.t('confirm.applies'), GREY):<{label}} "
              + lang.t("confirm.applies.value",
                       changes=color(str(len(plan.selected())), BOLD),
                       blocks=_count(len(blocks), "blocks")))
        print(f"    {color(lang.t('confirm.writes'), GREY):<{label}} "
              f"{color(str(len(plan.files())), BOLD)} "
              f"{lang.t('confirm.writes.value')}")
        changed = plan.changed_params()
        if changed:
            print(f"    {color(lang.t('confirm.changed'), GREY):<{label}} "
                  + ", ".join(f"{p.key}={p.format(v)}" for p, v in changed))
        if dry:
            print(f"    {color(lang.t('confirm.mode'), GREY):<{label}} "
                  + color(lang.t("confirm.mode.dry"), YELLOW, BOLD))
        print()
        for group in blocks:
            on, total = _tally(plan, group)
            print(f"    {color(sym('bullet'), GREEN)} "
                  f"{plain(P.group_name(group))} "
                  + color(lang.t("state.xofy", on=on, total=total), GREY))
        for title, text in plan.warnings():
            print()
            warn(f"{title}: {text}")
        if renewal_on:
            print()
            print(color("    " + plain(lang.t("confirm.renewal.title")),
                        RED, BOLD))
            paragraph(lang.t("confirm.renewal.body"), indent=4, tone=RED)
            paragraph(lang.t("confirm.renewal.fix"), indent=4)
        print()
        if renewal_on:
            print(color("    " + lang.t("confirm.enter.cancel"), BOLD))
            print(color("    " + lang.t("confirm.opt.applyanyway"), GREY))
        else:
            print(color("    " + lang.t("confirm.enter.dry" if dry
                                        else "confirm.enter.apply"), BOLD))
        print(color("    " + lang.t("confirm.opt.files"), GREY))
        print(color("    " + lang.t("confirm.opt.params"), GREY))
        print(color("    " + lang.t("confirm.opt.dryoff" if dry
                                    else "confirm.opt.dryon"), GREY))
        if not renewal_on:
            print(color("    " + lang.t("confirm.opt.cancel"), GREY))
        print()
        # With RENEWAL on, Enter must NOT apply: it has to be typed out.
        default = lang.t("menu.cmd.cancel" if renewal_on else "menu.cmd.apply")
        answer = ask(lang.t("confirm.ask"), default).lower()

        if _command(answer, "menu.cmd.apply"):
            return {"dry": dry, "report": report,
                    "audit": can_audit and not dry}
        if _command(answer, "menu.cmd.cancel") or answer in ("n", "c"):
            raise Cancelled()
        if answer in ("a", "f"):
            _show_files(plan)
        elif answer in ("v", "t"):
            ask_params(plan)
        elif answer in ("s", "d"):
            dry = not dry
        else:
            warn(lang.t("menu.dontunderstand", input=answer))
