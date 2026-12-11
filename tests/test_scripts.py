"""Each script that talks to Gemini goes through Vertex AI."""
import sys

import pytest

from fakes import FakeClient


@pytest.fixture
def configured(monkeypatch, gcloud_login):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "my-project")


def test_generator_talks_to_vertex(configured):
    from seo_content_generator import SEOContentGenerator

    api = SEOContentGenerator().client._api_client

    assert api.vertexai is True
    assert api.project == "my-project"


def test_generator_stops_with_a_clear_message_when_unconfigured():
    from gemini_client import GeminiConfigError
    from seo_content_generator import SEOContentGenerator

    with pytest.raises(GeminiConfigError, match="GOOGLE_CLOUD_PROJECT"):
        SEOContentGenerator()


def test_hero_image_is_made_with_a_model_that_exists_on_vertex(configured, tmp_path):
    from seo_content_generator import SEOContentGenerator

    generator = SEOContentGenerator()
    generator.client = FakeClient(image=b"png-bytes")

    _, path = generator.generate_image_with_gemini("a gear", "gears", str(tmp_path))

    assert open(path, "rb").read() == b"png-bytes"
    assert generator.client.models.calls[0]["model"] == "gemini-3-pro-image"


def test_default_text_models_exist_on_vertex(configured):
    from seo_content_generator import SEOContentGenerator

    generator = SEOContentGenerator()

    assert generator.research_model_name == "gemini-3.1-pro-preview"
    assert generator.research_model_fast_name == "gemini-3-flash-preview"
    assert generator.content_model_name == "gemini-3-flash-preview"


def test_deep_research_reads_the_current_stream_events(configured):
    from types import SimpleNamespace as NS

    from seo_content_generator import SEOContentGenerator

    created = {}

    def create(**kwargs):
        created.update(kwargs)
        return [
            NS(event_type="interaction.created", event_id="1", interaction=NS(id="abc")),
            NS(event_type="step.delta", event_id="2",
               delta=NS(type="text", text="## Search Intent Analysis\nPeople want help.\n")),
            NS(event_type="interaction.completed", event_id="3"),
        ]

    generator = SEOContentGenerator()
    generator.client = NS(interactions=NS(create=create))

    result = generator._research_keyword_deep_research("pumps", "prompt")

    assert result.error is None
    assert result.search_intent == "People want help."
    assert created["agent"] == "deep-research-preview-04-2026"


def test_deep_research_resumes_a_dropped_stream(configured, monkeypatch):
    import time
    from types import SimpleNamespace as NS

    from seo_content_generator import SEOContentGenerator

    monkeypatch.setattr(time, "sleep", lambda seconds: None)
    resumed = []

    def text(event_id, value):
        return NS(event_type="step.delta", event_id=event_id, delta=NS(type="text", text=value))

    def create(**kwargs):
        yield NS(event_type="interaction.created", event_id="1", interaction=NS(id="abc"))
        yield text("2", "## Search Intent Analysis\nPeople want ")
        raise ConnectionError("stream dropped")

    def get(**kwargs):
        resumed.append((kwargs["id"], kwargs["last_event_id"], kwargs["stream"]))
        return [text("3", "help.\n"), NS(event_type="interaction.completed", event_id="4")]

    generator = SEOContentGenerator()
    generator.client = NS(interactions=NS(create=create, get=get))

    result = generator._research_keyword_deep_research("pumps", "prompt")

    assert resumed == [("abc", "2", True)]
    assert result.search_intent == "People want help."


def test_benchmark_skips_gemini_when_unconfigured(monkeypatch):
    import aeo_benchmark

    monkeypatch.setenv("GEMINI_API_KEY", "old-studio-key")
    engines = ["chatgpt", "gemini"]

    clients = aeo_benchmark.build_clients(engines)

    assert engines == ["chatgpt"]
    assert "gemini" not in clients


def test_benchmark_uses_vertex_for_gemini_and_scoring(configured):
    import aeo_benchmark

    engines = ["gemini"]

    clients = aeo_benchmark.build_clients(engines)

    assert clients["gemini"]._api_client.vertexai is True
    assert aeo_benchmark.build_scorer()._api_client.vertexai is True


def test_benchmark_scorer_stops_when_unconfigured(caplog):
    import aeo_benchmark

    with pytest.raises(SystemExit):
        aeo_benchmark.build_scorer()

    assert "GOOGLE_CLOUD_PROJECT" in caplog.text


def test_microsite_script_loads_and_explains_when_unconfigured(monkeypatch, caplog):
    import generate_ai_manufacturing_content as microsite

    monkeypatch.setattr(sys, "argv", ["generate_ai_manufacturing_content.py"])

    with pytest.raises(SystemExit) as stop:
        microsite.main()

    assert stop.value.code == 1
    assert "GOOGLE_CLOUD_PROJECT" in caplog.text


def test_microsite_text_call(monkeypatch):
    import generate_ai_manufacturing_content as microsite

    client = FakeClient(text="a section")
    monkeypatch.setattr(microsite, "get_client", lambda: client)

    assert microsite.call_gemini("write", temperature=0.1, max_tokens=50, timeout=9) == "a section"

    call = client.models.calls[0]
    assert call["model"] == "gemini-3.1-pro-preview"
    assert call["config"].max_output_tokens == 50
    assert call["config"].http_options.timeout == 9000


def test_microsite_image_call(monkeypatch, tmp_path):
    import generate_ai_manufacturing_content as microsite

    client = FakeClient(image=b"png-bytes")
    monkeypatch.setattr(microsite, "get_client", lambda: client)
    monkeypatch.setattr(microsite, "IMAGE_OUTPUT_DIR", str(tmp_path))

    assert microsite.generate_image("a robot", "robot.png") == "/images/ai-manufacturing/robot.png"
    assert (tmp_path / "robot.png").read_bytes() == b"png-bytes"
    assert client.models.calls[0]["model"] == "gemini-3-pro-image"


def test_industry_images_script_explains_when_unconfigured(capsys):
    import generate_industry_images

    with pytest.raises(SystemExit):
        generate_industry_images.main()

    assert "GOOGLE_CLOUD_PROJECT" in capsys.readouterr().out


def test_industry_images_script_runs_when_configured(configured, monkeypatch, tmp_path):
    import generate_industry_images
    import seo_content_generator

    made = []
    monkeypatch.setattr(generate_industry_images, "OUTPUT_DIR", str(tmp_path))
    monkeypatch.setattr(
        seo_content_generator.SEOContentGenerator,
        "generate_image_with_gemini",
        lambda self, **kwargs: made.append(kwargs["keyword"]) or (None, str(tmp_path / "x.png")),
    )

    generate_industry_images.main()

    assert len(made) == len(generate_industry_images.INDUSTRIES)


@pytest.mark.parametrize("configure", [False, True])
def test_missing_hero_images_script(configure, request, monkeypatch, tmp_path, capsys):
    import json

    import generate_missing_hero_images as script
    import seo_content_generator

    (tmp_path / "post.json").write_text(json.dumps({"title": "T", "image_prompt": "a gear"}))
    monkeypatch.setattr(script, "CONTENT_DIR", tmp_path)
    monkeypatch.setattr(sys, "argv", ["generate_missing_hero_images.py"])
    made = []
    monkeypatch.setattr(
        seo_content_generator.SEOContentGenerator,
        "generate_image_with_gemini",
        lambda self, **kwargs: made.append(kwargs["keyword"]) or (None, str(tmp_path / "post.png")),
    )

    if configure:
        request.getfixturevalue("configured")
        script.main()
        assert made == ["post"]
    else:
        with pytest.raises(SystemExit):
            script.main()
        assert "GOOGLE_CLOUD_PROJECT" in capsys.readouterr().out


def test_agent_keeps_settings_from_an_older_config_file(tmp_path):
    from types import SimpleNamespace

    from background_agent import BackgroundAgent

    path = tmp_path / "agent_config.yaml"
    old = 'max_keywords_per_run: 7\ngemini_api_key: ""\n'
    path.write_text(old)

    config = BackgroundAgent.load_config(SimpleNamespace(config_path=str(path)))

    assert config.max_keywords_per_run == 7
    assert path.read_text() == old
