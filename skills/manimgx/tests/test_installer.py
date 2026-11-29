"""install.py (repository checkout only): copies the skill, refuses to clobber, and keeps
backups outside the skills directory so agents never load a backup as a second skill."""

import os
import subprocess
import sys

import pytest

from conftest import SKILL

INSTALLER = SKILL.parents[1] / "install.py"
pytestmark = pytest.mark.skipif(not INSTALLER.exists(), reason="not running from a repository checkout")


def run(*args: str, cwd=None, env=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(INSTALLER), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=cwd, env=env)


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


@pytest.mark.parametrize(
    ("agent", "project", "rel_parts"),
    [
        ("claude", False, (".claude", "skills")),
        ("claude", True, (".claude", "skills")),
        ("codex", False, (".agents", "skills")),
        ("codex", True, (".agents", "skills")),
        ("antigravity", False, (".gemini", "config", "skills")),
        ("antigravity", True, (".agents", "skills")),
    ],
)
def test_install_agent_presets(tmp_path, agent, project, rel_parts):
    fake_home = tmp_path / "home"
    fake_work = tmp_path / "work"
    fake_home.mkdir()
    fake_work.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(fake_home)
    env["USERPROFILE"] = str(fake_home)

    args = ["--agent", agent] + (["--project"] if project else [])
    r = run(*args, cwd=fake_work, env=env)
    assert r.returncode == 0, r.stdout + r.stderr

    root = fake_work if project else fake_home
    expected = root.joinpath(*rel_parts) / "manimgx" / "SKILL.md"
    assert expected.is_file(), f"missing {expected}"


def test_install_dest_rejects_agent_and_project(tmp_path):
    assert run("--dest", str(tmp_path), "--agent", "antigravity").returncode == 2
    assert run("--dest", str(tmp_path), "--project").returncode == 2
