import pytest

from roblox_asset_skill import PROMPTS_DIR
from roblox_asset_skill.build import build_glb
from roblox_asset_skill.glb_verify import verify_glb


def test_build_refuses_a_bad_program(tmp_path):
    program = tmp_path / "bad.py"
    program.write_text("import os\n", encoding="utf-8")
    with pytest.raises(ValueError, match="failed its check"):
        build_glb(program, tmp_path / "bad.glb")


def test_lantern_builds_and_verifies(tmp_path):
    pytest.importorskip("sand3d", reason="needs sand3d on Python 3.11 or 3.13")
    out = build_glb(PROMPTS_DIR / "examples" / "lantern.py", tmp_path / "lantern.glb")
    report = verify_glb(out, max_triangles=5000)
    assert report.ok, report.errors
    assert {"base", "glass", "flame", "cap", "handle"} <= {name.split("[")[0] for name in report.triangles}
