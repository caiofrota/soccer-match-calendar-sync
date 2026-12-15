import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("should_fail", [False, True], ids=["success", "failure"])
def test_pytest_closes_the_server_even_when_a_test_fails(tmp_path, should_fail):
    shutil.copyfile(Path(__file__).with_name("conftest.py"), tmp_path / "conftest.py")
    probe = tmp_path / "test_probe.py"
    address_file = tmp_path / "server-url.txt"
    probe.write_text(
        "from pathlib import Path\n\n"
        "def test_probe(sportscore_server):\n"
        f"    Path({str(address_file)!r}).write_text(sportscore_server.url)\n"
        f"    assert {not should_fail!r}, 'intentional cleanup probe'\n",
        encoding="utf-8",
    )
    env = {**os.environ, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-c",
            str(ROOT / "pyproject.toml"),
            "--confcutdir",
            str(tmp_path),
            str(probe),
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == (1 if should_fail else 0), result.stdout + result.stderr
    if should_fail:
        assert "intentional cleanup probe" in result.stdout
        assert "1 failed" in result.stdout
    address = urlsplit(address_file.read_text())
    with pytest.raises(OSError):
        socket.create_connection((address.hostname, address.port), timeout=0.5)
