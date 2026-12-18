import json
import struct

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 24


def _pad(data: bytes, fill: bytes) -> bytes:
    return data + fill * (-len(data) % 4)


def make_glb(gltf: dict, binary: bytes = b"") -> bytes:
    json_chunk = _pad(json.dumps(gltf).encode("utf-8"), b" ")
    chunks = struct.pack("<II", len(json_chunk), 0x4E4F534A) + json_chunk
    if binary:
        bin_chunk = _pad(binary, b"\x00")
        chunks += struct.pack("<II", len(bin_chunk), 0x004E4942) + bin_chunk
    return struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks


def triangle_mesh_gltf(triangles: int, name: str = "part", image: dict | None = None) -> tuple[dict, bytes]:
    binary = PNG_BYTES if image is not None else b""
    gltf = {
        "asset": {"version": "2.0"},
        "accessors": [
            {"count": 3, "componentType": 5126, "type": "VEC3"},
            {"count": triangles * 3, "componentType": 5125, "type": "SCALAR"},
        ],
        "meshes": [{"name": name, "primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
    }
    if image is not None:
        gltf["buffers"] = [{"byteLength": len(binary)}]
        gltf["bufferViews"] = [{"buffer": 0, "byteOffset": 0, "byteLength": len(binary)}]
        gltf["images"] = [image]
    return gltf, binary
