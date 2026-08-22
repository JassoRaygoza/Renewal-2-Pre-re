"""Spanish catalog: every word the tool can show.

Split by area so that adding a conversion rule only touches the
*_catalog modules and the rest of the wording stays put.
lang.check() proves both languages define exactly the same keys.
"""
from lang.es_ui import TEXTS as _UI
from lang.es_catalog import TEXTS as _CATALOG
from lang.es_report import TEXTS as _REPORT
from lang.es_verify import TEXTS as _VERIFY
from lang.es_audit import TEXTS as _AUDIT

TEXTS = {**_UI, **_CATALOG, **_REPORT, **_VERIFY, **_AUDIT}
