import json

import pytest

from engine.prompts import motionvideo_catalog as catalog


@pytest.fixture
def source(tmp_path, monkeypatch):
    videos = tmp_path / "videos.json"
    monkeypatch.setattr(catalog, "VIDEOS_JSON", str(videos))
    monkeypatch.setattr(catalog, "PROMPTS_DIR", str(tmp_path))
    monkeypatch.setattr(catalog, "MASTER_INDEX_JSON", str(tmp_path / "index.json"))
    return videos


def test_build_search_and_reload(source, tmp_path):
    (tmp_path / "second.md").write_text("Example")
    source.write_text(
        json.dumps(
            [
                {"id": "first", "title": "Orchard"},
                {"slug": "second", "title": "Orchard", "prompt": "Dawn"},
                {"slug": "second", "title": "Duplicate"},
                {"title": "No identifier"},
            ]
        )
    )
    entries = catalog.load_master_index()
    assert len(entries) == 2
    assert catalog.search_catalog(entries, prompt_id="FIRST")[0]["prompt_file"] is None
    best = catalog.search_catalog(entries, query="ORCHARD dawn", limit=1)
    assert [row["prompt_file"] for row in best] == ["second.md"]
    assert catalog.search_catalog(entries, query="nonexistent") == []

    source.unlink()
    assert catalog.load_master_index() == entries


def test_missing_invalid_and_empty_source(source):
    with pytest.raises(FileNotFoundError):
        catalog.load_master_index()
    source.write_text("{")
    with pytest.raises(json.JSONDecodeError):
        catalog.load_master_index()
    source.write_text("[]")
    assert catalog.load_master_index() == []
