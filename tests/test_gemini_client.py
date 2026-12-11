import pytest

import gemini_client
from gemini_client import GeminiConfigError, get_client


def test_missing_project_says_what_to_set():
    with pytest.raises(GeminiConfigError, match="GOOGLE_CLOUD_PROJECT"):
        get_client()


def test_blank_project_counts_as_missing(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "  ")
    with pytest.raises(GeminiConfigError, match="GOOGLE_CLOUD_PROJECT"):
        get_client()


def test_ai_studio_key_is_never_a_fallback(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "old-studio-key")
    with pytest.raises(GeminiConfigError):
        get_client()


def test_uses_gcloud_login_on_vertex(monkeypatch, gcloud_login):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "my-project")
    monkeypatch.setenv("GEMINI_API_KEY", "old-studio-key")
    monkeypatch.setenv("GOOGLE_API_KEY", "other-studio-key")

    api = get_client()._api_client

    assert api.vertexai is True
    assert (api.project, api.location) == ("my-project", "global")
    assert api.api_key is None
    assert api._credentials is gcloud_login
    assert api._http_options.base_url == "https://aiplatform.googleapis.com/"


def test_location_can_be_changed(monkeypatch, gcloud_login):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "my-project")
    monkeypatch.setenv("GOOGLE_CLOUD_LOCATION", "us-central1")

    api = get_client()._api_client

    assert api.location == "us-central1"
    assert api._http_options.base_url == "https://us-central1-aiplatform.googleapis.com/"


def test_team_key_is_used_on_vertex_without_gcloud(monkeypatch, no_gcloud_login):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "my-project")
    monkeypatch.setenv("GOOGLE_CLOUD_LOCATION", "us-central1")
    monkeypatch.setenv("VERTEX_API_KEY", "team-key")
    monkeypatch.setenv("GEMINI_API_KEY", "old-studio-key")

    api = get_client()._api_client

    assert api.vertexai is True
    assert api.api_key == "team-key"
    # Google does not accept a project or region alongside a key.
    assert (api.project, api.location) == (None, None)
    assert api._http_options.base_url == "https://aiplatform.googleapis.com/"


def test_team_key_still_needs_a_project(monkeypatch):
    monkeypatch.setenv("VERTEX_API_KEY", "team-key")
    with pytest.raises(GeminiConfigError, match="GOOGLE_CLOUD_PROJECT"):
        get_client()


def test_no_gcloud_login_and_no_key_explains_both_options(monkeypatch, no_gcloud_login):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "my-project")

    with pytest.raises(GeminiConfigError) as error:
        get_client()

    message = str(error.value)
    assert "gcloud auth application-default login" in message
    assert "VERTEX_API_KEY" in message
