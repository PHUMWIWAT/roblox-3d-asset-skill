import argparse
import sys
from pathlib import Path

from . import REPO_ROOT


def _fetch_docs(args) -> int:
    from .prompts import fetch_docs

    for path in fetch_docs(args.version):
        print(f"wrote {path}")
    return 0


def _prompt(args) -> int:
    from .prompts import system_prompt, task_prompt
    from .task import AssetTask

    task = AssetTask.load(args.task)
    print(system_prompt() if args.part == "system" else task_prompt(task))
    return 0


def _generate(args) -> int:
    from .adapters import generate, get_adapter
    from .task import AssetTask

    task = AssetTask.load(args.task)
    result = generate(task, get_adapter(args.agent))
    out = Path(args.output or REPO_ROOT / "programs" / f"{task.name}.py")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(result.code, encoding="utf-8")
    print(f"wrote {out}")
    for error in result.errors:
        print(f"  error: {error}")
    return 1 if result.errors else 0


def _check(args) -> int:
    from .validate import check_program

    errors = check_program(Path(args.program).read_text(encoding="utf-8"))
    for error in errors:
        print(f"error: {error}")
    if not errors:
        print("ok")
    return 1 if errors else 0


def _build(args) -> int:
    from .build import build_glb

    print(f"wrote {build_glb(args.program, args.output, trace=args.trace, pbr=args.pbr)}")
    return 0


def _verify(args) -> int:
    from .glb_verify import verify_glb

    report = verify_glb(args.glb, max_triangles=args.max_triangles)
    for label, count in report.triangles.items():
        print(f"{count:>7} triangles  {label}")
    print(f"{report.image_count} embedded image(s)")
    for warning in report.warnings:
        print(f"warning: {warning}")
    for error in report.errors:
        print(f"error: {error}")
    print("ok" if report.ok else "failed")
    return 0 if report.ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="roblox-asset")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("fetch-docs", help="download the sand3d API reference into prompts/vendor")
    p.add_argument("--version", default="v1.7.0")
    p.set_defaults(func=_fetch_docs)

    p = sub.add_parser("prompt", help="print the prompt, to paste into any chat agent")
    p.add_argument("task")
    p.add_argument("--part", choices=["system", "task"], default="task")
    p.set_defaults(func=_prompt)

    p = sub.add_parser("generate", help="ask a model for the sand3d program")
    p.add_argument("task")
    p.add_argument("--agent", default="claude", help="claude, openai, xai or generic")
    p.add_argument("-o", "--output")
    p.set_defaults(func=_generate)

    p = sub.add_parser("check", help="check a program before running it")
    p.add_argument("program")
    p.set_defaults(func=_check)

    p = sub.add_parser("build", help="run a program and export a GLB")
    p.add_argument("program")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--trace", action="store_true", help="also write <stem>.trace.json")
    p.add_argument("--pbr", action="store_true", help="add generated colour, roughness and normal maps")
    p.set_defaults(func=_build)

    p = sub.add_parser("verify", help="check a GLB against Roblox import limits")
    p.add_argument("glb")
    p.add_argument("--max-triangles", type=int, default=20_000)
    p.set_defaults(func=_verify)

    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
