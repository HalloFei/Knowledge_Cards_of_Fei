#!/usr/bin/env python3
"""Daily paper radar for the Literature repo.

Collects recent arXiv papers, enriches them with Hugging Face Daily Papers
signals, ranks them against a configurable research profile, and writes a
human-readable digest plus a JSON file for the card-writing agent.

Standard library only.
"""

from __future__ import annotations

import argparse
import copy
import html
import json
import re
import sys
import time
from datetime import date as Date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PROFILES_DIR = ROOT / "Automation" / "profiles"
LOCAL_TZ = timezone(timedelta(hours=8))
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"
USER_AGENT = "literature-paper-radar/0.1 (+https://github.com/HalloFei/Knowledge_Cards_of_Fei)"


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def strip_version(arxiv_id: str) -> str:
    return re.sub(r"v\d+$", "", arxiv_id.strip())


def parse_arxiv_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def http_get(url: str, timeout: int = 30, retries: int = 3) -> bytes:
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            request = Request(url, headers={"User-Agent": USER_AGENT})
            with urlopen(request, timeout=timeout) as response:
                return response.read()
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt + 1 < retries:
                if isinstance(exc, HTTPError) and exc.code == 429:
                    time.sleep(20 * (attempt + 1))
                else:
                    time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed after {retries} attempts: {url}: {last_error}")


def load_profile(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def resolve_profile(value: str) -> Path:
    """Resolve a profile name (semantics) or a path (Automation/profiles/x.json)."""
    direct = Path(value)
    if direct.exists():
        return direct.resolve()
    for candidate in (PROFILES_DIR / value, PROFILES_DIR / f"{value}.json"):
        if candidate.exists():
            return candidate.resolve()
    raise FileNotFoundError(f"profile not found: {value}")


def available_profiles() -> list[Path]:
    if not PROFILES_DIR.exists():
        return []
    return sorted(PROFILES_DIR.glob("*.json"))


def select_topics(profile: dict[str, Any], raw_topics: str | None) -> dict[str, Any]:
    """Return a copy of profile with only the selected topic groups."""
    groups = profile.get("keywords", [])
    known = [group.get("group", "") for group in groups]
    if not raw_topics:
        requested = list(profile.get("default_topics") or known)
    else:
        requested = [item.strip() for item in raw_topics.split(",") if item.strip()]
    unknown = [item for item in requested if item not in known]
    if unknown:
        raise ValueError(f"unknown topic(s): {', '.join(unknown)}; available: {', '.join(known)}")
    result = copy.deepcopy(profile)
    result["keywords"] = [group for group in groups if group.get("group") in requested]
    result["selected_topics"] = requested
    return result


def fetch_arxiv(
    categories: list[str],
    start: datetime,
    end: datetime,
    max_results: int = 3000,
) -> list[dict[str, Any]]:
    query = " OR ".join(f"cat:{category}" for category in categories)
    params = {
        "search_query": f"({query}) AND submittedDate:[{start:%Y%m%d%H%M} TO {end:%Y%m%d%H%M}]",
        "start": "0",
        "max_results": str(max_results),
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    papers: list[dict[str, Any]] = []
    start_index = 0
    page_size = 500
    total_results: int | None = None
    while True:
        params.update({"start": str(start_index), "max_results": str(page_size)})
        url = "https://export.arxiv.org/api/query?" + urlencode(params)
        raw = http_get(url)
        root = ET.fromstring(raw)
        if total_results is None:
            total_node = root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults")
            total_results = int(total_node.text) if total_node is not None and total_node.text else 0
            print(f"[radar] arXiv reports {total_results} matches")
        entries = root.findall(f"{ATOM}entry")
        if not entries:
            break
        for entry in entries:
            raw_id = clean_text(entry.findtext(f"{ATOM}id"))
            arxiv_id = strip_version(raw_id.rsplit("/", 1)[-1])
            if not arxiv_id:
                continue
            title = clean_text(entry.findtext(f"{ATOM}title"))
            abstract = clean_text(entry.findtext(f"{ATOM}summary"))
            authors = [
                clean_text(author.findtext(f"{ATOM}name"))
                for author in entry.findall(f"{ATOM}author")
            ]
            authors = [author for author in authors if author]
            published = parse_arxiv_datetime(entry.findtext(f"{ATOM}published"))
            updated = parse_arxiv_datetime(entry.findtext(f"{ATOM}updated"))
            primary = entry.find(f"{ARXIV}primary_category")
            categories_found = [
                category.attrib.get("term", "")
                for category in entry.findall(f"{ATOM}category")
            ]
            abs_url = ""
            for link in entry.findall(f"{ATOM}link"):
                if link.attrib.get("rel") == "alternate":
                    abs_url = link.attrib.get("href", "")
                    break
            papers.append(
                {
                    "arxiv_id": arxiv_id,
                    "title": title,
                    "abstract": abstract,
                    "authors": authors,
                    "published": published.isoformat() if published else "",
                    "published_date": published.date().isoformat() if published else "",
                    "updated": updated.isoformat() if updated else "",
                    "primary_category": primary.attrib.get("term", "") if primary is not None else "",
                    "categories": categories_found,
                    "comment": clean_text(entry.findtext(f"{ARXIV}comment")),
                    "journal_ref": clean_text(entry.findtext(f"{ARXIV}journal_ref")),
                    "url": f"https://arxiv.org/abs/{arxiv_id}",
                }
            )
        start_index += len(entries)
        if start_index >= (total_results or 0) or start_index >= max_results:
            break
        time.sleep(3)
    return papers


def fetch_arxiv_rss(categories: list[str]) -> list[dict[str, Any]]:
    """Fallback source: arXiv's daily RSS feed (today's announcements)."""
    papers: dict[str, dict[str, Any]] = {}
    for index, category in enumerate(categories):
        if index:
            time.sleep(1)
        url = f"https://rss.arxiv.org/rss/{category}"
        raw = http_get(url, timeout=20, retries=1)
        root = ET.fromstring(raw)
        channel = root.find("channel")
        if channel is None:
            continue
        for item in channel.findall("item"):
            link = clean_text(item.findtext("link"))
            arxiv_id = strip_version(link.rsplit("/", 1)[-1])
            if not arxiv_id:
                continue
            description = clean_text(item.findtext("description"))
            description = re.sub(r"^arXiv:\S+\s+Announce Type:\s*\S+\s+", "", description)
            description = re.sub(r"^Abstract:\s*", "", description)
            authors_raw = clean_text(item.findtext("{http://purl.org/dc/elements/1.1/}creator"))
            authors = [author.strip() for author in authors_raw.split(",") if author.strip()]
            published = None
            pub_date = clean_text(item.findtext("pubDate"))
            if pub_date:
                try:
                    published = datetime.strptime(pub_date, "%a, %d %b %Y %H:%M:%S %z").astimezone(timezone.utc)
                except ValueError:
                    published = None
            cats = [clean_text(node.text) for node in item.findall("category") if clean_text(node.text)]
            papers[arxiv_id] = {
                "arxiv_id": arxiv_id,
                "title": clean_text(item.findtext("title")),
                "abstract": description,
                "authors": authors,
                "published": published.isoformat() if published else "",
                "published_date": published.date().isoformat() if published else "",
                "updated": "",
                "primary_category": cats[0] if cats else category,
                "categories": cats or [category],
                "comment": "",
                "journal_ref": "",
                "url": f"https://arxiv.org/abs/{arxiv_id}",
            }
    return sorted(papers.values(), key=lambda paper: paper.get("published", ""), reverse=True)


def fetch_hf_daily() -> dict[str, dict[str, Any]]:
    url = "https://huggingface.co/api/daily_papers?limit=100"
    raw = http_get(url, timeout=25, retries=2)
    data = json.loads(raw.decode("utf-8"))
    result: dict[str, dict[str, Any]] = {}
    for item in data:
        paper = item.get("paper", item)
        arxiv_id = strip_version(str(paper.get("id", "")))
        if not arxiv_id:
            continue
        result[arxiv_id] = {
            "upvotes": int(paper.get("upvotes") or 0),
            "github_repo": paper.get("githubRepo") or "",
            "project_page": paper.get("projectPage") or "",
            "ai_summary": clean_text(paper.get("ai_summary")),
            "submitted_on_daily_at": paper.get("submittedOnDailyAt") or "",
            "hf_url": f"https://huggingface.co/papers/{arxiv_id}",
        }
    return result


def term_pattern(term: str) -> re.Pattern[str]:
    return re.compile(r"(?<![a-z0-9])" + re.escape(term.lower()) + r"(?![a-z0-9])")


def score_paper(
    paper: dict[str, Any],
    profile: dict[str, Any],
    hf: dict[str, Any] | None,
    end: datetime,
) -> dict[str, Any]:
    title = paper["title"].lower()
    abstract = paper["abstract"].lower()
    group_scores: list[tuple[str, str, int, list[str]]] = []
    for group in profile.get("keywords", []):
        weight = int(group.get("weight", 1))
        title_hits: list[str] = []
        abstract_hits: list[str] = []
        for term in group.get("terms", []):
            pattern = term_pattern(term)
            if pattern.search(title):
                title_hits.append(term)
            elif pattern.search(abstract):
                abstract_hits.append(term)
        raw = weight * (2 * len(title_hits) + len(abstract_hits))
        if raw:
            group_scores.append((group.get("group", ""), group.get("label", ""), raw, title_hits + abstract_hits))

    group_scores.sort(key=lambda item: item[2], reverse=True)
    if group_scores:
        top = group_scores[0][2]
        others = sum(item[2] for item in group_scores[1:])
        relevance = min(45.0, 3.0 * top + 0.75 * others)
    else:
        relevance = 0.0

    venue_text = f"{paper.get('comment', '')} {paper.get('journal_ref', '')}".lower()
    venue_hits = [
        venue
        for venue in profile.get("venues", [])
        if re.search(r"(?<![a-z0-9])" + re.escape(venue.lower()) + r"(?![a-z0-9])", venue_text)
    ]
    is_workshop = bool(re.search(r"\b(workshop|challenge|tutorial|demo track)\b", venue_text, re.IGNORECASE))
    venue_score = 25.0 if venue_hits and not is_workshop else 0.0

    code_text = f"{paper.get('abstract', '')} {paper.get('comment', '')} {paper.get('journal_ref', '')}"
    has_github = bool(re.search(r"github\.com/[\w.-]+/[\w.-]+", code_text, re.IGNORECASE))
    if hf and hf.get("github_repo"):
        has_github = True
    has_project_page = bool(re.search(r"project[\s-]?page", code_text, re.IGNORECASE))
    if hf and hf.get("project_page"):
        has_project_page = True
    code_score = (8.0 if has_github else 0.0) + (2.0 if has_project_page and not has_github else 0.0)
    code_score = min(10.0, code_score)

    upvotes = int(hf.get("upvotes", 0)) if hf else 0
    community = min(40.0, upvotes / 100.0 * 40.0)
    if hf:
        community += 3.0
    community = min(43.0, community)

    published = parse_arxiv_datetime(paper.get("published")) or end
    age_days = max(0.0, (end - published).total_seconds() / 86400.0)
    recency = max(0.0, 10.0 - age_days * 1.2)

    total = relevance + venue_score + code_score + community + recency
    return {
        "score": round(total, 2),
        "parts": {
            "relevance": round(relevance, 2),
            "venue": round(venue_score, 2),
            "code": round(code_score, 2),
            "community": round(community, 2),
            "recency": round(recency, 2),
        },
        "matched_groups": [
            {"group": group, "label": label, "weighted_hits": raw, "terms": terms[:8]}
            for group, label, raw, terms in group_scores
        ],
        "venue_hits": venue_hits,
        "has_github": has_github,
        "has_project_page": has_project_page,
        "hf_upvotes": upvotes,
        "hf_url": hf.get("hf_url", "") if hf else "",
        "hf_ai_summary": hf.get("ai_summary", "") if hf else "",
    }


def track_of(paper: dict[str, Any], profile: dict[str, Any]) -> str:
    labels = profile.get("track_labels", {})
    if paper.get("primary_category") in labels:
        return paper["primary_category"]
    for category in paper.get("categories", []):
        if category in labels:
            return category
    return "other"


def select_papers(
    papers: list[dict[str, Any]],
    limit: int,
    max_per_track: int,
    profile: dict[str, Any],
) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for paper in sorted(papers, key=lambda item: item.get("score", 0), reverse=True):
        track = paper.get("track", "other")
        if counts.get(track, 0) >= max_per_track:
            continue
        selected.append(paper)
        counts[track] = counts.get(track, 0) + 1
        if len(selected) >= limit:
            break
    if len(selected) < limit:
        chosen = {paper["arxiv_id"] for paper in selected}
        for paper in sorted(papers, key=lambda item: item.get("score", 0), reverse=True):
            if paper["arxiv_id"] in chosen:
                continue
            selected.append(paper)
            chosen.add(paper["arxiv_id"])
            if len(selected) >= limit:
                break
    return selected


def load_seen(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"papers": {}}
    try:
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, dict) and isinstance(data.get("papers"), dict):
            return data
    except (json.JSONDecodeError, OSError):
        pass
    return {"papers": {}}


def save_seen(path: Path, seen: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(seen, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def existing_card_ids(root: Path) -> set[str]:
    ids: set[str] = set()
    card_dir = root / "Cards" / "Paper"
    if not card_dir.exists():
        return ids
    for path in card_dir.glob("*.md"):
        try:
            head = path.read_text(encoding="utf-8", errors="ignore")[:3000]
        except OSError:
            continue
        match = re.search(r'"arxiv_id"\s*:\s*"([^"]+)"', head)
        if match:
            ids.add(strip_version(match.group(1)))
    return ids


def markdown_escape(value: str) -> str:
    return value.replace("|", r"\|").replace("\n", " ")


def short_authors(authors: list[str], limit: int = 6) -> str:
    if not authors:
        return "—"
    if len(authors) <= limit:
        return ", ".join(authors)
    return ", ".join(authors[:limit]) + f", et al. ({len(authors)})"


def render_digest(
    path: Path,
    day: Date,
    selected: list[dict[str, Any]],
    stats: dict[str, Any],
    window_start: datetime,
    window_end: datetime,
) -> None:
    lines: list[str] = []
    lines.append(f"# 论文雷达 · {day.isoformat()}")
    lines.append("")
    lines.append(
        f"> 窗口：{window_start.astimezone(LOCAL_TZ):%Y-%m-%d %H:%M} — "
        f"{window_end.astimezone(LOCAL_TZ):%Y-%m-%d %H:%M}（Asia/Shanghai）  "
    )
    lines.append(
        f"> 候选 {stats['fetched']} 篇，去重后 {stats['after_dedup']} 篇，入选 {len(selected)} 篇。"
        "分数是筛选代理，不是引用影响力。  "
    )
    lines.append(f"> Profile：{stats.get('profile_name', '')}（{stats.get('profile', '')}）  ")
    lines.append(f"> Topics：{', '.join(stats.get('topics', [])) or 'all'}  ")
    lines.append(f"> Source：{stats.get('source', 'arxiv-api')}")
    lines.append("> 推荐分 = relevance (≤45) + venue (≤25) + code (≤10) + community (≤43) + recency (≤10)，上限 133。")
    lines.append("")
    lines.append("## 今日入选")
    lines.append("")
    lines.append("| # | 论文 | 方向 | 推荐分 | 社区 | 代码 |")
    lines.append("| --- | --- | --- | ---: | ---: | :---: |")
    for index, paper in enumerate(selected, start=1):
        track = paper.get("track_label", paper.get("track", "other"))
        title = markdown_escape(paper["title"])
        url = paper["url"]
        code = "✓" if paper["signals"]["has_github"] else "—"
        community = paper["signals"]["hf_upvotes"]
        lines.append(
            f"| {index} | [{title}]({url}) | {track} | {paper['score']:.1f} | "
            f"{community} | {code} |"
        )
    lines.append("")
    for index, paper in enumerate(selected, start=1):
        signals = paper["signals"]
        parts = signals["parts"]
        lines.append(f"## {index}. {paper['title']}")
        lines.append("")
        lines.append(f"- **arXiv**: [{paper['arxiv_id']}]({paper['url']})")
        lines.append(f"- **方向**: {paper.get('track_label', paper.get('track', 'other'))} · {paper.get('primary_category', '')}")
        lines.append(f"- **作者**: {short_authors(paper.get('authors', []))}")
        lines.append(f"- **发布**: {paper.get('published_date', '') or '—'}")
        lines.append(
            f"- **推荐分**: {paper['score']:.1f} "
            f"（相关 {parts['relevance']:.1f} / 录用 {parts['venue']:.1f} / "
            f"代码 {parts['code']:.1f} / 社区 {parts['community']:.1f} / 新近 {parts['recency']:.1f}）"
        )
        matched = ", ".join(
            f"{group['label']}({group['weighted_hits']})" for group in signals["matched_groups"][:3]
        )
        if matched:
            lines.append(f"- **命中方向**: {matched}")
        if signals["venue_hits"]:
            lines.append(f"- **录用信号**: {', '.join(signals['venue_hits'])}")
        if signals["has_github"]:
            lines.append("- **代码**: 摘要/comment 或 HF 页面检测到 GitHub")
        if signals["hf_url"]:
            lines.append(f"- **HF Daily Papers**: {signals['hf_upvotes']} upvotes · {signals['hf_url']}")
        lines.append("")
        lines.append(f"> {paper['abstract'][:900]}{'…' if len(paper['abstract']) > 900 else ''}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 下一步")
    lines.append("")
    lines.append("- 选 5 篇写 Cards/Paper/<arxiv_id>--<slug>.md。")
    lines.append("- 卡片只基于标题/摘要/元数据；需要更强证据时再下 PDF。")
    lines.append("- 加 --commit 后，本次入选会写入 Automation/state/seen.json。")
    lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Collect and rank recent arXiv papers.")
    parser.add_argument("--days", type=int, default=2, help="lookback window in days (default: 2)")
    parser.add_argument("--limit", type=int, default=None, help="number of papers to select")
    parser.add_argument("--date", type=str, default=None, help="local date YYYY-MM-DD (default: today)")
    parser.add_argument("--include-seen", action="store_true", help="do not exclude previously selected papers")
    parser.add_argument("--commit", action="store_true", help="write selected papers to state/seen.json")
    parser.add_argument("--no-hf", action="store_true", help="skip Hugging Face Daily Papers")
    parser.add_argument("--source", choices=["auto", "api", "rss"], default="auto", help="arXiv source: auto falls back to RSS on API failure")
    parser.add_argument("--max-per-track", type=int, default=None, help="cap papers per primary track")
    parser.add_argument("--force", action="store_true", help="overwrite an existing digest")
    parser.add_argument("--profile", type=str, default="embodied", help="profile name (embodied, semantics) or path to JSON")
    parser.add_argument("--topics", type=str, default=None, help="comma-separated topic groups to use; default: all in profile")
    parser.add_argument("--list-profiles", action="store_true", help="list available profiles and exit")
    parser.add_argument("--list-topics", action="store_true", help="list topics in the selected profile and exit")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "Digests")
    parser.add_argument("--json-dir", type=Path, default=ROOT / "Automation" / "out")
    parser.add_argument("--seen-path", type=Path, default=ROOT / "Automation" / "state" / "seen.json")
    parser.add_argument("--mark-seen", type=Path, default=None, help="mark selected papers from an existing out JSON as seen, then exit")
    parser.add_argument("--mark-limit", type=int, default=None, help="with --mark-seen, only mark the first N selected papers")
    args = parser.parse_args(argv)

    if args.list_profiles:
        for path in available_profiles():
            data = load_profile(path)
            print(f"{data.get('id', path.stem):<12} {data.get('name', ''):<28} {','.join(data.get('categories', []))}")
        return 0

    try:
        profile_path = resolve_profile(args.profile)
    except FileNotFoundError as exc:
        parser.error(str(exc))
    profile = load_profile(profile_path)

    if args.list_topics:
        for group in profile.get("keywords", []):
            print(f"{group.get('group', ''):<14} w={group.get('weight', 1):<2} {group.get('label', '')} ({len(group.get('terms', []))} terms)")
        return 0

    try:
        profile = select_topics(profile, args.topics)
    except ValueError as exc:
        parser.error(str(exc))

    if args.mark_seen:
        try:
            payload = json.loads(args.mark_seen.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"[radar] cannot read {args.mark_seen}: {exc}", file=sys.stderr)
            return 1
        selected = payload.get("selected", [])
        if args.mark_limit:
            selected = selected[: args.mark_limit]
        seen = load_seen(args.seen_path)
        now = datetime.now(LOCAL_TZ).isoformat(timespec="seconds")
        for paper in selected:
            arxiv_id = strip_version(str(paper.get("arxiv_id", "")))
            if not arxiv_id:
                continue
            existing = seen.setdefault("papers", {}).get(arxiv_id, {})
            seen["papers"][arxiv_id] = {
                "title": paper.get("title", ""),
                "first_seen": existing.get("first_seen", now),
                "last_seen": now,
                "digest": payload.get("date", ""),
            }
        save_seen(args.seen_path, seen)
        print(f"[radar] marked {len(selected)} papers as seen in {args.seen_path}")
        return 0

    if args.date:
        try:
            day = datetime.strptime(args.date, "%Y-%m-%d").date()
        except ValueError:
            parser.error("--date must be YYYY-MM-DD")
    else:
        day = datetime.now(LOCAL_TZ).date()

    limit = args.limit or int(profile.get("limits", {}).get("daily", 10))
    max_per_track = args.max_per_track or int(profile.get("max_per_track", 4))
    window_end = datetime.combine(day, datetime.max.time(), tzinfo=LOCAL_TZ).replace(microsecond=0)
    window_start = window_end - timedelta(days=max(1, args.days))

    print(f"[radar] window {window_start.isoformat()} -> {window_end.isoformat()}")
    source_used = "arxiv-api"
    if args.source == "rss":
        papers = fetch_arxiv_rss(profile["categories"])
        source_used = "arxiv-rss"
    else:
        try:
            papers = fetch_arxiv(profile["categories"], window_start.astimezone(timezone.utc), window_end.astimezone(timezone.utc))
        except (RuntimeError, ET.ParseError) as exc:
            if args.source == "api":
                print(f"[radar] arXiv API failed: {exc}", file=sys.stderr)
                return 1
            print(f"[radar] arXiv API failed ({exc}); falling back to RSS", file=sys.stderr)
            papers = fetch_arxiv_rss(profile["categories"])
            source_used = "arxiv-rss"
    print(f"[radar] fetched {len(papers)} papers via {source_used}")
    if profile.get("primary_only"):
        before = len(papers)
        papers = [paper for paper in papers if paper.get("primary_category") in profile["categories"]]
        print(f"[radar] primary-category filter: {before} -> {len(papers)}")

    hf_map: dict[str, dict[str, Any]] = {}
    if not args.no_hf and papers:
        try:
            hf_map = fetch_hf_daily()
            print(f"[radar] HF daily papers: {len(hf_map)} entries")
        except Exception as exc:
            print(f"[radar] HF enrichment skipped: {exc}", file=sys.stderr)

    seen = load_seen(args.seen_path)
    seen_ids = set(seen.get("papers", {}))
    card_ids = existing_card_ids(ROOT)
    excluded_ids = set() if args.include_seen else (seen_ids | card_ids)

    scored: list[dict[str, Any]] = []
    for paper in papers:
        if paper["arxiv_id"] in excluded_ids:
            continue
        hf = hf_map.get(paper["arxiv_id"])
        signals = score_paper(paper, profile, hf, window_end)
        track = track_of(paper, profile)
        scored.append(
            {
                **paper,
                "track": track,
                "track_label": profile.get("track_labels", {}).get(track, track),
                "signals": signals,
                "score": signals["score"],
            }
        )
    scored.sort(key=lambda item: item["score"], reverse=True)
    selected = select_papers(scored, limit, max_per_track, profile)

    digest_path = args.out_dir / f"{day.isoformat()}.md"
    if digest_path.exists() and not args.force:
        print(f"[radar] digest already exists: {digest_path} (use --force to overwrite)", file=sys.stderr)
        return 2

    stats = {
        "fetched": len(papers),
        "after_dedup": len(scored),
        "selected": len(selected),
        "profile": profile.get("id", ""),
        "profile_name": profile.get("name", ""),
        "topics": profile.get("selected_topics", []),
        "source": source_used,
    }
    render_digest(digest_path, day, selected, stats, window_start, window_end)

    args.json_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.json_dir / f"{day.isoformat()}.json"
    payload = {
        "date": day.isoformat(),
        "window": {"start": window_start.isoformat(), "end": window_end.isoformat(), "days": args.days},
        "stats": stats,
        "profile": {
            "id": profile.get("id", ""),
            "name": profile.get("name", ""),
            "path": str(profile_path),
            "topics": profile.get("selected_topics", []),
        },
        "selected": selected,
        "runner_ups": [paper for paper in scored if paper["arxiv_id"] not in {item["arxiv_id"] for item in selected}][:30],
    }
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    if args.commit:
        now = datetime.now(LOCAL_TZ).isoformat(timespec="seconds")
        for paper in selected:
            seen.setdefault("papers", {})[paper["arxiv_id"]] = {
                "title": paper["title"],
                "first_seen": seen.get("papers", {}).get(paper["arxiv_id"], {}).get("first_seen", now),
                "last_seen": now,
                "digest": day.isoformat(),
            }
        save_seen(args.seen_path, seen)

    print(f"[radar] wrote {digest_path}")
    print(f"[radar] wrote {json_path}")
    print(f"[radar] selected {len(selected)} / {len(scored)} candidates")
    for index, paper in enumerate(selected[:10], start=1):
        print(f"  {index:>2}. {paper['score']:5.1f}  {paper['arxiv_id']}  {paper['title'][:88]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
