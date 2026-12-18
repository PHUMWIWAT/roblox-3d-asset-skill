import ast
import re

ALLOWED_IMPORTS = {"sand3d", "math", "numpy"}
FORBIDDEN_CALLS = {
    "open", "exec", "eval", "compile", "__import__", "input", "breakpoint",
    "globals", "locals", "vars", "getattr", "setattr", "delattr",
}

_FENCE = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL)


def extract_code(reply: str) -> str:
    blocks = _FENCE.findall(reply)
    if len(blocks) > 1:
        raise ValueError(f"expected one code block, found {len(blocks)}")
    return (blocks[0] if blocks else reply).strip() + "\n"


def check_program(source: str) -> list[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [f"line {e.lineno}: syntax error: {e.msg}"]

    errors = []
    has_build = False
    imports_sand3d = False
    for node in ast.walk(tree):
        line = getattr(node, "lineno", "?")
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                imports_sand3d |= root == "sand3d"
                if root not in ALLOWED_IMPORTS:
                    errors.append(f"line {line}: import of {alias.name!r} is not allowed")
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            imports_sand3d |= root == "sand3d"
            if node.level or root not in ALLOWED_IMPORTS:
                errors.append(f"line {line}: import from {node.module!r} is not allowed")
        elif isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else None
            if name in FORBIDDEN_CALLS:
                errors.append(f"line {line}: call to {name}() is not allowed")
            if isinstance(node.func, ast.Attribute) and node.func.attr == "export":
                errors.append(f"line {line}: do not export in the program; `roblox-asset build` does")
        elif isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            errors.append(f"line {line}: dunder attribute {node.attr!r} is not allowed")
        elif isinstance(node, ast.Name) and node.id.startswith("__") and node.id != "__name__":
            errors.append(f"line {line}: dunder name {node.id!r} is not allowed")
        elif isinstance(node, ast.FunctionDef) and node.name == "build" and node in tree.body:
            has_build = True
            args = node.args
            positional_required = len(args.posonlyargs) + len(args.args) - len(args.defaults)
            if positional_required > 0 or None in args.kw_defaults:
                errors.append(f"line {line}: build() must be callable with no arguments")

    if not imports_sand3d:
        errors.append("the program must `import sand3d as s3d`")
    if not has_build:
        errors.append("the program must define a top-level build() that returns the root")
    return errors
