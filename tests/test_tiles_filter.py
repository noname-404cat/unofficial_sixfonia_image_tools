from datetime import date

import pandas as pd

import tiles


def test_recent_cutoff_counts_from_run_month_end():
    run = date(2026, 12, 3)
    assert tiles.recent_cutoff(run, 1) == date(2026, 11, 30)
    assert tiles.recent_cutoff(run, 2) == date(2026, 10, 31)
    assert tiles.recent_cutoff(run, 3) == date(2026, 9, 30)
    assert tiles.recent_cutoff(run, 6) == date(2026, 6, 30)


def test_recent_cutoff_handles_short_months_and_year_boundary():
    assert tiles.recent_cutoff(date(2026, 3, 31), 1) == date(2026, 2, 28)
    assert tiles.recent_cutoff(date(2028, 3, 1), 1) == date(2028, 2, 29)
    assert tiles.recent_cutoff(date(2027, 1, 15), 2) == date(2026, 11, 30)


def _history(*video_ids):
    return pd.DataFrame({"video_id": list(video_ids)})


META = {
    "old": {"publishedAt": "2026-10-31T14:59:59Z", "isShort": False},  # JST 10/31 23:59
    "new": {"publishedAt": "2026-10-31T15:00:00Z", "isShort": False},  # JST 11/1 00:00
    "short": {"publishedAt": "2025-01-01T00:00:00Z", "isShort": True},
}


def test_filter_judges_publish_date_in_jst():
    df = _history("old", "new")
    out = tiles.filter_by_video_meta(df, META, cutoff=date(2026, 10, 31))
    assert out["video_id"].tolist() == ["old"]


def test_filter_keeps_videos_missing_from_master():
    df = _history("other_channel", "new", "short")
    out = tiles.filter_by_video_meta(df, META, cutoff=date(2026, 10, 31), exclude_shorts=True)
    assert out["video_id"].tolist() == ["other_channel"]


def test_filter_shorts_only():
    df = _history("old", "new", "short", "unknown")
    out = tiles.filter_by_video_meta(df, META, exclude_shorts=True)
    assert out["video_id"].tolist() == ["old", "new", "unknown"]


def test_filter_without_conditions_returns_all():
    df = _history("old", "new", "short")
    out = tiles.filter_by_video_meta(df, META)
    assert out["video_id"].tolist() == ["old", "new", "short"]
