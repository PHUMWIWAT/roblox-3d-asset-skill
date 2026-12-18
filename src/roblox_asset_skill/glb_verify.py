import json
import struct
from dataclasses import dataclass, field
from pathlib import Path

from . import ROBLOX_MAX_TRIANGLES

GLB_MAGIC = b"glTF"
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942
IMAGE_SIGNATURES = {
    "image/png": b"\x89PNG\r\n\x1a\n",
    "image/jpeg": b"\xff\xd8\xff",
}
MODE_TRIANGLES, MODE_STRIP, MODE_FAN = 4, 5, 6


@dataclass
class GlbReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    triangles: dict[str, int] = field(default_factory=dict)
    image_count: int = 0

    @property
    def ok(self) -> bool:
        return not self.errors


def read_glb(data: bytes) -> tuple[dict, bytes]:
    if len(data) < 20:
        raise ValueError("file is too short to be a GLB")
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != GLB_MAGIC:
        raise ValueError("not a GLB file: magic bytes are not 'glTF'")
    if version != 2:
        raise ValueError(f"GLB version {version}; only version 2 is supported")
    if length != len(data):
        raise ValueError(f"header says {length} bytes, file has {len(data)}")

    gltf, binary, offset = None, b"", 12
    while offset < length:
        chunk_length, chunk_type = struct.unpack_from("<II", data, offset)
        body = data[offset + 8 : offset + 8 + chunk_length]
        if len(body) != chunk_length:
            raise ValueError("a chunk runs past the end of the file")
        if chunk_type == CHUNK_JSON and gltf is None:
            gltf = json.loads(body.decode("utf-8"))
        elif chunk_type == CHUNK_BIN and not binary:
            binary = body
        offset += 8 + chunk_length
    if gltf is None:
        raise ValueError("the first chunk is not JSON")
    return gltf, binary


def _primitive_triangles(gltf: dict, primitive: dict) -> int:
    accessors = gltf.get("accessors", [])
    if "indices" in primitive:
        count = accessors[primitive["indices"]]["count"]
    else:
        count = accessors[primitive["attributes"]["POSITION"]]["count"]
    mode = primitive.get("mode", MODE_TRIANGLES)
    if mode == MODE_TRIANGLES:
        return count // 3
    if mode in (MODE_STRIP, MODE_FAN):
        return max(count - 2, 0)
    return 0


def _check_images(gltf: dict, binary: bytes, report: GlbReport) -> None:
    views = gltf.get("bufferViews", [])
    for index, image in enumerate(gltf.get("images", [])):
        label = image.get("name") or f"image {index}"
        uri = image.get("uri")
        if uri is not None and not uri.startswith("data:"):
            report.errors.append(f"{label}: external texture {uri!r}; embed it in the GLB")
            continue
        if uri is not None:
            report.warnings.append(f"{label}: stored as a data URI; a bufferView is smaller")
            continue
        mime = image.get("mimeType")
        if mime not in IMAGE_SIGNATURES:
            report.errors.append(f"{label}: mimeType {mime!r}; Roblox reads image/png or image/jpeg")
            continue
        view = views[image["bufferView"]]
        if view.get("buffer", 0) != 0:
            report.errors.append(f"{label}: points at an external buffer")
            continue
        start = view.get("byteOffset", 0)
        head = binary[start : start + 8]
        if not head.startswith(IMAGE_SIGNATURES[mime]):
            report.errors.append(f"{label}: bytes do not match its mimeType {mime}")


def verify_glb(path: str | Path, max_triangles: int = ROBLOX_MAX_TRIANGLES) -> GlbReport:
    report = GlbReport()
    try:
        gltf, binary = read_glb(Path(path).read_bytes())
    except (ValueError, json.JSONDecodeError, struct.error) as e:
        report.errors.append(str(e))
        return report

    for index, buffer in enumerate(gltf.get("buffers", [])):
        if "uri" in buffer:
            report.errors.append(f"buffer {index}: external file {buffer['uri']!r}")

    report.image_count = len(gltf.get("images", []))
    _check_images(gltf, binary, report)

    for index, mesh in enumerate(gltf.get("meshes", [])):
        name = mesh.get("name") or f"mesh {index}"
        for p_index, primitive in enumerate(mesh.get("primitives", [])):
            label = name if len(mesh["primitives"]) == 1 else f"{name}[{p_index}]"
            triangles = _primitive_triangles(gltf, primitive)
            report.triangles[label] = triangles
            if triangles > max_triangles:
                report.errors.append(
                    f"{label}: {triangles} triangles, over the {max_triangles} limit per MeshPart"
                )

    if not report.triangles:
        report.errors.append("the file has no meshes")
    return report
