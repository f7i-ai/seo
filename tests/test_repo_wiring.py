"""Guards against a script or doc drifting back to the AI Studio key."""
import subprocess

from conftest import REPO


def tracked(*patterns):
    output = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", *patterns],
        cwd=REPO, text=True)
    return [f for f in output.splitlines()
            if not f.startswith(("tests/", "generated_content/"))]


def containing(needle, files):
    return [f for f in files if needle in open(f"{REPO}/{f}", encoding="utf-8").read()]


CODE_AND_DOCS = ("*.py", "*.md", "*.yaml", "*.txt", "*.service", ".env*")


def test_nothing_asks_for_the_ai_studio_key():
    assert containing("GEMINI_API_KEY", tracked(*CODE_AND_DOCS)) == []


def test_legacy_sdk_is_gone():
    files = tracked(*CODE_AND_DOCS)
    assert containing("google.generativeai", files) == []
    assert containing("google-generativeai", files) == []


def test_clients_are_only_made_in_the_shared_helper():
    assert containing("genai.Client(", tracked("*.py", "*.md")) == ["gemini_client.py"]
