"""The one place a Gemini client is made.

All Gemini calls go through Vertex AI, so they are billed to Google Cloud.

Settings (environment or .env):
  GOOGLE_CLOUD_PROJECT   required
  GOOGLE_CLOUD_LOCATION  optional, defaults to "global"
  VERTEX_API_KEY         optional team key; without it your gcloud login is used
"""

import os

import google.auth
from google import genai  # type: ignore
from google.auth.exceptions import DefaultCredentialsError


class GeminiConfigError(RuntimeError):
    """Gemini is not set up. The message says what to do."""


def _setting(name: str) -> str:
    return os.getenv(name, "").strip()


def get_client() -> genai.Client:
    """Return a Vertex AI client, or raise GeminiConfigError."""
    project = _setting("GOOGLE_CLOUD_PROJECT")
    if not project:
        raise GeminiConfigError(
            "GOOGLE_CLOUD_PROJECT is not set. Add it to your .env file: the id of the "
            "Google Cloud project that Gemini should be billed to."
        )

    api_key = _setting("VERTEX_API_KEY")
    if api_key:
        # Google rejects a key sent together with a project or region, so only the
        # key is passed. The key itself decides which project is billed.
        return genai.Client(vertexai=True, api_key=api_key)

    try:
        credentials, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
    except DefaultCredentialsError as error:
        raise GeminiConfigError(
            "No Google Cloud sign-in found. Run `gcloud auth application-default login`, "
            "or set VERTEX_API_KEY to the team key."
        ) from error

    # Passing credentials stops the SDK picking up any API key in the environment.
    return genai.Client(
        vertexai=True,
        project=project,
        location=_setting("GOOGLE_CLOUD_LOCATION") or "global",
        credentials=credentials,
    )
