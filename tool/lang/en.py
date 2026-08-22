"""English catalog: every word the tool can show.

Split by area so that adding a conversion rule only touches the
*_catalog modules and the rest of the wording stays put.
lang.check() proves both languages define exactly the same keys.
"""
from lang.en_ui import TEXTS as _UI
from lang.en_catalog import TEXTS as _CATALOG
from lang.en_report import TEXTS as _REPORT
from lang.en_verify import TEXTS as _VERIFY
from lang.en_audit import TEXTS as _AUDIT

TEXTS = {**_UI, **_CATALOG, **_REPORT, **_VERIFY, **_AUDIT}
