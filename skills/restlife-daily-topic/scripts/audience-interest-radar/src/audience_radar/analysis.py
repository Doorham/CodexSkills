from __future__ import annotations

import html
import math
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from statistics import median
from typing import Iterable

from .models import CommentRecord, VideoRecord


_DURATION_RE = re.compile(
    r"^P(?:(?P<days>\d+)D)?(?:T(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?)?$"
)
_TOKEN_RE = re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]+", re.IGNORECASE)
_TITLE_DROP_RE = re.compile(
    r"\b(?:official|full|video|episode|ep|part|pt|4k|8k|hd|shorts?|compilation|reupload)\b|"
    r"(?:官方|完整版|全集|第\s*\d+\s*[集期]|搬运|转载|合集)",
    re.IGNORECASE,
)
_STOP_WORDS = {
    "a", "an", "and", "are", "at", "be", "for", "from", "how", "in", "into",
    "is", "my", "of", "on", "our", "the", "this", "to", "tour", "we", "with",
}


NOISE_WEIGHTS = {
    "duplicate_title": 0.35,
    "possible_repost": 0.45,
    "ai_concept": 0.95,
    "plot_conflict": 0.9,
    "music_ambient": 0.8,
    "accidental_keyword": 0.7,
    "ultra_short": 0.15,
    "bulk_ultra_short": 0.85,
    "garden_ultra_short": 0.95,
    "farm_equipment_demo": 0.95,
    "non_residential_context": 0.9,
}

HARD_NOISE_FLAGS = {
    "duplicate_title",
    "possible_repost",
    "ai_concept",
    "plot_conflict",
    "music_ambient",
    "accidental_keyword",
    "bulk_ultra_short",
    "garden_ultra_short",
    "farm_equipment_demo",
    "non_residential_context",
}


_COMMENT_PATTERNS: list[tuple[str, tuple[str, ...]]] = [
    (
        "desire_own_or_live",
        (
            r"\bi (?:want|wish|would love|need) to (?:live|move|own|stay)\b",
            r"\bmy dream (?:home|place|life)\b",
            r"\bcould live here\b",
            r"\btake my money\b",
            r"想住", r"想搬", r"想拥有", r"梦中情房", r"我的梦想",
        ),
    ),
    (
        "desire_copy_lifestyle",
        (
            r"\bthis is the life\b", r"\bmy goal\b", r"\bone day i(?:'ll| will)\b",
            r"\bi want this (?:life|lifestyle)\b", r"\binspired me to (?:start|build|grow|make)\b",
            r"\bwant to do this\b", r"向往这种生活", r"也想这样生活", r"想照着做", r"我的目标",
        ),
    ),
    (
        "practical_learning",
        (
            r"\bhow (?:did|do|can|much|many)\b", r"\bwhat (?:soil|wood|material|tool|plant)\b",
            r"\bplans?\b", r"\btutorial\b", r"\bcost\b", r"\bwhere did you get\b",
            r"怎么做", r"教程", r"材料", r"花了多少钱", r"在哪里买", r"求尺寸",
        ),
    ),
    (
        "story_empathy",
        (
            r"\b(?:cried|crying|heartbreaking|so sorry|proud of your journey)\b",
            r"\byour story\b", r"剧情", r"看哭", r"心疼", r"替你高兴", r"一路走来",
        ),
    ),
    (
        "creator_affinity",
        (
            r"\blove your (?:channel|videos|content|family)\b", r"\bbeen watching (?:you|since)\b",
            r"\bmy favorite creator\b", r"每期都看", r"喜欢你们频道", r"一直关注", r"最喜欢的博主",
        ),
    ),
    (
        "aesthetic_only",
        (
            r"\b(?:beautiful|gorgeous|stunning|cozy|peaceful|lovely|aesthetic)\b",
            r"太美了", r"好漂亮", r"治愈", r"氛围感", r"看着舒服",
        ),
    ),
]


def parse_iso8601_duration(value: str) -> int:
    match = _DURATION_RE.match(value or "")
    if not match:
        raise ValueError(f"不支持的 ISO 8601 时长：{value}")
    parts = {key: int(number or 0) for key, number in match.groupdict().items()}
    return parts["days"] * 86400 + parts["hours"] * 3600 + parts["minutes"] * 60 + parts["seconds"]


def text_tokens(value: str) -> set[str]:
    clean = html.unescape(value or "").lower()
    return {token for token in _TOKEN_RE.findall(clean) if token not in _STOP_WORDS and len(token) > 1}


def title_fingerprint(title: str) -> str:
    clean = html.unescape(title or "").lower()
    clean = _TITLE_DROP_RE.sub(" ", clean)
    clean = re.sub(r"\b\d+\b", " ", clean)
    return " ".join(sorted(text_tokens(clean)))


def classify_comment(text: str) -> str:
    normalized = html.unescape(text or "").lower()
    for category, patterns in _COMMENT_PATTERNS:
        if any(re.search(pattern, normalized, re.IGNORECASE) for pattern in patterns):
            return category
    return "other"


def classify_comments(comments: Iterable[CommentRecord]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for comment in comments:
        comment.category = classify_comment(comment.text)
        counts[comment.category] += 1
    return counts


def detect_base_noise(
    video: VideoRecord,
    query_texts: Iterable[str],
    *,
    ultra_short_max_seconds: int,
    minimum_query_overlap: float,
) -> set[str]:
    value = f"{video.title}\n{video.description}".lower()
    flags: set[str] = set()

    if video.duration_seconds <= ultra_short_max_seconds:
        flags.add("ultra_short")

    if re.search(
        r"\b(?:ai[- ]generated|midjourney|stable diffusion|concept render|concept design|unreal engine|imagined home)\b|"
        r"(?:ai生成|人工智能生成|概念建造|概念设计|效果图|虚拟建造)",
        value,
        re.IGNORECASE,
    ):
        flags.add("ai_concept")

    if re.search(
        r"\b(?:wife|husband|neighbor|boss|millionaire|revenge|betrayal|shocking ending|movie recap|full movie|"
        r"surprise return|never expected|after (?:her|his|their) illness|after (?:her|his|their) surgery|"
        r"hospital visit|unexpected gift|dramatic reunion|rescued|abandoned|single mother|poor girl)\b|"
        r"(?:剧情|反转|复仇|背叛|总裁|电影解说|短剧|大结局|病后探望|病后回访|惊喜回归|意外礼物|重病|住院|被抛弃)",
        value,
        re.IGNORECASE,
    ):
        flags.add("plot_conflict")

    if re.search(
        r"\b(?:relaxing music|sleep music|lofi|ambient music|ambience|rain sounds?|nature sounds?|white noise|asmr)\b|"
        r"(?:纯音乐|助眠|白噪音|环境音|雨声|无人声音乐)",
        value,
        re.IGNORECASE,
    ):
        flags.add("music_ambient")

    if re.search(
        r"\b(?:reupload|re-upload|compilation|movie recap|stolen content)\b|(?:搬运|转载|合集|二次剪辑)",
        value,
        re.IGNORECASE,
    ):
        flags.add("possible_repost")

    content_tokens = text_tokens(value)
    best_overlap = 0.0
    for query in query_texts:
        query_tokens = text_tokens(query)
        if query_tokens:
            best_overlap = max(best_overlap, len(content_tokens & query_tokens) / len(query_tokens))
    domain_anchors = {
        "home", "house", "homestead", "garden", "cottage", "cabin", "farm", "rural",
        "offgrid", "off", "grid", "backyard", "courtyard", "生活", "住宅", "花园", "乡村", "建造",
    }
    if best_overlap < minimum_query_overlap and not (content_tokens & domain_anchors):
        flags.add("accidental_keyword")

    return flags


def detect_motif_context_noise(
    video: VideoRecord,
    motif_id: str,
    *,
    ultra_short_max_seconds: int,
) -> set[str]:
    """Apply strict, motif-specific context gates used for representative evidence."""
    value = html.unescape(f"{video.title}\n{video.description}").lower()
    flags: set[str] = set()

    if motif_id == "productive-family-garden":
        residential_garden = re.search(
            r"\b(?:home|family|backyard|kitchen garden|homestead|household|garden tour|vegetable garden|"
            r"food garden|orchard|raised beds?|allotment|courtyard|patio|feeds? (?:our|the|my) family|grow(?:ing)? food at home)\b|"
            r"(?:家庭花园|后院|菜园|庭院|自给|家庭菜地|家庭果园)",
            value,
            re.IGNORECASE,
        )
        farm_tool = re.search(
            r"\b(?:farm tools?|farm equipment|machinery|tractor|combine harvester|sickle|shears|harvest jig|"
            r"precision harvest|field rows?|crop cutting|stalk harvesting|veg prep)\b|"
            r"(?:农具|农业机械|收割机|镰刀|田间收割|农田作业|农机演示)",
            value,
            re.IGNORECASE,
        )
        if video.duration_seconds <= ultra_short_max_seconds:
            flags.add("garden_ultra_short")
        if farm_tool and not residential_garden:
            flags.add("farm_equipment_demo")
        if not residential_garden:
            flags.add("non_residential_context")

    elif motif_id == "rural-slow-living":
        residential = re.search(
            r"\b(?:home|house|cottage|homestead|household|family life|daily routine|day in (?:my|our|the) life|"
            r"simple living|country life|countryside life|rural life|farm living|village home|off[- ]grid home|garden)\b|"
            r"(?:乡村生活|乡间生活|农村生活|家中日常|家庭生活|小屋|住宅|家园)",
            value,
            re.IGNORECASE,
        )
        strong_residential = re.search(
            r"\b(?:home|house|cottage|homestead|household|family life|daily routine|day in (?:my|our|the) life|"
            r"village home|off[- ]grid home|garden)\b|(?:家中日常|家庭生活|小屋|住宅|家园)",
            value,
            re.IGNORECASE,
        )
        non_residential_activity = re.search(
            r"\b(?:nomad|nomadic|shepherd|tribal|survival camp|travel documentary|street food|"
            r"recipe|cooking|dishes?|bread|butter making|lasagna|harvesting only)\b|"
            r"(?:游牧|牧羊人|部落|旅行纪录|街头食物|单一菜谱|纯烹饪)",
            value,
            re.IGNORECASE,
        )
        if not residential or (non_residential_activity and not strong_residential):
            flags.add("non_residential_context")

    elif motif_id == "authentic-offgrid-home":
        if not re.search(
            r"\b(?:home|house|homestead|cabin|cottage|dwelling|property|shelter|self[- ]build|built by hand)\b|"
            r"(?:家园|住宅|房屋|小屋|亲手建造)",
            value,
            re.IGNORECASE,
        ):
            flags.add("non_residential_context")

    elif motif_id == "private-home-oasis":
        if not re.search(
            r"\b(?:home|house|backyard|courtyard|patio|residential|garden|terrace|balcony)\b|"
            r"(?:住宅|后院|庭院|露台|阳台|花园)",
            value,
            re.IGNORECASE,
        ):
            flags.add("non_residential_context")

    return flags


def mark_duplicate_titles(videos: list[VideoRecord], similarity_threshold: float) -> None:
    ordered = sorted(videos, key=lambda item: (item.view_count, item.comment_count), reverse=True)
    fingerprints: list[tuple[str, VideoRecord]] = []
    for video in ordered:
        fingerprint = title_fingerprint(video.title)
        if not fingerprint:
            continue
        duplicate: VideoRecord | None = None
        for prior_fingerprint, prior in fingerprints:
            if fingerprint == prior_fingerprint or SequenceMatcher(None, fingerprint, prior_fingerprint).ratio() >= similarity_threshold:
                duplicate = prior
                break
        if duplicate:
            video.noise_flags.add("duplicate_title")
            video.duplicate_of = duplicate.video_id
            if video.channel_id != duplicate.channel_id:
                video.noise_flags.add("possible_repost")
        else:
            fingerprints.append((fingerprint, video))


def mark_bulk_ultra_short(videos: list[VideoRecord], *, ultra_short_max_seconds: int, minimum_count: int) -> None:
    by_channel: defaultdict[str, list[VideoRecord]] = defaultdict(list)
    for video in videos:
        if video.duration_seconds <= ultra_short_max_seconds:
            by_channel[video.channel_id or video.channel_title].append(video)
    for channel_videos in by_channel.values():
        if len(channel_videos) >= minimum_count:
            for video in channel_videos:
                video.noise_flags.add("bulk_ultra_short")


def noise_penalty(videos: list[VideoRecord], motif_id: str | None = None) -> float:
    if not videos:
        return 1.0
    values = []
    for video in videos:
        flags = set(video.noise_flags)
        if motif_id:
            flags.update(video.motif_noise_flags.get(motif_id, set()))
        values.append(min(1.0, sum(NOISE_WEIGHTS.get(flag, 0.2) for flag in flags)))
    return min(1.0, sum(values) / len(values))


def clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    return max(minimum, min(maximum, value))


def normalized_view_velocity(value: float) -> float:
    return clamp(math.log10(1.0 + max(value, 0.0)) / 6.0)


def normalized_engagement_rate(value: float) -> float:
    return clamp(value / 0.08)


def normalized_desire_ratio(value: float) -> float:
    return clamp(value / 0.35)


def median_or_zero(values: Iterable[float]) -> float:
    materialized = list(values)
    return float(median(materialized)) if materialized else 0.0
