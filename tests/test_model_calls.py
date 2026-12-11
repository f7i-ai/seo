"""Every text call reaches a model that exists, with arguments the SDK accepts."""
import json
import time

import pytest

from fakes import FakeClient

RESEARCH = "## Search Intent Analysis\nPeople want help.\n"
ARTICLE = (
    "## META_TITLE\nPumps\n## META_DESCRIPTION\nAbout pumps.\n## MAIN_TITLE\nPumps\n"
    "## BODY_CONTENT\n" + "word " * 500 + "\n## IMAGE_PROMPT\nA pump.\n"
)


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda seconds: None)


@pytest.fixture
def generator(monkeypatch, gcloud_login):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "my-project")
    from seo_content_generator import SEOContentGenerator

    return SEOContentGenerator()


@pytest.mark.parametrize("use_search", [False, True])
def test_benchmark_asks_gemini(use_search):
    import aeo_benchmark

    client = FakeClient(text="an answer")

    assert aeo_benchmark.query_gemini("best CMMS?", client, use_search=use_search) == "an answer"


def test_benchmark_scores_an_answer():
    import aeo_benchmark

    score = {"mention": True, "position": "first", "vendor_list": False,
             "narrative": "positive", "citation": False}
    client = FakeClient(text=json.dumps(score))

    assert aeo_benchmark.score_response("Factory AI is good", client).mention is True


@pytest.mark.parametrize("fast", [False, True])
def test_keyword_research(generator, fast):
    generator.client = FakeClient(text=RESEARCH)

    result = generator.research_keyword_with_gemini("pumps", use_fast_research=fast)

    assert result.error is None
    assert result.search_intent == "People want help."


def test_article_writing(generator):
    from seo_content_generator import ContentFormat, ResearchData

    generator.client = FakeClient(text=ARTICLE)

    post = generator.generate_content_with_gemini(
        "pumps", ResearchData(keyword="pumps"), content_format=ContentFormat.GLOSSARY)

    assert post is not None
    assert post.title == "Pumps"


def test_article_expansion(generator):
    from seo_content_generator import ContentData

    generator.client = FakeClient(text="a much longer article")

    assert generator.expand_content("pumps", ContentData(), "short") == "a much longer article"


def test_internal_linking(generator):
    generator.client = FakeClient(text="linked article")
    generator.available_internal_urls = ["/blog/pumps"]

    assert generator.add_internal_links("article", "pumps") == "linked article"
