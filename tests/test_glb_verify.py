import pytest
from glb_factory import make_glb, triangle_mesh_gltf

from roblox_asset_skill.glb_verify import verify_glb


@pytest.fixture
def write_glb(tmp_path):
    def write(gltf, binary=b""):
        path = tmp_path / "model.glb"
        path.write_bytes(make_glb(gltf, binary))
        return path

    return write


def test_embedded_png_passes(write_glb):
    path = write_glb(*triangle_mesh_gltf(100, image={"bufferView": 0, "mimeType": "image/png"}))
    report = verify_glb(path)
    assert report.ok, report.errors
    assert report.triangles == {"part": 100}
    assert report.image_count == 1


def test_external_texture_fails(write_glb):
    path = write_glb(*triangle_mesh_gltf(100, image={"uri": "textures/diffuse.png"}))
    report = verify_glb(path)
    assert not report.ok
    assert "external texture 'textures/diffuse.png'" in report.errors[0]


def test_data_uri_is_a_warning(write_glb):
    path = write_glb(*triangle_mesh_gltf(10, image={"uri": "data:image/png;base64,AAAA"}))
    report = verify_glb(path)
    assert report.ok
    assert len(report.warnings) == 1


def test_wrong_mime_type_fails(write_glb):
    path = write_glb(*triangle_mesh_gltf(10, image={"bufferView": 0, "mimeType": "image/webp"}))
    assert "image/webp" in verify_glb(path).errors[0]


def test_bytes_must_match_mime_type(write_glb):
    path = write_glb(*triangle_mesh_gltf(10, image={"bufferView": 0, "mimeType": "image/jpeg"}))
    assert "do not match" in verify_glb(path).errors[0]


def test_triangle_limit_is_per_mesh(write_glb):
    assert verify_glb(write_glb(*triangle_mesh_gltf(20_000))).ok
    report = verify_glb(write_glb(*triangle_mesh_gltf(20_001, name="hull")))
    assert report.errors == ["hull: 20001 triangles, over the 20000 limit per MeshPart"]


def test_custom_budget(write_glb):
    assert not verify_glb(write_glb(*triangle_mesh_gltf(600)), max_triangles=500).ok


def test_external_buffer_fails(write_glb):
    gltf, _ = triangle_mesh_gltf(10)
    gltf["buffers"] = [{"uri": "model.bin", "byteLength": 4}]
    assert "external file 'model.bin'" in verify_glb(write_glb(gltf)).errors[0]


def test_not_a_glb(tmp_path):
    path = tmp_path / "model.glb"
    path.write_bytes(b"PK\x03\x04" + b"\x00" * 40)
    assert "not a GLB" in verify_glb(path).errors[0]


def test_truncated_file(tmp_path, write_glb):
    data = write_glb(*triangle_mesh_gltf(10)).read_bytes()
    path = tmp_path / "cut.glb"
    path.write_bytes(data[:-4])
    assert not verify_glb(path).ok


def test_no_meshes(write_glb):
    assert verify_glb(write_glb({"asset": {"version": "2.0"}})).errors == ["the file has no meshes"]
