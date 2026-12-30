"""Unit tests for the asset selector using synthetic catalogs."""

import importlib.util
import json
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "engine" / "assets" / "asset_selector.py"
spec = importlib.util.spec_from_file_location("asset_selector", MODULE_PATH)
assert spec is not None and spec.loader is not None
asset_selector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(asset_selector)


def asset(name, category, path=None):
    relative_path = path or f"{category}/{name}.png"
    return {
        "category": category,
        "relative_path": relative_path,
        "absolute_path": f"/synthetic/{relative_path}",
    }


def write_catalog(path, assets):
    path.write_text(json.dumps({"assets": assets}), encoding="utf-8")


def make_selector(tmp_path, monkeypatch, assets=None, catalog_contents=None):
    catalog = tmp_path / "catalog.json"
    if catalog_contents is None:
        write_catalog(catalog, assets or [])
    else:
        catalog.write_text(catalog_contents, encoding="utf-8")
    monkeypatch.setattr(asset_selector, "VAULT_INDEX_PATH", catalog)
    monkeypatch.setattr(asset_selector, "SFX_MANIFEST_PATH", tmp_path / "missing-sfx.json")
    monkeypatch.setattr(asset_selector, "STUDIO_HISTORY_PATH", tmp_path / "missing-history.json")
    monkeypatch.setattr(asset_selector, "VECTORS_DIR", tmp_path / "missing-vectors")

    def prepared(path, mode="auto"):
        return Path(path)

    monkeypatch.setattr(asset_selector, "prepare_web_asset", prepared)
    return asset_selector.AssetSelector()


def test_filter_candidates_matches_category_and_path_keyword(tmp_path, monkeypatch):
    selector = make_selector(tmp_path, monkeypatch, [
        asset("glitch-a", "overlay_video", "overlays/glitch-a.mp4"),
        asset("burn-a", "overlay_video", "overlays/burn-a.mp4"),
        asset("glitch-b", "textures", "textures/glitch-b.png"),
    ])

    matches = selector._filter_candidates("overlay_video", path_keyword="glitch")

    assert [item["relative_path"] for item in matches] == ["overlays/glitch-a.mp4"]


def test_selection_does_not_repeat_until_alternatives_run_out(tmp_path, monkeypatch):
    paths = ["cutouts/silhouette-a.png", "cutouts/silhouette-b.png"]
    selector = make_selector(
        tmp_path, monkeypatch,
        [asset("silhouette-a", "cutouts", paths[0]), asset("silhouette-b", "cutouts", paths[1])],
    )

    selected = [selector.select_silhouette_cutout() for _ in range(3)]

    assert set(selected[:2]) == {f"/synthetic/{path}" for path in paths}
    assert selected[2] is None


def test_empty_category_returns_none(tmp_path, monkeypatch):
    selector = make_selector(tmp_path, monkeypatch, [asset("other", "textures")])

    assert selector.select_silhouette_cutout() is None


def test_missing_catalog_loads_empty_asset_list(tmp_path, monkeypatch):
    make_selector(tmp_path, monkeypatch)
    monkeypatch.setattr(asset_selector, "VAULT_INDEX_PATH", tmp_path / "does-not-exist.json")

    assert asset_selector.AssetSelector().vault_assets == []


def test_empty_or_invalid_catalog_loads_empty_asset_list(tmp_path, monkeypatch):
    catalog = tmp_path / "catalog.json"
    monkeypatch.setattr(asset_selector, "VAULT_INDEX_PATH", catalog)
    catalog.write_text('{"assets": []}', encoding="utf-8")
    assert asset_selector.AssetSelector().vault_assets == []

    catalog.write_text("not json", encoding="utf-8")
    assert asset_selector.AssetSelector().vault_assets == []


def test_selection_avoids_recent_history_while_alternatives_exist(tmp_path, monkeypatch):
    paths = ["cutouts/silhouette-a.png", "cutouts/silhouette-b.png"]
    selector = make_selector(
        tmp_path, monkeypatch,
        [asset("silhouette-a", "cutouts", paths[0]), asset("silhouette-b", "cutouts", paths[1])],
    )
    selector.recent_history_assets = {paths[0]}
    monkeypatch.setattr(asset_selector.random, "choice", lambda items: items[0])

    assert selector.select_silhouette_cutout() == f"/synthetic/{paths[1]}"
    assert selector.select_silhouette_cutout() == f"/synthetic/{paths[0]}"
