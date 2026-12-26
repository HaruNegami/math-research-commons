#!/usr/bin/env python3
"""Check and record reviewed Japanese/English guide sections."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(".github/translation-sync.json")
LANGS = {"ja": "ja/index.md", "en": "en/index.md"}
PAGES = {"": LANGS, "references-": {"ja": "ja/references/index.md", "en": "en/references/index.md"}}
MARKER = re.compile(r"^<!-- sync: ([a-z][a-z0-9-]*) -->[ \t]*$", re.M)


def fail(message):
    raise ValueError(message)


def fingerprints(text, path):
    markers = list(MARKER.finditer(text))
    if not markers or markers[0].group(1) != "intro":
        fail(f"{path}: missing initial sync: intro marker")
    result = {}
    for i, marker in enumerate(markers):
        key = marker.group(1)
        if key in result:
            fail(f"{path}: duplicate section ID {key}")
        end = markers[i+1].start() if i+1 < len(markers) else len(text)
        body = text[marker.end():end]
        if i == 0:
            body = text[:marker.start()] + body
        # Ignore blank line changes at section boundaries, but not interior edits.
        result[key] = hashlib.sha256(body.strip().encode("utf-8")).hexdigest()
    return result


def current():
    result = {}
    for prefix, paths in PAGES.items():
        data = {lang: fingerprints((ROOT / path).read_text(encoding="utf-8"), path)
                for lang, path in paths.items()}
        if list(data["ja"]) != list(data["en"]):
            fail(f"{prefix or 'guide'}: section IDs/order differ: JA={list(data['ja'])}; EN={list(data['en'])}")
        for key in data["ja"]:
            name = prefix + key
            if name in result:
                fail(f"Duplicate manifest ID {name}")
            result[name] = {lang: data[lang][key] for lang in LANGS}
    return result


def read_manifest():
    path = ROOT / MANIFEST
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def baseline(ref):
    if not ref or set(ref) == {"0"}:
        return {}
    subprocess.run(["git", "rev-parse", "--verify", f"{ref}^{{commit}}"],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    # The first installation has no manifest in the base commit.
    exists = subprocess.check_output(["git", "ls-tree", ref, "--", str(MANIFEST)],
                                     cwd=ROOT, text=True)
    if not exists:
        return {}
    return json.loads(subprocess.check_output(
        ["git", "show", f"{ref}:{MANIFEST}"], cwd=ROOT, text=True))


def changed_languages(before, after):
    return [lang for lang in LANGS if before.get(lang) != after.get(lang)]


def check(actual, recorded, base):
    errors = []
    rows = ["| Section / 章 | Status / 状態 |", "| --- | --- |"]
    if list(actual) != list(recorded):
        errors.append("Manifest section IDs/order differ; update both guides and record reviewed sections.")
    for key, hashes in actual.items():
        entry = recorded.get(key, {})
        changed = changed_languages(entry, hashes)
        old = base.get(key)
        if changed:
            status = "Needs review: " + ", ".join(changed)
            errors.append(f"{key}: unrecorded change in {', '.join(changed)}.")
        elif old and len(changed_languages(old, hashes)) == 1:
            lang = changed_languages(old, hashes)[0]
            exception = entry.get("language_only", {})
            if (exception.get("language") != lang or
                    exception.get("fingerprint") != hashes[lang] or
                    not str(exception.get("reason", "")).strip()):
                status = "One-sided change needs explanation"
                errors.append(f"{key}: only {lang} changed; update its counterpart or record a reason.")
            else:
                status = "Language-only change documented"
        else:
            status = "Matches recorded version"
        rows.append(f"| `{key}` | {status} |")
    if set(recorded) - set(actual):
        errors.append("Removed section IDs must be removed from the manifest.")
    summary = "\n".join(rows) + "\n"
    print(summary)
    for err in errors:
        print(f"ERROR: {err}", file=sys.stderr)
    if errors:
        print("See TRANSLATIONS.md for the review/record procedure.", file=sys.stderr)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write("## Translation sync / 翻訳同期\n\n" + summary)
            out.write("\nFingerprints track edits, not semantic equivalence. / 意味の一致は別途確認してください。\n")
    return int(bool(errors))


def record(actual, old, ids, reason):
    wanted = set(actual) if ids == ["all"] else set(ids)
    if not wanted <= set(actual):
        fail(f"Unknown section IDs: {sorted(wanted - set(actual))}")
    if "all" not in ids and set(old) - set(actual):
        fail("Sections were removed. Review both guides and run record all.")
    result = {}
    for key, hashes in actual.items():
        before = old.get(key, {})
        if key not in wanted:
            if not before:
                fail(f"{key}: new section must also be recorded")
            result[key] = before
            continue
        changed = changed_languages(before, hashes)
        if not changed:
            result[key] = before
            continue
        entry = dict(hashes)
        if before and len(changed) == 1:
            if not reason or not reason.strip():
                fail(f"{key}: only {changed[0]} changed. Update the other version or use --reason for a language-only correction.")
            entry["language_only"] = {"language": changed[0],
                                      "fingerprint": hashes[changed[0]],
                                      "reason": reason.strip()}
        result[key] = entry
    (ROOT / MANIFEST).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
    print("Recorded reviewed sections: " + ", ".join(sorted(wanted)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check")
    p.add_argument("--base", default="")
    p = sub.add_parser("record")
    p.add_argument("sections", nargs="+", help="section IDs or all")
    p.add_argument("--reason", help="why a one-language edit does not change shared meaning")
    args = parser.parse_args()
    try:
        actual = current()
        old = read_manifest()
        if args.command == "check":
            return check(actual, old, baseline(args.base))
        record(actual, old, args.sections, args.reason)
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
