import urllib.request
from pathlib import Path

from . import PROMPTS_DIR
from .task import AssetTask

SAND3D_VERSION = "v1.7.0"
SAND3D_DOCS = {
    "sand3d_api.md": "docs/api.md",
    "sand3d_guidelines.md": "docs/guidelines.md",
}
VENDOR_DIR = PROMPTS_DIR / "vendor"


def fetch_docs(version: str = SAND3D_VERSION, dest: Path = VENDOR_DIR) -> list[Path]:
    dest.mkdir(parents=True, exist_ok=True)
    written = []
    for local_name, repo_path in SAND3D_DOCS.items():
        url = f"https://raw.githubusercontent.com/Sandflow-ai/sand3d/{version}/{repo_path}"
        with urllib.request.urlopen(url, timeout=30) as response:
            text = response.read().decode("utf-8")
        target = dest / local_name
        target.write_text(text, encoding="utf-8")
        written.append(target)
    (dest / "VERSION").write_text(version + "\n", encoding="utf-8")
    return written


def _read_vendor(name: str, vendor_dir: Path) -> str:
    path = vendor_dir / name
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing: run `roblox-asset fetch-docs` first")
    return path.read_text(encoding="utf-8")


def system_prompt(vendor_dir: Path = VENDOR_DIR) -> str:
    example = (PROMPTS_DIR / "examples" / "lantern.py").read_text(encoding="utf-8")
    return "\n\n".join([
        (PROMPTS_DIR / "system.md").read_text(encoding="utf-8").strip(),
        "# sand3d API reference\n\n" + _read_vendor("sand3d_api.md", vendor_dir),
        "# sand3d assembly guidelines\n\n" + _read_vendor("sand3d_guidelines.md", vendor_dir),
        "# Example: a lantern\n\n```python\n" + example.strip() + "\n```",
    ])


def task_prompt(task: AssetTask) -> str:
    template = (PROMPTS_DIR / "task.md").read_text(encoding="utf-8")
    return template.format(
        name=task.name,
        description=task.description,
        size_studs=" x ".join(f"{s:g}" for s in task.size_studs),
        size_mm=" x ".join(str(s) for s in task.size_mm),
        parts=", ".join(task.parts) or "decide from the description",
        moving=", ".join(task.moving) or "none",
        materials=", ".join(task.materials) or "decide from the description",
        style=task.style or "none given",
        max_triangles=task.max_triangles,
    )
