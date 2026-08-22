"""renewal2prere - main program.

Shows every change it knows how to make, lets you pick which ones to apply,
asks for the parameters of the ones you picked, and applies them once you
confirm.

    python renewal2prere.py                          # interactive
    python renewal2prere.py --repo D:\\rathena        # interactive, path preset
    python renewal2prere.py --repo D:\\rathena -y     # no questions asked
    python renewal2prere.py --list                   # what changes exist
    python renewal2prere.py --lang es                # force the language

The real work is done by convert.py and its modules; all that lives here is
the order of the questions. Both paths -- interactive and automatic -- end up
calling convert.run() with the same Plan, so they do exactly the same thing.
"""
import argparse
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert
import lang
import plan as P
import ui

HERE = os.path.dirname(os.path.abspath(__file__))
# Reports are written OUTSIDE tool/, so the code folder does not get mixed up
# with what the tool produces.
REPORTS = os.path.join(os.path.dirname(HERE), "reports")
REPORT_DEFAULT = os.path.join(REPORTS, "last-report.md")
AUDIT_DEFAULT = os.path.join(REPORTS, "third-job-audit.md")
LOG = os.path.join(REPORTS, "last-run.log")
LOG_ERROR = os.path.join(REPORTS, "last-error.log")


# ----------------------------------------------------------------- execution
TEST_SUITES = [(os.path.join("tests", "test_rules.py"), "run.tests.rules"),
               (os.path.join("tests", "test_plan.py"), "run.tests.plan"),
               (os.path.join("tests", "test_lang.py"), "run.tests.lang")]


def run_tests() -> bool:
    """Everything is checked before the server is touched."""
    ui.heading(lang.t("run.tests"))
    all_good = True
    for script, what_key in TEST_SUITES:
        result = subprocess.run([sys.executable, os.path.join(HERE, script)],
                                capture_output=True, text=True)
        what = lang.t(what_key)
        if result.returncode == 0:
            ui.ok(lang.t("run.tests.ok", what=what))
            continue
        all_good = False
        ui.error(lang.t("run.tests.fail", what=what, file=script))
        for line in (result.stdout or "").splitlines():
            if "FAIL" in line or "FALLA" in line:
                print(f"    {line.strip()}")
    if not all_good:
        ui.error(lang.t("run.tests.abort"))
    return all_good


def run_verification(repo: str) -> None:
    """Re-read what was written with a real YAML parser and check the engine's
    invariants. Needs PyYAML; without it, this step is skipped."""
    ui.heading(lang.t("verify.title"))
    result = subprocess.run(
        [sys.executable, os.path.join(HERE, "verify.py"), "--repo", repo,
         "--lang", lang.current()], capture_output=True, text=True)
    if result.returncode == 3:
        ui.info(lang.t("verify.needyaml"))
        return
    summary = [ln for ln in (result.stdout or "").splitlines()
               if "checks" in ln or "comprobaciones" in ln]
    if result.returncode == 0:
        ui.ok(summary[-1].strip() if summary else lang.t("verify.ok"))
        return
    ui.error(lang.t("verify.fail"))
    details = [ln.strip() for ln in (result.stdout or "").splitlines()
               if ln.startswith("  FAIL") or ln.startswith("  - ")]
    for line in details:
        print(f"    {line}")
    # If verify.py broke on its own, the reason is on stderr; without this the
    # user was left staring at an error with no explanation.
    if not details:
        for line in (result.stderr or "").strip().splitlines()[-6:]:
            print(f"    {line}")
        ui.info(lang.t("verify.fulloutput", path=LOG))


def run_audit(repo: str, destination: str) -> None:
    """Which 3rd job skills actually work under pre-renewal (F6b)."""
    ui.heading(lang.t("audit.title"))
    result = subprocess.run(
        [sys.executable, os.path.join(HERE, "audit.py"),
         "--repo", repo, "-o", destination], capture_output=True, text=True)
    if result.returncode != 0:
        ui.warn(lang.t("audit.failed"))
        for line in (result.stderr or "").splitlines()[-5:]:
            print(f"    {line}")
        return
    # The report header carries the count of broken skills.
    broken = None
    with open(destination, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("| **broken**") or line.startswith("| **rota**"):
                broken = line.split("|")[2].strip().strip("*")
                break
    if broken == "0":
        ui.ok(lang.t("audit.none"))
    elif broken:
        ui.warn(lang.t("audit.some", n=broken))
    ui.info(lang.t("audit.report", path=destination))


def apply(repo: str, plan: P.Plan, dry_run: bool, report: str,
          audit: bool, with_tests: bool) -> int:
    if with_tests and not run_tests():
        return 1

    ui.heading(lang.t("run.converting"))
    if dry_run:
        ui.warn(lang.t("run.dry"))
    ui.info(lang.t("run.slow"))
    started = time.time()
    try:
        report_data, written = convert.run(repo, plan, dry_run=dry_run,
                                           log=ui.ok)
    except FileNotFoundError as exc:
        ui.error(lang.t("run.missingfile", path=exc.filename))
        return 1
    ui.ok(lang.t("run.done", seconds=f"{time.time() - started:.0f}"))

    text = convert.render_report(report_data, plan, dry_run)
    os.makedirs(os.path.dirname(report) or ".", exist_ok=True)
    with open(report, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    ui.info(lang.t("run.report", path=report))

    if not dry_run:
        run_verification(repo)
    if audit:
        run_audit(repo, AUDIT_DEFAULT)

    final_summary(repo, plan, dry_run)
    return 0


def final_summary(repo: str, plan: P.Plan, dry_run: bool) -> None:
    ui.heading(lang.t("done.title"))
    if dry_run:
        ui.warn(lang.t("done.dry"))
        return
    import_dir = os.path.join(repo, "db", "import")
    if os.path.isdir(import_dir):
        generated = [f for f in os.listdir(import_dir) if f.endswith("_re.yml")]
        megabytes = sum(os.path.getsize(os.path.join(import_dir, f))
                        for f in generated) / (1024 * 1024)
        print("  " + lang.t("done.files", n=len(generated),
                            mb=f"{megabytes:.1f}"))
    print()
    print(ui.color("  " + ui.plain(lang.t("done.next")), ui.BOLD))
    number = 1
    if plan.on("extra.mapcache"):
        print("    " + ui.plain(lang.t("done.recompile", n=number)))
        number += 1
    print("    " + ui.plain(lang.t("done.startserver", n=number)))
    print("       " + ui.plain(lang.t("done.noerrors")))
    print("       " + ui.plain(lang.t("done.rerun")))
    print()


# --------------------------------------------------------------------- flow
def interactive(args) -> int:
    """Three steps: which server, what to convert, confirm.

    Anyone who wants the whole conversion answers three things and is done.
    The block menu and the advanced values only show up if asked for.
    """
    ui.intro()

    repo = args.repo or ""
    if repo and convert.check_repo(os.path.abspath(repo)):
        ui.warn(lang.t("badpath", path=repo))
        repo = ""
    repo, renewal_on = ui.ask_path(repo, convert.check_repo)

    plan = plan_from_args(args)
    if not args.only and not args.preset_given:
        ui.choose_scope(plan)

    report = args.report or REPORT_DEFAULT
    can_audit = plan.on("skills.import") and plan.on("skills.tree")
    mode = ui.confirm(plan, repo, report, can_audit, renewal_on)
    if args.dry_run:
        mode["dry"] = True
        mode["audit"] = False

    return apply(repo, plan, mode["dry"], mode["report"], mode["audit"],
                 not args.no_test)


def automatic(args) -> int:
    if not args.repo:
        ui.error(lang.t("auto.needrepo"))
        return 2
    repo = os.path.abspath(args.repo)
    missing = convert.check_repo(repo)
    if missing:
        ui.error(lang.t("auto.notrathena", path=repo))
        for item in missing:
            print(f"           - {item}")
        return 2
    plan = plan_from_args(args)
    report = args.report or REPORT_DEFAULT
    audit = (plan.on("skills.import") and plan.on("skills.tree")
             and not args.dry_run and not args.no_audit)
    return apply(repo, plan, args.dry_run, report, audit, not args.no_test)


def plan_from_args(args) -> P.Plan:
    try:
        return convert.plan_from_args(args)
    except ValueError as exc:
        ui.error(str(exc))
        sys.exit(2)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert rAthena's renewal content to pre-renewal "
                    "mechanics. With no arguments, it asks for everything.")
    parser.add_argument("--repo", metavar="PATH",
                        help="root of the rAthena to convert")
    parser.add_argument("-y", "--yes", action="store_true",
                        help="ask nothing; apply the plan as given")
    parser.add_argument("--dry-run", action="store_true",
                        help="say what it would do, write nothing")
    parser.add_argument("--report", metavar="FILE", help="where to put the report")
    parser.add_argument("--lang", choices=list(lang.LANGS),
                        help="interface language (default: the system's)")
    parser.add_argument("--preset", default="complete", choices=list(P.PRESETS),
                        help="starting set of changes")
    parser.add_argument("--only", action="append", metavar="KEYS",
                        help="apply only these changes (comma separated)")
    parser.add_argument("--add", action="append", metavar="KEYS",
                        help="add these changes to the preset")
    parser.add_argument("--skip", action="append", metavar="KEYS",
                        help="drop these changes from the plan")
    parser.add_argument("--set", action="append", metavar="KEY=VALUE",
                        help="tune a parameter (see --list)")
    parser.add_argument("--no-test", action="store_true",
                        help="do not run the tool's own tests first")
    parser.add_argument("--no-audit", action="store_true",
                        help="do not audit the 3rd job skills afterwards")
    parser.add_argument("--list", action="store_true",
                        help="list changes, presets and parameters, then exit")
    args = parser.parse_args()
    # Whether the user chose a preset or just got the default: in interactive
    # mode, if they did not choose, they get asked.
    args.preset_given = any(a.startswith("--preset") for a in sys.argv[1:])

    lang.use(args.lang)

    if args.list:
        convert.list_changes()
        return 0

    ui.enable_console()
    ui.log_to(LOG)

    code = 1
    try:
        code = automatic(args) if args.yes else interactive(args)
    except ui.Cancelled:
        print()
        ui.info(lang.t("cancelled"))
        code = 0
    except KeyboardInterrupt:
        print()
        ui.info(lang.t("cancelled.short"))
        code = 130
    except Exception:
        # Anything unforeseen. This used to close the window without a trace;
        # now it is explained, saved whole, and the user gets to read it.
        code = 1
        import traceback
        print()
        ui.error(lang.t("crash.title"))
        details = traceback.format_exc()
        for line in details.strip().splitlines()[-3:]:
            print(f"    {line}")
        try:
            os.makedirs(REPORTS, exist_ok=True)
            with open(LOG_ERROR, "w", encoding="utf-8") as handle:
                handle.write(details)
            print()
            ui.info(lang.t("crash.log", path=LOG_ERROR))
            ui.info(lang.t("crash.screenlog", path=LOG))
            ui.info(lang.t("crash.sendit"))
        except Exception:
            pass
    finally:
        _wait(args)
    return code


def _wait(args) -> None:
    """Do not let the window close before anything can be read."""
    if getattr(args, "yes", False) or not sys.stdin.isatty():
        return
    print()
    try:
        input(lang.t("press.enter"))
    except (EOFError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    sys.exit(main())
