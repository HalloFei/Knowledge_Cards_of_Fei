#!/usr/bin/env python
"""Build Maps/graph.json from Terms/ cards and validate the relation schema (SPEC v2).

Usage:
  python scripts/build_graph.py            # validate + write Maps/graph.json + review-queue.md
  python scripts/build_graph.py --check    # validate only, non-zero exit on errors
  python scripts/build_graph.py --verbose
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml")

ROOT = Path(__file__).resolve().parents[1]
TERMS = ROOT / "Terms"
MAPS = ROOT / "Maps"
NL = chr(10)

STAGES = {
    "data": "数据", "pretraining": "预训练", "post-training": "后训练",
    "inference": "推理", "agent": "智能体", "evaluation": "评测",
    "infra": "基础设施", "theory": "理论", "other": "其他",
}
STAGE_ORDER = {k: i for i, k in enumerate(
    ["data", "pretraining", "post-training", "inference", "agent",
     "evaluation", "infra", "theory", "other"])}

REL_TYPES = {"is_a", "part_of", "requires", "derives_from", "supersedes",
             "alternative_to", "contrasts_with", "implements", "related_weak"}
SYMMETRIC = {"alternative_to", "contrasts_with", "related_weak"}
DAG_TYPES = {"is_a", "part_of", "requires"}
DIMENSIONS = {"quality", "cost", "speed", "memory", "stability", "data",
              "generality", "control", "interpretability", "adoption", "other"}
CONFIDENCE = {"high", "medium", "low"}
EVIDENCE = {"card", "paper", "inferred"}
CARD_STATUS = {"asserted", "proposed", "rejected"}
REQUIRED_FIELDS = ["term", "folder", "definition", "tags", "stage", "problem",
                   "relation", "status", "storage_path"]
FOLDERS = {"Method", "Concept", "Tool"}
CAUSAL_CUES = ("因为", "导致", "只在", "使得", "否则", "一旦", "由于", "瓶颈", "代价")
MAIN_GRAPH_TYPES = {"is_a", "part_of", "requires", "supersedes"}
MARKS = "①②③④⑤⑥⑦⑧"

errors, warnings, lints = [], [], []


def err(code, where, msg):
    errors.append({"gate": code, "where": where, "message": msg})


def warn(code, where, msg):
    warnings.append({"gate": code, "where": where, "message": msg})


def lint(code, where, msg):
    lints.append({"gate": code, "where": where, "message": msg})


def slug(text):
    out = []
    for ch in str(text).strip().lower():
        out.append(ch if (ch.isalnum() or ch in "-_") else "-")
    s = "".join(out)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-") or "unnamed"


def norm(text):
    return " ".join(str(text).split()).strip().lower()


def split_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    rest = text[3:]
    if rest.startswith(NL):
        rest = rest[1:]
    end = rest.find(NL + "---")
    if end == -1:
        return None, text
    block = rest[:end]
    body = rest[end + 4:]
    try:
        data = yaml.safe_load(block)
    except yaml.YAMLError as exc:
        raise ValueError("YAML parse error: " + str(exc))
    if not isinstance(data, dict):
        return None, text
    return data, body


def split_items(raw):
    parts, cur = [], ""
    for ch in raw:
        if ch in MARKS:
            if cur.strip():
                parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return [p.strip(" 。.;；") for p in parts if p.strip(" 。.;；")]


def extract_pros_cons(body):
    start = -1
    for heading in ("## ⚖️ 优缺点", "## 优缺点"):
        start = body.find(heading)
        if start != -1:
            break
    if start == -1:
        return None, None
    section = body[start:]
    nxt = section.find(NL + "## ", 3)
    if nxt != -1:
        section = section[:nxt]
    pros, cons = None, None
    for line in section.splitlines():
        line = line.strip()
        for label, marker in (("优点", "- **优点**"), ("缺点", "- **缺点**")):
            if not line.startswith(marker):
                continue
            rest = line[len(marker):].lstrip(":：* ").strip()
            parts = split_items(rest)[:4]
            if label == "优点":
                pros = parts or None
            else:
                cons = parts or None
    return pros, cons


def load_cards():
    cards = {}
    for path in sorted(TERMS.rglob("*.md")):
        if path.parent.name not in FOLDERS:
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            warn("G1", rel, "empty card file (skipped)")
            continue
        try:
            fm, body = split_frontmatter(text)
        except ValueError as exc:
            err("G1", rel, str(exc))
            continue
        if fm is None:
            err("G1", rel, "no YAML frontmatter (run scripts/migrate_cards.py first)")
            continue
        fm["_path"] = rel
        fm["_body"] = body
        term = fm.get("term") or path.stem
        fm["term"] = term
        cand = slug(term)
        if cand in cards:
            alt = slug(path.stem)
            warn("G1", rel, "term " + repr(term) + " collides with " + cards[cand]["_path"] +
                 "; node id falls back to " + repr(alt) + " (reference it by full_form in relation targets)")
            cand = alt
            while cand in cards:
                cand = cand + "-2"
        fm["_id"] = cand
        cards[cand] = fm
    return cards


def build_index(cards):
    index = {}
    for nid, c in cards.items():
        keys = [c.get("term"), c.get("full_form"), nid]
        aliases = c.get("aliases") or []
        if isinstance(aliases, str):
            aliases = [aliases]
        keys.extend(aliases)
        for k in keys:
            if not k:
                continue
            index[norm(k)] = nid
            index[norm(slug(k))] = nid
    return index


def resolve(target, index):
    if not target:
        return None
    return index.get(norm(target)) or index.get(norm(slug(target)))


def check_card(nid, c, index):
    where = c["_path"]
    for field in REQUIRED_FIELDS:
        if field not in c:
            err("G1", where, "missing required field " + field)
    if c.get("folder") not in FOLDERS:
        err("G1", where, "folder must be one of " + str(sorted(FOLDERS)) + ", got " + repr(c.get("folder")))
    stage = str(c.get("stage") or "").strip()
    main_stage = stage.split("/")[0]
    if main_stage not in STAGES:
        err("G1", where, "stage " + repr(stage) + ": main stage not in vocabulary")
    if c.get("status") not in CARD_STATUS:
        err("G1", where, "status " + repr(c.get("status")) + " not in " + str(sorted(CARD_STATUS)))
    tags = c.get("tags")
    if not isinstance(tags, list) or not (1 <= len(tags) <= 6):
        warn("G1", where, "tags should be a list of 1-6 values, got " + repr(tags))

    problem = str(c.get("problem") or "").strip()
    if not problem:
        warn("G6", where, "problem is empty")
    else:
        if len(problem) > 60:
            lint("G9", where, "problem is " + str(len(problem)) + " chars (>60)")
        if not any(cue in problem for cue in CAUSAL_CUES):
            lint("G9", where, "problem has no causal cue (因为/导致/只在/使得/一旦)")

    rels = c.get("relation") or []
    if not isinstance(rels, list):
        err("G1", where, "relation must be a list")
        return []
    if len(rels) > 8:
        warn("G10", where, str(len(rels)) + " relations (>8)")

    out, seen, weak = [], set(), 0
    for i, rel in enumerate(rels):
        tag = where + " relation[" + str(i) + "]"
        if not isinstance(rel, dict):
            err("G1", tag, "relation entry is not a mapping")
            continue
        rtype = rel.get("type")
        if rtype not in REL_TYPES:
            err("G1", tag, "type " + repr(rtype) + " not in vocabulary")
            continue
        tgt_raw = rel.get("target")
        tgt = resolve(tgt_raw, index)
        external = bool(rel.get("external"))
        if tgt is None and not external:
            err("G2", tag, "target " + repr(tgt_raw) + " does not resolve to a card (set external: true if intentional)")
            continue
        if tgt == nid:
            err("G8", tag, "self-loop")
            continue
        conf = rel.get("confidence")
        if conf not in CONFIDENCE:
            err("G1", tag, "confidence " + repr(conf) + " not in " + str(sorted(CONFIDENCE)))
        ev = rel.get("evidence")
        if ev not in EVIDENCE:
            err("G1", tag, "evidence " + repr(ev) + " not in " + str(sorted(EVIDENCE)))
        if not str(rel.get("note") or "").strip():
            err("G1", tag, "note is required")
        if rtype == "requires":
            if rel.get("strength") not in ("hard", "soft"):
                err("G1", tag, "requires needs strength: hard|soft, got " + repr(rel.get("strength")))
        if rtype == "supersedes" and rel.get("dimension") not in DIMENSIONS:
            err("G5", tag, "supersedes requires a dimension from SPEC section 6")
        if rel.get("dimension") and rel.get("dimension") not in DIMENSIONS:
            err("G1", tag, "dimension " + repr(rel.get("dimension")) + " not in vocabulary")
        if rtype == "related_weak":
            weak += 1
            if rel.get("status") != "proposed" and c.get("status") != "proposed":
                err("G7", tag, "related_weak must carry status: proposed")
        key = (tgt, rtype)
        if key in seen:
            err("G8", tag, "duplicate edge " + rtype + " -> " + str(tgt))
            continue
        seen.add(key)
        out.append({
            "from": nid, "to": tgt, "type": rtype,
            "dimension": rel.get("dimension"),
            "when": rel.get("when"),
            "strength": rel.get("strength"),
            "confidence": conf,
            "evidence": ev,
            "note": rel.get("note"),
            "status": rel.get("status") or c.get("status"),
            "generated": False,
        })
    if weak > 2:
        warn("G7", where, str(weak) + " related_weak edges (>2)")
    return out


def propagate_symmetric(edges, nodes):
    have = {(e["from"], e["to"], e["type"]) for e in edges}
    extra = []
    for e in edges:
        if e["type"] not in SYMMETRIC or e["generated"]:
            continue
        back = (e["to"], e["from"], e["type"])
        if back in have:
            continue
        rev = dict(e)
        rev["from"] = e["to"]
        rev["to"] = e["from"]
        rev["generated"] = True
        rev["note"] = "auto-reverse of " + e["from"] + " -> " + e["to"]
        extra.append(rev)
        have.add(back)
        warn("G3", e["from"] + " <-> " + e["to"], "symmetric " + e["type"] + " was one-way; auto-generated reverse")
    return edges + extra


def check_cycles(edges):
    adj = {}
    for e in edges:
        if e["type"] not in DAG_TYPES:
            continue
        if e["type"] == "requires" and e.get("strength") != "hard":
            continue
        adj.setdefault(e["from"], []).append(e["to"])

    color, stack, cycles = {}, [], []

    def dfs(u):
        color[u] = 1
        stack.append(u)
        for v in adj.get(u, []):
            c = color.get(v, 0)
            if c == 1:
                i = stack.index(v)
                cycles.append(" -> ".join(stack[i:] + [v]))
            elif c == 0:
                dfs(v)
        stack.pop()
        color[u] = 2

    sys.setrecursionlimit(10000)
    for n in list(adj):
        if color.get(n, 0) == 0:
            dfs(n)
    for cyc in sorted(set(cycles)):
        err("G4", "cycle", "dependency cycle (check rel types): " + cyc)


def check_supersedes(edges):
    pairs = {(e["from"], e["to"]) for e in edges if e["type"] == "supersedes"}
    for a, b in sorted(pairs):
        if (b, a) in pairs and a < b:
            err("G5", a + " <-> " + b, "bidirectional supersedes")


def git_commit():
    try:
        res = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(ROOT),
                             capture_output=True, text=True, timeout=10)
        return res.stdout.strip() or None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate only, do not write graph.json")
    ap.add_argument("--out", default=str(MAPS / "graph.json"))
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    cards = load_cards()
    index = build_index(cards)

    nodes, edges = [], []
    for nid, c in cards.items():
        edges.extend(check_card(nid, c, index))
        stage = str(c.get("stage") or "other").strip()
        main_stage, _, substage = stage.partition("/")
        pros, cons = extract_pros_cons(c.get("_body") or "")
        year = c.get("year")
        if year is not None:
            try:
                year = int(year)
            except (TypeError, ValueError):
                warn("G1", c["_path"], "year " + repr(year) + " is not an int")
                year = None
        nodes.append({
            "id": nid,
            "term": c.get("term"),
            "label": c.get("term"),
            "fullForm": c.get("full_form") or c.get("term"),
            "folder": c.get("folder"),
            "stage": main_stage if main_stage in STAGES else "other",
            "substage": substage or None,
            "year": year,
            "definition": c.get("definition") or "",
            "problem": str(c.get("problem") or "").strip(),
            "pros": pros,
            "cons": cons,
            "tags": c.get("tags") or [],
            "path": c["_path"],
            "status": c.get("status"),
        })

    edges = propagate_symmetric(edges, nodes)
    check_cycles(edges)
    check_supersedes(edges)

    deg_out, deg_in = {}, {}
    for e in edges:
        deg_out[e["from"]] = deg_out.get(e["from"], 0) + 1
        deg_in[e["to"]] = deg_in.get(e["to"], 0) + 1
    for n in nodes:
        n["degree"] = deg_out.get(n["id"], 0) + deg_in.get(n["id"], 0)
        if n["stage"] != "other" and deg_out.get(n["id"], 0) == 0:
            warn("G6", n["path"], "no outgoing relation (isolated in the learning map)")

    proposed = [e for e in edges if e.get("status") == "proposed" and not e["generated"]]
    if edges and len(proposed) / max(1, len(edges)) > 0.25:
        warn("G7", "global", "proposed edges " + str(round(100.0 * len(proposed) / len(edges))) + "% > 25%")

    pipe_path = MAPS / "pipeline.yml"
    pipeline = []
    if pipe_path.exists():
        try:
            pipe = yaml.safe_load(pipe_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            err("P1", "Maps/pipeline.yml", "YAML error: " + str(exc))
            pipe = {}
        ids = {n["id"] for n in nodes}
        lanes = pipe.get("lanes") or []
        if not lanes:
            warn("P1", "Maps/pipeline.yml", "no lanes defined")
        for lane in lanes:
            steps = lane.get("steps") or []
            unknown = [s for s in steps if s not in ids]
            if unknown:
                err("P1", "Maps/pipeline.yml:" + str(lane.get("id")), "unknown node ids: " + ", ".join(unknown))
            pipeline.append({"id": lane.get("id"), "label": lane.get("label"),
                             "question": lane.get("question"),
                             "steps": [s for s in steps if s in ids]})

    stages_meta = []
    for sid in sorted(STAGES, key=lambda k: STAGE_ORDER[k]):
        subs = sorted({n["substage"] for n in nodes if n["stage"] == sid and n["substage"]})
        stages_meta.append({"id": sid, "label": STAGES[sid], "order": STAGE_ORDER[sid], "subs": subs})

    graph = {
        "meta": {
            "schemaVersion": 2,
            "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": "Terms/",
            "gitCommit": git_commit(),
            "spec": "Maps/SPEC.md",
            "edgeTypes": sorted(REL_TYPES),
            "mainGraphTypes": sorted(MAIN_GRAPH_TYPES),
            "dimensions": sorted(DIMENSIONS),
        },
        "stages": stages_meta,
        "nodes": sorted(nodes, key=lambda n: (STAGE_ORDER.get(n["stage"], 99), n["substage"] or "", n["year"] or 0, n["id"])),
        "edges": sorted(edges, key=lambda e: (e["type"], e["from"], e["to"])),
        "pipeline": pipeline,
    }

    print(json.dumps({"nodes": len(nodes), "edges": len(edges),
                      "errors": len(errors), "warnings": len(warnings), "lints": len(lints)},
                     ensure_ascii=False))

    if not args.check:
        MAPS.mkdir(exist_ok=True)
        Path(args.out).write_text(json.dumps(graph, ensure_ascii=False, indent=1), encoding="utf-8")
        print("wrote " + args.out)

    lines = ["# Relation review queue", "",
             "Generated by scripts/build_graph.py from Maps/SPEC.md gates. Re-run after edits.", ""]
    for title, bucket in (("Errors (block the build)", errors),
                          ("Warnings", warnings),
                          ("Lint", lints)):
        lines.append("## " + title)
        lines.append("")
        if not bucket:
            lines.append("- none")
        for item in bucket:
            lines.append("- [" + item["gate"] + "] " + item["where"] + ": " + item["message"])
        lines.append("")
    if not args.check:
        (MAPS / "review-queue.md").write_text(NL.join(lines), encoding="utf-8")

    if args.verbose:
        for bucket in (errors, warnings, lints):
            for item in bucket:
                print("  " + item["gate"] + " " + item["where"] + ": " + item["message"])

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
