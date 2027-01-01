import json

from engine.assets import index_brand_icons as icons


def isolate_paths(tmp_path, monkeypatch):
    for kind in ("BRAND_ICONS", "PLATES", "TEXTURES"):
        monkeypatch.setattr(icons, kind + "_SRC", tmp_path / "source" / kind)
        monkeypatch.setattr(icons, kind + "_DST", tmp_path / "public" / kind)
    monkeypatch.setattr(icons, "INDEX_OUT", tmp_path / "index.json")


def test_missing_and_empty_sources_write_an_empty_index(tmp_path, monkeypatch):
    isolate_paths(tmp_path, monkeypatch)
    missing = icons.index_all()
    assert missing["brands"] == missing["by_key"] == {}
    assert missing["plates_synced"] == missing["textures_synced"] == 0
    icons.BRAND_ICONS_SRC.mkdir(parents=True)
    assert icons.index_all() == missing
    assert json.loads(icons.INDEX_OUT.read_text()) == missing


def test_groups_variants_and_syncs_supported_files(tmp_path, monkeypatch):
    isolate_paths(tmp_path, monkeypatch)
    for source in (icons.BRAND_ICONS_SRC, icons.PLATES_SRC, icons.TEXTURES_SRC):
        source.mkdir(parents=True)
        (source / "ignore.txt").write_text("ignored")
    (icons.BRAND_ICONS_SRC / "folder.svg").mkdir()
    (icons.BRAND_ICONS_SRC / "Blue Bird Icon.SVG").write_text("<svg/>")
    (icons.BRAND_ICONS_SRC / "Blue Bird Wordmark Dark.svg").write_text("<svg/>")
    (icons.PLATES_SRC / "plate.png").write_bytes(b"plate")
    (icons.TEXTURES_SRC / "texture.webp").write_bytes(b"texture")

    result = icons.index_all()
    assert result["total_brands"] == 1
    brand = result["brands"]["blue_bird"]
    assert brand["icon"] == "brand_icons/blue_bird_icon.svg"
    assert brand["wordmark_dark"] == "brand_icons/blue_bird_wordmark_dark.svg"
    assert result["by_key"]["blue_bird"] == brand["icon"]
    assert (icons.BRAND_ICONS_DST / "blue_bird_icon.svg").read_text() == "<svg/>"
    assert result["plates_synced"] == result["textures_synced"] == 1
    assert (icons.PLATES_DST / "plate.png").read_bytes() == b"plate"
    assert (icons.TEXTURES_DST / "texture.webp").read_bytes() == b"texture"
    assert json.loads(icons.INDEX_OUT.read_text()) == result
