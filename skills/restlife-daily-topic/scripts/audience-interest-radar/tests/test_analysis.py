from __future__ import annotations

import unittest
from datetime import datetime, timezone

from audience_radar.analysis import (
    classify_comment,
    detect_base_noise,
    detect_motif_context_noise,
    mark_bulk_ultra_short,
    mark_duplicate_titles,
    parse_iso8601_duration,
)
from audience_radar.models import VideoRecord


def make_video(video_id: str, title: str, *, channel: str = "c", duration: int = 600) -> VideoRecord:
    return VideoRecord(
        video_id=video_id,
        title=title,
        description="home garden build",
        channel_id=channel,
        channel_title=channel,
        published_at=datetime(2026, 8, 20, tzinfo=timezone.utc),
        duration_seconds=duration,
        view_count=1000,
        like_count=50,
        comment_count=10,
    )


class AnalysisTests(unittest.TestCase):
    def test_duration_parsing(self) -> None:
        self.assertEqual(parse_iso8601_duration("PT1H2M3S"), 3723)
        self.assertEqual(parse_iso8601_duration("PT45S"), 45)

    def test_comment_intent_categories_are_distinct(self) -> None:
        self.assertEqual(classify_comment("I want to live here forever"), "desire_own_or_live")
        self.assertEqual(classify_comment("This is the life, my goal"), "desire_copy_lifestyle")
        self.assertEqual(classify_comment("How did you build the beds?"), "practical_learning")
        self.assertEqual(classify_comment("Your story made me cry"), "story_empathy")
        self.assertEqual(classify_comment("Love your channel"), "creator_affinity")
        self.assertEqual(classify_comment("So beautiful and cozy"), "aesthetic_only")

    def test_ai_plot_music_and_accidental_noise(self) -> None:
        video = make_video("ai", "AI Generated Mansion Concept Design")
        video.description = "Midjourney render with a shocking movie recap ending and relaxing music"
        flags = detect_base_noise(
            video,
            ["off grid homestead tour"],
            ultra_short_max_seconds=45,
            minimum_query_overlap=0.5,
        )
        self.assertTrue({"ai_concept", "plot_conflict", "music_ambient"}.issubset(flags))

        unrelated = make_video("x", "Fast Car Review")
        unrelated.description = "Track speed test"
        flags = detect_base_noise(
            unrelated,
            ["family food garden tour"],
            ultra_short_max_seconds=45,
            minimum_query_overlap=0.2,
        )
        self.assertIn("accidental_keyword", flags)

    def test_duplicate_and_bulk_short_flags(self) -> None:
        best = make_video("a", "Our Off Grid Home Tour 4K", channel="one")
        best.view_count = 9000
        copy = make_video("b", "Our Off Grid Home Tour HD", channel="two")
        mark_duplicate_titles([best, copy], 0.92)
        self.assertIn("duplicate_title", copy.noise_flags)
        self.assertIn("possible_repost", copy.noise_flags)

        shorts = [make_video(str(index), f"Garden tip {index}", duration=30) for index in range(3)]
        mark_bulk_ultra_short(shorts, ultra_short_max_seconds=45, minimum_count=3)
        self.assertTrue(all("bulk_ultra_short" in item.noise_flags for item in shorts))

    def test_story_nomad_and_farm_tool_cannot_be_representative_context(self) -> None:
        story = make_video("story", "Nurse Makes a Surprise Return After Her Illness")
        story.description = "An unexpected gift after a hospital visit"
        base_flags = detect_base_noise(
            story,
            ["rural home seasonal chores"],
            ultra_short_max_seconds=45,
            minimum_query_overlap=0.1,
        )
        self.assertIn("plot_conflict", base_flags)

        nomad = make_video("nomad", "Shepherd Life of Iran: Nomadic Dishes and Fresh Bread")
        nomad.description = "Traditional butter making documentary"
        self.assertIn(
            "non_residential_context",
            detect_motif_context_noise(nomad, "rural-slow-living", ultra_short_max_seconds=45),
        )

        tool = make_video("tool", "Selective Harvesting With a Small Hand Sickle", duration=5)
        tool.description = "Farm tool demonstration in field rows"
        flags = detect_motif_context_noise(
            tool,
            "productive-family-garden",
            ultra_short_max_seconds=45,
        )
        self.assertTrue(
            {"garden_ultra_short", "farm_equipment_demo", "non_residential_context"}.issubset(flags)
        )


if __name__ == "__main__":
    unittest.main()
