from __future__ import annotations

import subprocess
import os
import sys
import tarfile
import zipfile
from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def test_distributions_use_compatible_metadata_and_wheel_contents(
    tmp_path: Path,
) -> None:
    subprocess.run(
        [
            sys.executable,
            "-m",
            "build",
            "--outdir",
            str(tmp_path),
            str(PACKAGE_ROOT),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    wheel = next(tmp_path.glob("edgarparser_sdk-*.whl"))
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
        metadata_name = next(
            name for name in names if name.endswith(".dist-info/METADATA")
        )
        metadata = archive.read(metadata_name)

    assert metadata.splitlines()[0] == b"Metadata-Version: 2.4"
    assert "edgarparser/py.typed" in names
    assert {"edgarparser/client.py", "edgarparser/models.py", "edgarparser/transport.py",
            "edgarparser/_manifest.py"} <= names
    assert any(name.endswith(".dist-info/licenses/LICENSE") for name in names)

    sdist = next(tmp_path.glob("edgarparser_sdk-*.tar.gz"))
    with tarfile.open(sdist, "r:gz") as archive:
        pkg_info_member = next(
            member
            for member in archive.getmembers()
            if member.name.endswith("/PKG-INFO")
            and len(Path(member.name).parts) == 2
        )
        pkg_info_file = archive.extractfile(pkg_info_member)
        assert pkg_info_file is not None
        pkg_info = pkg_info_file.read()

    assert pkg_info.splitlines()[0] == b"Metadata-Version: 2.4"

    installed = tmp_path / "installed"
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "--no-deps", "--target",
         str(installed), str(wheel)],
        check=True, capture_output=True, text=True,
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = str(installed)
    env.pop("EDGAR_API_KEY", None)
    subprocess.run(
        [sys.executable, "-c", """
from pathlib import Path
import os
import requests

def forbidden(*args, **kwargs):
    raise AssertionError("installed injected SDK attempted HTTP or secret initialization")

requests.Session = forbidden
os.getenv = forbidden
import edgarparser
from edgarparser import EdgarClient, EdgarTransport, models
assert Path(edgarparser.__file__).parent.parent.name == "installed"
class Transport:
    call = forbidden
    search = forbidden
    describe = forbidden
with EdgarClient(transport=Transport()) as client:
    assert client.api_key is None
    assert client._session is None
"""],
        env=env, cwd=tmp_path, check=True, capture_output=True, text=True,
    )
