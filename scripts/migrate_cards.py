#!/usr/bin/env python
"""Migrate term-card headers to YAML frontmatter (schema v2, Maps/SPEC.md).

Cards under Terms/{Concept,Method,Tool}/*.md used to start with a bare JSON
object -- some wrapped in a fenced code block, a few already partly converted
to YAML. This script rewrites the header as YAML frontmatter:

  * every existing key/value is kept verbatim (JSON values are only re-encoded
    as YAML scalars; existing YAML text is preserved line by line);
  * key order follows SPEC section 2: term, full_form, folder, definition,
    tags, stage, year, problem, relation, status, storage_path;
  * unknown keys (aliases, ...) are appended after storage_path;
  * missing schema-v2 keys are scaffolded: stage: other, year: null,
    problem: "", relation: [], status: proposed.

The markdown body is never touched: the generated text is re-parsed and the
file is aborted if body bytes changed. Re-running is idempotent (a card that
already carries compliant YAML frontmatter is left byte-identical).

Usage:
  python scripts/migrate_cards.py --dry-run
  python scripts/migrate_cards.py
  python scripts/migrate_cards.py --only 'Terms/Method/*.md'
  python scripts/migrate_cards.py --verify
  python scripts/migrate_cards.py --verify --baseline HEAD

--verify checks every card for (1) YAML frontmatter carrying the 11 SPEC keys
and (2) body bytes identical to the baseline revision (default: git HEAD),
i.e. the pre-migration content. Malformed cards are listed by path and
skipped, never silently dropped. Exit code: 0 pass, 1 failures.
"""

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS = ROOT / "Terms"
FOLDERS = ("Concept", "Method", "Tool")

SPEC_ORDER = ["term", "full_form", "folder", "definition", "tags",
              "stage", "year", "problem", "relation", "status",
              "storage_path"]
SCAFFOLD = {"stage": "other", "year": None, "problem": "",
            "relation": [], "status": "proposed"}

FENCE = chr(96) * 3
YAML_KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)[ \t]*:")
YAML_OPEN_RE = re.compile(r"---[ \t]*\r?\n")
YAML_CLOSE_RE = re.compile(r"^---[ \t]*(?:\r?\n|$)", re.M)
BLANK_RE = re.compile(r"[ \t]*\r?\n")
FENCE_OPEN_RE = re.compile(FENCE + r"[A-Za-z0-9_+.-]*[ \t]*(?:\r?\n|$)")
FENCE_CLOSE_RE = re.compile(r"^" + FENCE + r"[ \t]*\r?$", re.M)
STRAY_FENCE_RE = re.compile(r"[ \t]*" + FENCE + r"[ \t]*(?:\r?\n|$)")
NUM_RE = re.compile(r"^[-+]?(?:\d[\d_]*(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?$")
DATE_RE = re.compile(r"^\d{4}-\d{1,2}-\d{1,2}(?:[Tt ].*)?$")
SECTION_PREFIXES = ("#", "\U0001F4D6", "\U0001F52C", "\U0001F517", "\u2696")
BOOL_WORDS = {"true", "false", "yes", "no", "on", "off", "null", "~", "y", "n"}


class Malformed(Exception):
    """A card header that cannot be migrated safely."""


# ---------------------------------------------------------------------------
# low level text helpers
# ---------------------------------------------------------------------------

def utf8_stdout():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def read_text(path):
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    if bom:
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Malformed("not valid UTF-8: %s" % exc)
    return text, bom


def write_text(path, text):
    path.write_bytes(text.encode("utf-8"))


def detect_eol(text):
    i = text.find("\n")
    if i > 0 and text[i - 1] == "\r":
        return "\r\n"
    if i >= 0:
        return "\n"
    return "\r\n" if "\r\n" in text[:400] else "\n"


def find_json_object(text, start):
    """Return the index just past the JSON object that starts at start."""
    i = start
    depth = 0
    in_str = False
    esc = False
    while i < len(text):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    raise Malformed("JSON object is not balanced (missing closing brace)")


def skip_blank(text, pos):
    while True:
        m = BLANK_RE.match(text, pos)
        if not m:
            return pos
        pos = m.end()


def is_section_start(line):
    s = line.lstrip("* ").strip()
    return s.startswith(SECTION_PREFIXES)


def skip_sep(text, pos, notes, allow_stray_fence=False):
    """Skip blank lines (and a stray closing fence line) between header and body."""
    while True:
        m = BLANK_RE.match(text, pos)
        if m:
            pos = m.end()
            continue
        if allow_stray_fence:
            m = STRAY_FENCE_RE.match(text, pos)
            if m:
                probe = skip_blank(text, m.end())
                line_end = text.find("\n", probe)
                line = text[probe:line_end if line_end >= 0 else len(text)]
                if is_section_start(line) or not line.strip():
                    if not any("stray" in n for n in notes):
                        notes.append("removed a stray closing fence line after the JSON block")
                    pos = m.end()
                    continue
        return pos


def split_front_lines(fm_inner):
    if not fm_inner:
        return []
    lines = re.split(r"\r\n|\n", fm_inner)
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def yaml_keys(fm_lines):
    keys = []
    for line in fm_lines:
        m = YAML_KEY_RE.match(line)
        if m:
            keys.append(m.group(1))
    return keys


# ---------------------------------------------------------------------------
# header parsing
# ---------------------------------------------------------------------------

def parse_header(text, bom=False):
    """Parse a card header. Returns a dict or raises Malformed."""
    notes = []
    if not text.strip():
        raise Malformed("empty file (no header, no body)")
    pos = len(text) - len(text.lstrip(" \t\r\n"))
    if pos:
        notes.append("ignored %d leading blank byte(s) before the header" % pos)

    # -- already YAML frontmatter ------------------------------------------
    m = YAML_OPEN_RE.match(text, pos)
    if m:
        fm_start = m.end()
        close = YAML_CLOSE_RE.search(text, fm_start)
        if not close:
            raise Malformed("YAML frontmatter opened with --- but never closed")
        fm_inner = text[fm_start:close.start()]
        fm_lines = split_front_lines(fm_inner)
        keys = yaml_keys(fm_lines)
        payload_end = close.end()
        data = None
        style = "yaml"
        # a few cards kept a tags-only frontmatter plus the real JSON card in a
        # fenced block in the body: recover the JSON card from there.
        j = skip_blank(text, payload_end)
        open_fence = FENCE_OPEN_RE.match(text, j)
        if open_fence:
            close_fence = FENCE_CLOSE_RE.search(text, open_fence.end())
            if close_fence:
                raw = text[open_fence.end():close_fence.start()].strip()
                try:
                    cand = json.loads(raw)
                except ValueError:
                    cand = None
                if isinstance(cand, dict) and "term" in cand:
                    data = cand
                    style = "yaml+fenced-json"
                    payload_end = close_fence.end()
                    notes.append("stray frontmatter tags + fenced JSON card; rebuilt "
                                 "frontmatter from the JSON card")
        if style == "yaml" and "term" not in keys:
            raise Malformed("YAML frontmatter has no card fields (term/folder/"
                            "definition) and no fenced JSON card follows")
        body_start = skip_sep(text, payload_end, notes)
        return _header(style, data, fm_lines, keys, text[body_start:], text, bom, notes)

    # -- JSON wrapped in a fenced block ------------------------------------
    open_fence = FENCE_OPEN_RE.match(text, pos)
    if open_fence:
        close_fence = FENCE_CLOSE_RE.search(text, open_fence.end())
        if not close_fence:
            raise Malformed("fenced JSON block opened but never closed")
        raw = text[open_fence.end():close_fence.start()].strip()
        try:
            data = json.loads(raw)
        except ValueError as exc:
            raise Malformed("fenced block is not valid JSON: %s" % exc)
        if not isinstance(data, dict):
            raise Malformed("fenced JSON block is not an object")
        if "term" not in data:
            raise Malformed("fenced JSON block has no term key")
        payload_end = close_fence.end()
        notes.append("card JSON was wrapped in a fenced block")
        body_start = skip_sep(text, payload_end, notes)
        return _header("fenced-json", data, None, list(data), text[body_start:],
                       text, bom, notes)

    # -- bare JSON object at the top ---------------------------------------
    if text.startswith("{", pos):
        try:
            end = find_json_object(text, pos)
        except Malformed:
            raise
        try:
            data = json.loads(text[pos:end])
        except ValueError as exc:
            raise Malformed("JSON header is not valid JSON: %s" % exc)
        if not isinstance(data, dict):
            raise Malformed("JSON header is not an object")
        if "term" not in data:
            raise Malformed("JSON header has no term key")
        body_start = skip_sep(text, end, notes, allow_stray_fence=True)
        return _header("bare-json", data, None, list(data), text[body_start:],
                       text, bom, notes)

    first = text[pos:].split("\n", 1)[0].strip()
    raise Malformed("no JSON block or YAML frontmatter at the start of the file "
                    "(first line: %r)" % first[:60])


def _header(style, data, fm_lines, keys, body, text, bom, notes):
    if not body.strip():
        notes.append("card has no markdown body")
    return {
        "style": style,
        "data": data,
        "fm_lines": fm_lines,
        "keys": keys,
        "body": body,
        "eol": detect_eol(text),
        "bom": bom,
        "notes": notes,
    }


# ---------------------------------------------------------------------------
# YAML emission (stdlib only; values are never re-serialized destructively)
# ---------------------------------------------------------------------------

def plain_safe(value, flow=False):
    if value == "" or value != value.strip():
        return False
    if any(c in value for c in "\r\n\t"):
        return False
    if value[0] in "-?:,[]{}#&*!|>'\"%@\x60":
        return False
    if ": " in value or " #" in value or value.endswith(":"):
        return False
    if flow and any(c in value for c in ",[]{}"):
        return False
    if value.lower() in BOOL_WORDS:
        return False
    if NUM_RE.match(value) or DATE_RE.match(value):
        return False
    return True


def yaml_scalar(value, flow=False):
    if plain_safe(value, flow):
        return value
    return json.dumps(value, ensure_ascii=False)


def render_field(key, value):
    if isinstance(value, bool):
        return "%s: %s" % (key, "true" if value else "false")
    if value is None:
        return key + ": null"
    if isinstance(value, int):
        return "%s: %d" % (key, value)
    if isinstance(value, float):
        return "%s: %r" % (key, value)
    if isinstance(value, str):
        return key + ": " + yaml_scalar(value)
    if isinstance(value, list):
        if all(isinstance(x, (str, int, float, bool)) or x is None for x in value):
            items = []
            for item in value:
                if isinstance(item, str):
                    items.append(yaml_scalar(item, flow=True))
                elif item is None:
                    items.append("null")
                elif isinstance(item, bool):
                    items.append("true" if item else "false")
                else:
                    items.append(str(item))
            return key + ": [" + ", ".join(items) + "]"
    return key + ": " + json.dumps(value, ensure_ascii=False)


def scaffold_field(key):
    return render_field(key, SCAFFOLD[key])


def emit_card_frontmatter(data):
    lines = []
    for key in SPEC_ORDER:
        if key in data:
            lines.append(render_field(key, data[key]))
        else:
            lines.append(scaffold_field(key))
    for key in data:
        if key not in SPEC_ORDER:
            lines.append(render_field(key, data[key]))
    return lines


def merge_existing_frontmatter(fm_lines):
    """Add missing SPEC keys to existing YAML text; None when already complete."""
    blocks = {}
    order = []
    prefix = []
    cur = None
    for line in fm_lines:
        m = YAML_KEY_RE.match(line)
        if m:
            cur = m.group(1)
            order.append(cur)
            blocks[cur] = [line]
        elif cur is None:
            prefix.append(line)
        else:
            blocks[cur].append(line)
    missing = [k for k in SPEC_ORDER if k not in blocks]
    if not missing:
        return None, []
    out = list(prefix)
    for key in SPEC_ORDER:
        if key in blocks:
            out.extend(blocks[key])
        else:
            out.append(scaffold_field(key))
    for key in order:
        if key not in SPEC_ORDER:
            out.extend(blocks[key])
    return out, missing


def build_new_text(header):
    """Return (new_text, action, notes) or (None, None, notes) if unchanged."""
    notes = list(header["notes"])
    if header["data"] is not None:
        lines = emit_card_frontmatter(header["data"])
        action = "recover" if header["style"] == "yaml+fenced-json" else "convert"
        if header["style"] in ("fenced-json", "bare-json"):
            notes.append("JSON header rewritten as YAML frontmatter")
    else:
        lines, missing = merge_existing_frontmatter(header["fm_lines"])
        if lines is None:
            return None, None, notes
        action = "update"
        notes.append("existing YAML frontmatter: added " + ", ".join(missing))
    eol = header["eol"]
    out = ("\ufeff" if header["bom"] else "") + eol.join(["---"] + lines + ["---"])
    out += eol + eol + header["body"]
    return out, action, notes


def validate_output(new_text, header):
    """Re-parse generated text; returns an error string or None."""
    stripped = new_text[1:] if new_text.startswith("\ufeff") else new_text
    try:
        check = parse_header(stripped)
    except Malformed as exc:
        return "generated header cannot be re-parsed: %s" % exc
    if check["style"] != "yaml":
        return "generated header is not plain YAML frontmatter (style=%s)" % check["style"]
    if check["body"] != header["body"]:
        return "markdown body bytes changed"
    missing = [k for k in SPEC_ORDER if k not in check["keys"]]
    if missing:
        return "generated frontmatter is missing keys: " + ", ".join(missing)
    return None


# ---------------------------------------------------------------------------
# git baseline (for --verify body integrity)
# ---------------------------------------------------------------------------

def normalize_eol(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def git_show(rel, rev):
    try:
        proc = subprocess.run(["git", "-C", str(ROOT), "show", "%s:%s" % (rev, rel)],
                              capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.decode("utf-8", "replace")


# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------

def iter_cards(patterns):
    for folder in FOLDERS:
        base = TERMS / folder
        if not base.is_dir():
            continue
        for path in sorted(base.glob("*.md")):
            rel = path.relative_to(ROOT).as_posix()
            if not patterns:
                yield path, rel
                continue
            name = path.name
            if any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(name, pat)
                   for pat in patterns):
                yield path, rel


def cmd_migrate(args):
    stats = {"convert": 0, "recover": 0, "update": 0, "unchanged": 0,
             "malformed": 0, "failed": 0}
    style_count = {"bare-json": 0, "fenced-json": 0, "yaml": 0,
                   "yaml+fenced-json": 0}
    stray_fence = 0
    anomalies = []
    malformed = []
    per_folder = {f: {"found": 0, "convert": 0, "recover": 0, "update": 0,
                      "unchanged": 0, "malformed": 0, "failed": 0}
                  for f in FOLDERS}

    for path, rel in iter_cards(args.only):
        folder = rel.split("/")[1]
        per_folder[folder]["found"] += 1
        try:
            text, bom = read_text(path)
            header = parse_header(text, bom)
        except Malformed as exc:
            stats["malformed"] += 1
            per_folder[folder]["malformed"] += 1
            malformed.append((rel, str(exc)))
            continue
        style_count[header["style"]] = style_count.get(header["style"], 0) + 1
        if any(note.startswith("removed a stray") for note in header["notes"]):
            stray_fence += 1
        new_text, action, notes = build_new_text(header)
        if new_text is None:
            stats["unchanged"] += 1
            per_folder[folder]["unchanged"] += 1
            if args.verbose:
                print("  unchanged  %s" % rel)
            continue
        error = validate_output(new_text, header)
        if error:
            stats["failed"] += 1
            per_folder[folder]["failed"] += 1
            anomalies.append((rel, ["FAILED: " + error]))
            print("FAILED %s : %s" % (rel, error))
            continue
        if args.dry_run:
            print("  would-%-8s %s" % (action, rel))
        else:
            write_text(path, new_text)
            if args.verbose:
                print("  %-9s %s" % (action, rel))
        stats[action] += 1
        per_folder[folder][action] += 1
        extra = [n for n in notes if "rewritten as YAML" not in n
                 and "existing YAML frontmatter: added" not in n]
        if extra:
            anomalies.append((rel, extra))

    mode = "dry-run" if args.dry_run else "migrate"
    print("%s: %d card(s) scanned under Terms/{Concept,Method,Tool}"
          % (mode, sum(v["found"] for v in per_folder.values())))
    print("  converted (JSON -> YAML)         : %d" % stats["convert"])
    print("  recovered (rebuilt from JSON)    : %d" % stats["recover"])
    print("  updated (YAML, added missing keys): %d" % stats["update"])
    print("  unchanged (already schema v2)    : %d" % stats["unchanged"])
    print("  malformed (skipped, reported)    : %d" % stats["malformed"])
    print("  failed (aborted before write)    : %d" % stats["failed"])
    print("  header variants: bare JSON %d, fenced JSON %d, YAML %d, "
          "YAML+fenced JSON %d; stray closing fence %d"
          % (style_count["bare-json"], style_count["fenced-json"],
             style_count["yaml"], style_count["yaml+fenced-json"], stray_fence))
    for folder in FOLDERS:
        st = per_folder[folder]
        print("  %-8s %d card(s): convert %d, recover %d, update %d, "
              "unchanged %d, malformed %d, failed %d"
              % (folder, st["found"], st["convert"], st["recover"], st["update"],
                 st["unchanged"], st["malformed"], st["failed"]))
    if anomalies:
        print("anomalous headers (migrated, worth a look):")
        for rel, notes in anomalies:
            print("  %s : %s" % (rel, "; ".join(notes)))
    if malformed:
        print("MALFORMED (left untouched, reported not dropped):")
        for rel, why in malformed:
            print("  %s : %s" % (rel, why))
    return 1 if stats["failed"] else 0


def cmd_verify(args):
    total = 0
    ok = 0
    problems = []
    malformed = []
    body_checked = 0
    body_mismatch = 0
    body_skipped = []
    per_folder = {f: {"total": 0, "ok": 0, "bad": 0, "malformed": 0}
                  for f in FOLDERS}

    for path, rel in iter_cards(args.only):
        folder = rel.split("/")[1]
        per_folder[folder]["total"] += 1
        total += 1
        try:
            text, bom = read_text(path)
            header = parse_header(text, bom)
        except Malformed as exc:
            malformed.append((rel, str(exc)))
            per_folder[folder]["malformed"] += 1
            continue
        file_problems = []
        if header["style"] != "yaml":
            file_problems.append("header is not YAML frontmatter (style=%s)" % header["style"])
        missing = [k for k in SPEC_ORDER if k not in header["keys"]]
        if missing:
            file_problems.append("missing keys: " + ", ".join(missing))
        if header["data"] is not None:
            file_problems.append("leftover JSON card block in the header")
        base = git_show(rel, args.baseline)
        if base is None:
            body_skipped.append((rel, "not in %s (untracked)" % args.baseline))
        else:
            try:
                base_header = parse_header(base)
            except Malformed as exc:
                body_skipped.append((rel, "baseline header unparsable: %s" % exc))
            else:
                body_checked += 1
                if normalize_eol(base_header["body"]) != normalize_eol(header["body"]):
                    body_mismatch += 1
                    file_problems.append("body changed vs %s" % args.baseline)
        if file_problems:
            problems.append((rel, file_problems))
            per_folder[folder]["bad"] += 1
        else:
            ok += 1
            per_folder[folder]["ok"] += 1

    print("verify: %d card(s) scanned under Terms/{Concept,Method,Tool}" % total)
    print("  YAML frontmatter with %d keys : %d ok, %d failed, %d malformed"
          % (len(SPEC_ORDER), ok, len(problems), len(malformed)))
    print("  body identical to %-12s : %d checked, %d mismatched, %d skipped (EOL-normalized)"
          % (args.baseline, body_checked, body_mismatch, len(body_skipped)))
    for folder in FOLDERS:
        st = per_folder[folder]
        print("  %-8s %d card(s): %d ok, %d failed, %d malformed"
              % (folder, st["total"], st["ok"], st["bad"], st["malformed"]))
    if body_skipped:
        print("body check skipped:")
        for rel, why in body_skipped:
            print("  %s : %s" % (rel, why))
    if malformed:
        print("MALFORMED (skipped, reported not dropped):")
        for rel, why in malformed:
            print("  %s : %s" % (rel, why))
    if problems:
        print("FAILURES:")
        for rel, file_problems in problems:
            for problem in file_problems:
                print("  %s : %s" % (rel, problem))
    print("verify: %s" % ("PASS" if not problems else "FAIL"))
    return 0 if not problems else 1


def build_parser():
    parser = argparse.ArgumentParser(
        description="Migrate term-card headers to YAML frontmatter (schema v2).")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true",
                      help="show what would change, write nothing")
    mode.add_argument("--verify", action="store_true",
                      help="check YAML frontmatter and body integrity, write nothing")
    parser.add_argument("--only", action="append", default=[], metavar="GLOB",
                        help="only touch cards whose path or filename matches GLOB "
                             "(repeatable)")
    parser.add_argument("--baseline", default="HEAD", metavar="REV",
                        help="git revision used as the body baseline for --verify "
                             "(default: HEAD)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="print one line per card")
    return parser


def main(argv=None):
    utf8_stdout()
    args = build_parser().parse_args(argv)
    if args.verify:
        return cmd_verify(args)
    return cmd_migrate(args)


if __name__ == "__main__":
    sys.exit(main())
