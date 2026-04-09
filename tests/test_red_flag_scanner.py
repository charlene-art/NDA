from pathlib import Path

from app.red_flag_scanner import load_rules, scan_for_red_flags


def test_load_rules_reads_yaml_config() -> None:
    rules = load_rules(Path("config/red_flags.yaml"))
    assert len(rules) >= 1
    assert rules[0].rule_id


def test_scan_detects_matching_red_flags() -> None:
    rules = load_rules(Path("config/red_flags.yaml"))
    text = """
    This Non-Disclosure Agreement includes injunctive relief and states
    obligations continue in perpetuity.
    """

    matches = scan_for_red_flags(text, rules)

    matched_ids = {m.rule_id for m in matches}
    assert "injunctive_relief_one_sided" in matched_ids
    assert "perpetual_term" in matched_ids


def test_scan_returns_empty_for_benign_text() -> None:
    rules = load_rules(Path("config/red_flags.yaml"))
    text = """
    Confidential information must be protected for 2 years, with standard carve-outs
    for independently developed information.
    """

    matches = scan_for_red_flags(text, rules)
    assert matches == []
