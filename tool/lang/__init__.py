"""Message catalog. Every piece of text the user ever sees lives here.

Two rules keep this honest:

1. **No module outside this package holds user-facing text.** They ask for it
   by key, so adding a language never means hunting for strings scattered
   across ten files.
2. **Both catalogs share the same keys.** `check()` proves it, and the test
   suite runs that check, so a half-translated release fails before shipping.

The language is picked once at start-up: `--lang en|es` wins, otherwise the
system UI language decides, and English is the fallback.
"""
import os

LANGS = ("en", "es")
DEFAULT = "en"

_texts: dict = {}
_current = DEFAULT


def _detect() -> str:
    """Guess the language from the environment. Never raises."""
    for var in ("R2P_LANG", "LANG", "LC_ALL"):
        value = os.environ.get(var, "")
        if value[:2].lower() in LANGS:
            return value[:2].lower()
    if os.name == "nt":
        # GetUserDefaultUILanguage instead of the locale module: locale
        # .getdefaultlocale() is deprecated and due to be removed in 3.15.
        try:
            import ctypes
            primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
            if primary == 0x0A:          # LANG_SPANISH
                return "es"
        except Exception:
            pass
    else:
        try:
            import locale
            if (locale.getlocale()[0] or "")[:2].lower() == "es":
                return "es"
        except Exception:
            pass
    return DEFAULT


def use(code: str | None = None) -> str:
    """Load a catalog. `None` means: work it out from the environment."""
    global _texts, _current
    code = (code or _detect()).lower()
    if code not in LANGS:
        code = DEFAULT
    module = __import__(f"lang.{code}", fromlist=["TEXTS"])
    _texts = module.TEXTS
    _current = code
    return code


def current() -> str:
    return _current


def t(key: str, **kwargs) -> str:
    """The text for `key`, with `{placeholders}` filled in.

    A missing key returns the key itself rather than blowing up: a typo in a
    label should never take down a conversion that is halfway through writing
    to someone's server.
    """
    if not _texts:
        use()
    text = _texts.get(key)
    if text is None:
        return key
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return text
    return text


def check() -> list[str]:
    """Keys that are not in every catalog. Empty list means all good."""
    catalogs = {}
    for code in LANGS:
        module = __import__(f"lang.{code}", fromlist=["TEXTS"])
        catalogs[code] = set(module.TEXTS)
    everything = set().union(*catalogs.values())
    missing = []
    for code, keys in catalogs.items():
        for key in sorted(everything - keys):
            missing.append(f"{code}: {key}")
    return missing
