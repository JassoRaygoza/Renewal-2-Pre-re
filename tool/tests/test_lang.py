"""Language catalog tests. Run with:

    python tests/test_lang.py

A half-translated release is a bug like any other, so it fails here rather than
in front of a user. No external dependencies. Exits 1 if anything fails.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lang
import plan as P

failures = []


def check(condition, message):
    if condition:
        print(f"  ok    {message}")
    else:
        print(f"  FAIL  {message}")
        failures.append(message)


print("Both catalogs define the same keys")
missing = lang.check()
check(not missing, f"no key is missing from either language ({missing[:5]})")

print()
print("Every catalog entry is reachable")
for code in lang.LANGS:
    lang.use(code)
    texts = __import__(f"lang.{code}", fromlist=["TEXTS"]).TEXTS
    empty = [k for k, v in texts.items() if not str(v).strip()]
    check(not empty, f"{code}: no empty text ({empty[:5]})")

print()
print("The catalog has text for every change, group and parameter")
for code in lang.LANGS:
    lang.use(code)
    missing_text = []
    for group in P.GROUPS:
        for key in (f"group.{group}", f"group.{group}.summary"):
            if lang.t(key) == key:
                missing_text.append(key)
    for mod in P.CATALOG:
        for key in (f"mod.{mod.key}.title", f"mod.{mod.key}.detail"):
            if lang.t(key) == key:
                missing_text.append(key)
        if mod.has_warning and lang.t(f"mod.{mod.key}.warn") == f"mod.{mod.key}.warn":
            missing_text.append(f"mod.{mod.key}.warn")
    for param in P.PARAMS.values():
        for key in (f"param.{param.key}.label", f"param.{param.key}.help"):
            if lang.t(key) == key:
                missing_text.append(key)
    check(not missing_text, f"{code}: nothing untranslated ({missing_text[:5]})")

print()
print("Placeholders match between languages")
# A {name} present in one language and not in the other means the call site
# passes an argument that language will silently drop.
import re  # noqa: E402

catalogs = {code: __import__(f"lang.{code}", fromlist=["TEXTS"]).TEXTS
            for code in lang.LANGS}
mismatched = []
for key in catalogs["en"]:
    fields = {code: set(re.findall(r"\{(\w+)\}", str(texts[key])))
              for code, texts in catalogs.items()}
    if len(set(map(frozenset, fields.values()))) > 1:
        mismatched.append((key, fields))
check(not mismatched,
      f"every key uses the same placeholders in both ({mismatched[:3]})")

print()
print("Language selection")
check(lang.use("en") == "en", "--lang en picks English")
check(lang.use("es") == "es", "--lang es picks Spanish")
check(lang.use("klingon") == lang.DEFAULT, "an unknown language falls back")
check(lang.use(None) in lang.LANGS, "with no argument it works one out")

lang.use("en")
check(lang.t("does.not.exist") == "does.not.exist",
      "a missing key returns the key, it does not blow up")
check("3" in lang.t("step.counter", n=3, total=3),
      "placeholders get filled in")
check(lang.t("step.counter") == lang.t("step.counter"),
      "a missing placeholder does not raise either")

print()
if failures:
    print(f"{len(failures)} tests FAILED")
    sys.exit(1)
print("all tests passed")
