"""מפתחות API: נקראים רק ממשתני סביבה, מקובץ .env המקומי (שלא נשמר ב-git) או מ-Secrets של Streamlit."""
import subprocess

import pytest

from core import embeddings
from core.embeddings import Stop, load_key

ROOT = embeddings.ROOT


@pytest.fixture
def no_env_file(monkeypatch, tmp_path):
    monkeypatch.setattr(embeddings, "ENV_FILE", tmp_path / ".env")
    monkeypatch.setattr(embeddings, "_streamlit_secret", lambda name: "")
    return tmp_path / ".env"


def test_key_from_environment(monkeypatch, no_env_file):
    monkeypatch.setenv("GEMINI_API_KEY", "env-value")
    assert load_key("GEMINI_API_KEY") == "env-value"


def test_key_from_local_env_file(monkeypatch, no_env_file):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    no_env_file.write_text("# comment\nANTHROPIC_API_KEY=\"file-value\"\n", encoding="utf-8")
    assert load_key("ANTHROPIC_API_KEY") == "file-value"


def test_key_from_streamlit_secrets(monkeypatch, no_env_file):
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    monkeypatch.setattr(embeddings, "_streamlit_secret", lambda name: "secret-value")
    assert load_key("ADMIN_PASSWORD") == "secret-value"


@pytest.mark.parametrize("content", ["", "GEMINI_API_KEY=your-key-here\n"])
def test_missing_or_placeholder_key_stops_without_revealing_anything(monkeypatch, no_env_file, content):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    no_env_file.write_text(content, encoding="utf-8")
    with pytest.raises(Stop) as error:
        load_key("GEMINI_API_KEY")
    assert "your-key-here" not in str(error.value)


def test_env_file_is_git_ignored_and_only_the_example_is_tracked():
    ignored = subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=ROOT)
    assert ignored.returncode == 0
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert ".env" not in tracked and ".streamlit/secrets.toml" not in tracked
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert all(line.split("=", 1)[1] in ("", "your-key-here")
               for line in example.splitlines() if "=" in line and not line.startswith("#"))
