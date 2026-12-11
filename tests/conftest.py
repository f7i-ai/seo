"""Shared test setup: no network, no real credentials, no files written into the repo."""
import os
import socket
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

SETTINGS = (
    "GOOGLE_CLOUD_PROJECT",
    "GOOGLE_CLOUD_LOCATION",
    "VERTEX_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GOOGLE_APPLICATION_CREDENTIALS",
    "GOOGLE_GENAI_USE_VERTEXAI",
    "GOOGLE_GENAI_USE_ENTERPRISE",
    "GEMINI_RESEARCH_MODEL",
    "GEMINI_RESEARCH_MODEL_FAST",
    "GEMINI_CONTENT_MODEL",
    "USE_DEEP_RESEARCH",
)


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    """Strip real settings and block every network connection."""
    # The scripts create a logs/ folder in the current directory when imported.
    monkeypatch.chdir(tmp_path)
    for name in SETTINGS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")

    def no_network(*args, **kwargs):
        raise AssertionError("Tests must not make network calls")

    monkeypatch.setattr(socket.socket, "connect", no_network)
    monkeypatch.setattr(socket, "getaddrinfo", no_network)


@pytest.fixture
def gcloud_login(monkeypatch):
    """Pretend the person has run `gcloud auth application-default login`."""
    import google.auth
    from google.oauth2.credentials import Credentials

    creds = Credentials(token="test-token")
    monkeypatch.setattr(google.auth, "default", lambda *a, **k: (creds, None))
    return creds


@pytest.fixture
def no_gcloud_login(monkeypatch):
    import google.auth
    from google.auth.exceptions import DefaultCredentialsError

    def missing(*args, **kwargs):
        raise DefaultCredentialsError("not found")

    monkeypatch.setattr(google.auth, "default", missing)
