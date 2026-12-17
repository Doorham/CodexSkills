from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .models import QuerySpec


class ConfigError(ValueError):
    pass


_FORBIDDEN_SECRET_FIELDS = {
    "api_key",
    "apikey",
    "youtube_api_key",
    "token",
    "access_token",
    "secret",
    "password",
}

_GOOGLE_CREDENTIAL_RE = re.compile(r"AIza[0-9A-Za-z_-]{20,}|ya29\.[0-9A-Za-z_-]+")
_KEY_BEARING_URL_RE = re.compile(r"https?://[^\s]*[?&]key=[^\s]+", re.IGNORECASE)
_KEY_ASSIGNMENT_RE = re.compile(r"\bkey=[^&\s]+", re.IGNORECASE)


def redact_sensitive_text(value: object, secrets: tuple[str, ...] = ()) -> str:
    """Remove explicit secrets and key-bearing URL parameters from diagnostics."""
    text = str(value)
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[REDACTED]")
    text = _GOOGLE_CREDENTIAL_RE.sub("[REDACTED]", text)
    text = _KEY_BEARING_URL_RE.sub("[REDACTED_URL]", text)
    return _KEY_ASSIGNMENT_RE.sub("[REDACTED_KEY]", text)


def _find_secret_fields(value: Any, path: str = "$", found: list[str] | None = None) -> list[str]:
    found = found if found is not None else []
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_")
            if normalized in _FORBIDDEN_SECRET_FIELDS:
                found.append(f"{path}.{key}")
            _find_secret_fields(child, f"{path}.{key}", found)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _find_secret_fields(child, f"{path}[{index}]", found)
    return found


def load_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as handle:
        config = json.load(handle)
    validate_config(config)
    return config


def validate_config(config: dict[str, Any]) -> None:
    forbidden = _find_secret_fields(config)
    if forbidden:
        raise ConfigError(
            "配置中禁止出现密钥字段；仅可通过环境变量或安全输入提供。位置："
            + ", ".join(forbidden)
        )

    if config.get("schema_version") != "0.1":
        raise ConfigError("schema_version 必须为 0.1")

    market = config.get("market", {})
    if not market.get("region_code") or not market.get("language"):
        raise ConfigError("market.region_code 与 market.language 必填")

    collection = config.get("collection", {})
    query_count = len(config.get("queries", []))
    minimum = int(collection.get("min_query_count", 20))
    maximum = int(collection.get("max_query_count", 30))
    if minimum != 20 or maximum != 30:
        raise ConfigError("v0.1 固定要求 min_query_count=20、max_query_count=30")
    if not minimum <= query_count <= maximum:
        raise ConfigError(f"查询模板必须为 20–30 组，当前为 {query_count} 组")

    query_ids: set[str] = set()
    motif_labels: dict[str, str] = {}
    for index, item in enumerate(config["queries"]):
        required = ("id", "query", "motif_id", "motif_label")
        missing = [field for field in required if not str(item.get(field, "")).strip()]
        if missing:
            raise ConfigError(f"queries[{index}] 缺少字段：{', '.join(missing)}")
        if item["id"] in query_ids:
            raise ConfigError(f"重复查询 id：{item['id']}")
        query_ids.add(item["id"])
        prior = motif_labels.setdefault(item["motif_id"], item["motif_label"])
        if prior != item["motif_label"]:
            raise ConfigError(f"母题 {item['motif_id']} 的标签不一致")

    thresholds = config.get("thresholds", {})
    short_max = int(thresholds.get("short_max_seconds", 180))
    ultra_short_max = int(thresholds.get("ultra_short_max_seconds", 45))
    if not 0 < ultra_short_max <= short_max:
        raise ConfigError("时长阈值必须满足 0 < ultra_short_max_seconds <= short_max_seconds")

    weights = config.get("scoring", {}).get("weights", {})
    expected = {
        "view_velocity",
        "engagement_rate",
        "desire_comment_ratio",
        "cross_query_support",
        "recency",
    }
    if set(weights) != expected:
        raise ConfigError("scoring.weights 必须且只能包含五个规定评分维度")
    if abs(sum(float(value) for value in weights.values()) - 1.0) > 1e-6:
        raise ConfigError("scoring.weights 权重之和必须为 1")
    scoring = config.get("scoring", {})
    if int(scoring.get("minimum_multi_query_support_videos", 0)) < 1:
        raise ConfigError("minimum_multi_query_support_videos 必须至少为 1")
    if int(scoring.get("minimum_desire_comments", 0)) < 1:
        raise ConfigError("minimum_desire_comments 必须至少为 1")


def query_specs(config: dict[str, Any]) -> list[QuerySpec]:
    return [
        QuerySpec(
            query_id=item["id"],
            text=item["query"],
            motif_id=item["motif_id"],
            motif_label=item["motif_label"],
        )
        for item in config["queries"]
    ]


def assert_no_secret_material(value: Any, key_value: str | None = None) -> None:
    """Fail closed before writing a snapshot if a key-like field/value leaked in."""
    forbidden = _find_secret_fields(value)
    if forbidden:
        raise ConfigError("输出对象包含禁止的密钥字段：" + ", ".join(forbidden))
    if key_value:
        serialized = json.dumps(value, ensure_ascii=False)
        if key_value in serialized:
            raise ConfigError("输出对象意外包含 API 密钥值，已阻止写入")
