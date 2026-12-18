import pytest

from roblox_asset_skill import REPO_ROOT
from roblox_asset_skill.adapters import generate
from roblox_asset_skill.prompts import system_prompt, task_prompt
from roblox_asset_skill.task import AssetTask

EXAMPLE_TASK = REPO_ROOT / "tasks" / "example_lantern.toml"


@pytest.fixture
def vendor_dir(tmp_path):
    (tmp_path / "sand3d_api.md").write_text("API REFERENCE TEXT", encoding="utf-8")
    (tmp_path / "sand3d_guidelines.md").write_text("GUIDELINES TEXT", encoding="utf-8")
    return tmp_path


def test_example_task_loads():
    task = AssetTask.load(EXAMPLE_TASK)
    assert task.name == "lantern"
    assert task.size_mm == (420, 420, 924)


@pytest.mark.parametrize(
    "field, value",
    [("name", "Lantern Two"), ("size_studs", [1, 2]), ("size_studs", [1, 0, 2]), ("max_triangles", 20_001)],
)
def test_bad_task_is_rejected(field, value):
    fields = {"name": "crate", "description": "a crate", "size_studs": [2, 2, 2], field: value}
    with pytest.raises(ValueError):
        AssetTask(**fields)


def test_task_prompt_has_every_field():
    prompt = task_prompt(AssetTask.load(EXAMPLE_TASK))
    for text in ["lantern", "1.5 x 1.5 x 3.3 studs", "420 x 420 x 924 mm", "ring handle", "5000"]:
        assert text in prompt


def test_task_prompt_fills_empty_lists():
    prompt = task_prompt(AssetTask(name="crate", description="a crate", size_studs=(2, 2, 2)))
    assert "Moving parts: none" in prompt
    assert "{" not in prompt


def test_system_prompt_includes_vendor_docs_and_example(vendor_dir):
    prompt = system_prompt(vendor_dir)
    assert "API REFERENCE TEXT" in prompt
    assert "GUIDELINES TEXT" in prompt
    assert "def build(" in prompt


def test_system_prompt_without_docs_says_how_to_fix(tmp_path):
    with pytest.raises(FileNotFoundError, match="fetch-docs"):
        system_prompt(tmp_path)


class FakeAdapter:
    def __init__(self, reply):
        self.reply = reply
        self.calls = []

    def complete(self, system, user):
        self.calls.append((system, user))
        return self.reply


def test_generate_extracts_and_checks(monkeypatch, vendor_dir):
    monkeypatch.setattr("roblox_asset_skill.adapters.system_prompt", lambda: system_prompt(vendor_dir))
    adapter = FakeAdapter("```python\nimport os\nimport sand3d as s3d\ndef build():\n    pass\n```")
    result = generate(AssetTask.load(EXAMPLE_TASK), adapter)
    assert result.code.startswith("import os")
    assert result.errors == ["line 1: import of 'os' is not allowed"]
    assert "lantern" in adapter.calls[0][1]
