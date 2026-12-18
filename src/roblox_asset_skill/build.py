import runpy
from pathlib import Path

from .validate import check_program


def build_glb(program: str | Path, output: str | Path, trace: bool = False, pbr: bool = False) -> Path:
    program, output = Path(program), Path(output)
    errors = check_program(program.read_text(encoding="utf-8"))
    if errors:
        raise ValueError("the program failed its check:\n" + "\n".join(errors))

    import sand3d as s3d

    s3d.empty_scene()
    namespace = runpy.run_path(str(program), run_name="sand3d_program")
    root = namespace["build"]()
    if pbr:
        from .pbr import texture_scene

        texture_scene()
    output.parent.mkdir(parents=True, exist_ok=True)
    s3d.export(root, str(output), trace=trace or None)
    return output
