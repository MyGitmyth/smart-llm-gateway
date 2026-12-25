"""Exercise the metadata gate using temporary archives, no build/upload."""
import io
import importlib.util
from pathlib import Path
import tarfile
import tempfile
import unittest
import zipfile

SPEC = importlib.util.spec_from_file_location(
    "verify_distribution", Path(__file__).resolve().parents[1] / "scripts" / "verify_distribution.py")
try:
    import tomllib
except ImportError:
    tomllib = None

@unittest.skipIf(tomllib is None, "Release verification runs with Python 3.11+")
class ReleaseMetadataTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dist = self.root / "dist"
        self.dist.mkdir()
        (self.root / "pyproject.toml").write_text('[project]\nname = "smart-llm-gateway"\nversion = "0.2.1"\n')
        (self.root / "RELEASE_NOTES.md").write_text("## v0.2.1 — patch\n")
        self.verifier = importlib.util.module_from_spec(SPEC)
        SPEC.loader.exec_module(self.verifier)

    def write_artifacts(self, wheel_version="0.2.1", source_version="0.2.1", demo=True):
        def metadata(version):
            return f"Metadata-Version: 2.4\nName: smart-llm-gateway\nVersion: {version}\n".encode()
        with zipfile.ZipFile(self.dist / "package.whl", "w") as wheel:
            wheel.writestr("package.dist-info/METADATA", metadata(wheel_version))
            if demo:
                wheel.writestr("llm_gateway/demo.html", "<html></html>")
        with tarfile.open(self.dist / "package.tar.gz", "w:gz") as source:
            body = metadata(source_version)
            info = tarfile.TarInfo("package/PKG-INFO")
            info.size = len(body)
            source.addfile(info, io.BytesIO(body))

    def test_matching_metadata(self):
        self.write_artifacts()
        self.assertEqual(self.verifier.verify(self.root), "0.2.1")

    def test_mismatched_wheel_and_source_rejected(self):
        for kwargs in ({"wheel_version": "0.2.0"}, {"source_version": "0.2.0"}, {"demo": False}):
            with self.subTest(kwargs=kwargs):
                self.write_artifacts(**kwargs)
                with self.assertRaises(ValueError):
                    self.verifier.verify(self.root)

    def test_stale_notes_and_extra_artifact_rejected(self):
        self.write_artifacts()
        (self.root / "RELEASE_NOTES.md").write_text("## v0.2.0\n")
        with self.assertRaises(ValueError):
            self.verifier.verify(self.root)
        (self.root / "RELEASE_NOTES.md").write_text("## v0.2.1 — patch\n")
        (self.dist / "unexpected.txt").touch()
        with self.assertRaises(ValueError):
            self.verifier.verify(self.root)
