#!/usr/bin/env python3
"""Fast, network-free tests for the paper radar."""

from __future__ import annotations

import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import radar  # noqa: E402

PROFILE = {
    "keywords": [
        {
            "group": "embodied",
            "label": "具身 / 机器人",
            "weight": 3,
            "terms": ["robot", "robot learning", "embodied"],
        }
    ],
    "venues": ["neurips", "corl", "iros"],
    "track_labels": {"cs.RO": "机器人 / 具身智能", "cs.CV": "计算机视觉"},
}


def make_paper(**overrides):
    paper = {
        "arxiv_id": "2610.00001",
        "title": "Robot Learning with World Models",
        "abstract": "We study robot learning and embodied control.",
        "authors": ["A. Author"],
        "published": "2026-10-26T00:00:00+00:00",
        "published_date": "2026-10-26",
        "primary_category": "cs.RO",
        "categories": ["cs.RO"],
        "comment": "",
        "journal_ref": "",
        "url": "https://arxiv.org/abs/2610.00001",
    }
    paper.update(overrides)
    return paper


class RadarTests(unittest.TestCase):
    def test_strip_version(self):
        self.assertEqual(radar.strip_version("2610.12345v3"), "2610.12345")
        self.assertEqual(radar.strip_version("2610.12345"), "2610.12345")

    def test_term_boundary(self):
        pattern = radar.term_pattern("agent")
        self.assertTrue(pattern.search("an agent acts"))
        self.assertFalse(pattern.search("agents act"))
        self.assertFalse(pattern.search("agentic workflow"))

    def test_workshop_does_not_count_as_venue(self):
        paper = make_paper(comment="Accepted at the NeurIPS 2026 Workshop on Robot Learning")
        signals = radar.score_paper(paper, PROFILE, None, datetime(2026, 10, 27, tzinfo=timezone.utc))
        self.assertEqual(signals["parts"]["venue"], 0.0)
        self.assertTrue(signals["parts"]["relevance"] > 0)

    def test_main_conference_counts_as_venue(self):
        paper = make_paper(comment="Accepted at NeurIPS 2026. Project page: https://example.com")
        signals = radar.score_paper(paper, PROFILE, None, datetime(2026, 10, 27, tzinfo=timezone.utc))
        self.assertEqual(signals["parts"]["venue"], 25.0)
        self.assertEqual(signals["parts"]["code"], 2.0)

    def test_code_signal(self):
        paper = make_paper(abstract="Robot learning code: https://github.com/example/project")
        signals = radar.score_paper(paper, PROFILE, None, datetime(2026, 10, 27, tzinfo=timezone.utc))
        self.assertTrue(signals["has_github"])
        self.assertEqual(signals["parts"]["code"], 8.0)

    def test_score_is_bounded(self):
        paper = make_paper(
            title="Robot Learning Embodied World Models",
            abstract="robot robot learning embodied embodied " * 50,
            comment="Accepted at NeurIPS 2026",
        )
        signals = radar.score_paper(paper, PROFILE, {"upvotes": 1000, "github_repo": "x"}, datetime(2026, 10, 27, tzinfo=timezone.utc))
        self.assertLessEqual(signals["score"], 133.0)
        self.assertLessEqual(signals["parts"]["relevance"], 45.0)

    def test_resolve_profile_by_name(self):
        path = radar.resolve_profile("semantics")
        self.assertEqual(path.name, "semantics.json")
        self.assertTrue(path.exists())

    def test_select_topics_uses_default_topics(self):
        profile = {
            "keywords": [{"group": "a"}, {"group": "b"}],
            "default_topics": ["b"],
        }
        selected = radar.select_topics(profile, None)
        self.assertEqual([group["group"] for group in selected["keywords"]], ["b"])
        self.assertEqual(selected["selected_topics"], ["b"])

    def test_select_topics_subset(self):
        profile = {
            "keywords": [{"group": "a"}, {"group": "b"}],
            "default_topics": ["a", "b"],
        }
        selected = radar.select_topics(profile, "a")
        self.assertEqual([group["group"] for group in selected["keywords"]], ["a"])
        self.assertEqual(selected["selected_topics"], ["a"])

    def test_select_topics_rejects_unknown(self):
        profile = {"keywords": [{"group": "a"}], "default_topics": ["a"]}
        with self.assertRaises(ValueError):
            radar.select_topics(profile, "nope")

    def test_select_respects_track_cap_then_fills(self):
        papers = [
            {"arxiv_id": "1", "track": "cs.RO", "score": 10},
            {"arxiv_id": "2", "track": "cs.RO", "score": 9},
            {"arxiv_id": "3", "track": "cs.CV", "score": 8},
        ]
        selected = radar.select_papers(papers, limit=3, max_per_track=1, profile={})
        self.assertEqual([paper["arxiv_id"] for paper in selected], ["1", "3", "2"])


if __name__ == "__main__":
    unittest.main()
