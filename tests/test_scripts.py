"""Repo altyapı testleri - binary gerektirmez, her yerde çalışır."""
import json
import py_compile
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_versions():
    data = json.loads((ROOT / "versions.json").read_text())
    assert data["blender"]["version"] == "5.3.0"
    assert data["godot"]["tag"] == "4.7.2-stable"
    assert "linux_x64" in data["blender"]["files"]
    assert "linux_x64" in data["godot"]["files"]


def test_install_scripts_exist():
    for name in [
        "tools/install_blender.sh",
        "tools/install_godot.sh",
        "tools/install_all.sh",
        "tools/verify_install.sh",
        "tools/export_assets.sh",
        "tools/install_blender.ps1",
        "tools/install_godot.ps1",
    ]:
        assert (ROOT / name).exists(), f"eksik: {name}"


def test_blender_scripts_compile():
    for py in (ROOT / "blender" / "scripts").glob("*.py"):
        py_compile.compile(str(py), doraise=True)


def test_godot_project():
    text = (ROOT / "game" / "project.godot").read_text()
    assert 'config/name="Blengame"' in text
    assert 'run/main_scene="res://scenes/main.tscn"' in text
    assert "4.7" in text
    for gd in (ROOT / "game" / "scripts").glob("*.gd"):
        content = gd.read_text()
        assert "extends" in content, f"{gd.name} extends içermiyor"
    for tscn in (ROOT / "game" / "scenes").glob("*.tscn"):
        assert "[gd_scene" in tscn.read_text()


def test_shell_scripts_reference_versions():
    blender_sh = (ROOT / "tools" / "install_blender.sh").read_text()
    godot_sh = (ROOT / "tools" / "install_godot.sh").read_text()
    assert "5.3.0" in blender_sh
    assert "4.7.2" in godot_sh
    assert re.search(r"download\.blender\.org", blender_sh)
    assert re.search(r"github\.com/godotengine/godot/releases", godot_sh)
