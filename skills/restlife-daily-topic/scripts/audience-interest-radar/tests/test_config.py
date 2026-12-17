from __future__ import annotations

import copy
import unittest

from audience_radar.config import ConfigError, assert_no_secret_material, validate_config

from helpers import load_example_config


class ConfigTests(unittest.TestCase):
    def test_example_config_is_valid_and_has_24_queries(self) -> None:
        config = load_example_config()
        validate_config(config)
        self.assertEqual(len(config["queries"]), 24)

    def test_embedded_api_key_field_is_rejected(self) -> None:
        config = load_example_config()
        config["api_key"] = "fake-key-must-never-be-stored"
        with self.assertRaises(ConfigError):
            validate_config(config)

    def test_query_count_outside_v01_contract_is_rejected(self) -> None:
        config = load_example_config()
        config["queries"] = config["queries"][:19]
        with self.assertRaises(ConfigError):
            validate_config(config)

    def test_secret_value_in_snapshot_is_rejected(self) -> None:
        snapshot = {"safe": "prefix-fake-secret-value-suffix"}
        with self.assertRaises(ConfigError):
            assert_no_secret_material(snapshot, "fake-secret-value")

    def test_key_environment_variable_name_is_not_a_secret_value(self) -> None:
        config = copy.deepcopy(load_example_config())
        config["runtime"] = {"key_env_var": "YOUTUBE_API_KEY"}
        validate_config(config)

    def test_candidate_evidence_minimums_cannot_be_disabled(self) -> None:
        config = load_example_config()
        config["scoring"]["minimum_desire_comments"] = 0
        with self.assertRaises(ConfigError):
            validate_config(config)

        config = load_example_config()
        config["scoring"]["minimum_multi_query_support_videos"] = 0
        with self.assertRaises(ConfigError):
            validate_config(config)


if __name__ == "__main__":
    unittest.main()
