"""install.py (repository checkout only): copies the skill, refuses to clobber, and keeps
backups outside the skills directory so agents never load a backup as a second skill."""

import subprocess
import sys

import pytest

from conftest import SKILL

INSTALLER = SKILL.parents[1] / "install.py"
pytestmark = pytest.mark.skipif(not INSTALLER.exists(), reason="not running from a repository checkout")


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(INSTALLER), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def test_install_refuse_force_and_backup_location(tmp_path):
    skills = tmp_path / "agent" / "skills"
    assert run("--dest", str(skills)).returncode == 0
    assert (skills / "manimgx" / "SKILL.md").is_file()
    assert run("--dest", str(skills)).returncode == 1  # refuses to overwrite
    r = run("--dest", str(skills), "--force")
    assert r.returncode == 0, r.stdout + r.stderr
    assert sorted(p.name for p in skills.iterdir()) == ["manimgx"]  # no backup inside skills/
    backups = list((tmp_path / "agent" / "skill-backups").iterdir())
    assert len(backups) == 1 and (backups[0] / "SKILL.md").is_file()
    assert not list(skills.rglob("__pycache__"))
