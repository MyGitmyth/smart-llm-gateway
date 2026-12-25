"""Check wheel/sdist metadata against the static project version (CI Python 3.12)."""
from email.parser import BytesParser
from pathlib import Path
import re
import tarfile
import tomllib
import zipfile

def project_version(root: Path) -> str:
    project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    if project["name"] != "smart-llm-gateway":
        raise ValueError("Unexpected project name")
    version = project["version"]
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
        raise ValueError("Release version must be a stable X.Y.Z version")
    return version

def check_metadata(raw: bytes, version: str) -> None:
    metadata = BytesParser().parsebytes(raw)
    if metadata["Name"] != "smart-llm-gateway" or metadata["Version"] != version:
        raise ValueError(f"Unexpected distribution metadata for {version}")

def verify(root: Path) -> str:
    version = project_version(root)
    dist = root / "dist"
    wheels = list(dist.glob("*.whl"))
    sources = list(dist.glob("*.tar.gz"))
    if len(wheels) != 1 or len(sources) != 1 or len(list(dist.iterdir())) != 2:
        raise ValueError("Expected exactly one wheel and one source distribution")
    with zipfile.ZipFile(wheels[0]) as wheel:
        metadata = [name for name in wheel.namelist() if name.endswith(".dist-info/METADATA")]
        if len(metadata) != 1 or "llm_gateway/demo.html" not in wheel.namelist():
            raise ValueError("Wheel metadata or demo missing")
        check_metadata(wheel.read(metadata[0]), version)
    with tarfile.open(sources[0], "r:gz") as source:
        metadata = [name for name in source.getnames() if name.count("/") == 1 and name.endswith("/PKG-INFO")]
        if len(metadata) != 1:
            raise ValueError("Missing or ambiguous source metadata")
        with source.extractfile(metadata[0]) as member:
            check_metadata(member.read(), version)
    heading = (root / "RELEASE_NOTES.md").read_text().splitlines()[0]
    if not (heading == f"## v{version}" or heading.startswith(f"## v{version} ")):
        raise ValueError("Release note heading does not match package version")
    return version

if __name__ == "__main__":
    print(verify(Path.cwd()))
