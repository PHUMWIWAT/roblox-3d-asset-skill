import pytest

from roblox_asset_skill import PROMPTS_DIR
from roblox_asset_skill.validate import check_program, extract_code

GOOD = """
import math
import sand3d as s3d

def build(w=100):
    return s3d.box("block", w, w, w * math.sqrt(2))
"""


def test_good_program_passes():
    assert check_program(GOOD) == []


def test_bundled_example_passes():
    source = (PROMPTS_DIR / "examples" / "lantern.py").read_text(encoding="utf-8")
    assert check_program(source) == []


@pytest.mark.parametrize(
    "snippet, expected",
    [
        ("import os", "import of 'os'"),
        ("import bpy", "import of 'bpy'"),
        ("from subprocess import run", "import from 'subprocess'"),
        ("from . import x", "import from None"),
        ("open('x.txt', 'w')", "call to open()"),
        ("eval('1')", "call to eval()"),
        ("getattr(s3d, 'export')", "call to getattr()"),
        ("s3d.export(build(), 'x.glb')", "do not export"),
        ("x = ().__class__", "dunder attribute '__class__'"),
        ("x = __builtins__", "dunder name '__builtins__'"),
    ],
)
def test_forbidden_code(snippet, expected):
    errors = check_program(GOOD + "\n" + snippet + "\n")
    assert any(expected in e for e in errors), errors


def test_needs_build_and_sand3d():
    errors = check_program("import math\n")
    assert any("import sand3d" in e for e in errors)
    assert any("build()" in e for e in errors)


def test_nested_build_does_not_count():
    errors = check_program("import sand3d as s3d\ndef outer():\n    def build():\n        pass\n")
    assert any("top-level build()" in e for e in errors)


@pytest.mark.parametrize("signature", ["build(size)", "build(*, size)"])
def test_build_must_take_no_required_arguments(signature):
    errors = check_program(f"import sand3d as s3d\ndef {signature}:\n    pass\n")
    assert any("no arguments" in e for e in errors)


def test_syntax_error_is_reported():
    assert check_program("def build(:\n")[0].startswith("line 1: syntax error")


def test_extract_code_from_fence():
    reply = "Here it is:\n```python\nimport sand3d as s3d\n```\nDone."
    assert extract_code(reply) == "import sand3d as s3d\n"


def test_extract_code_without_fence():
    assert extract_code("import sand3d as s3d") == "import sand3d as s3d\n"


def test_extract_code_rejects_two_blocks():
    with pytest.raises(ValueError):
        extract_code("```python\na = 1\n```\n```python\nb = 2\n```")
