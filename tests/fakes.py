from types import SimpleNamespace

# Ids confirmed to answer on Vertex AI (December 2026). Anything else gets the 404
# that Vertex returns for a retired or unknown model.
LIVE_MODELS = {
    "gemini-3.1-pro-preview",
    "gemini-3-flash-preview",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
    "gemini-3-pro-image",
}


class FakeModels:
    def __init__(self, text="hello", image=None):
        self.calls = []
        self.text = text
        self.image = image

    # Same keyword-only signature as the real SDK, so a misspelled argument fails.
    def generate_content(self, *, model, contents, config=None):
        if model not in LIVE_MODELS:
            raise RuntimeError(f"404 NOT_FOUND: publisher model {model}")
        self.calls.append({"model": model, "contents": contents, "config": config})
        parts = [SimpleNamespace(inline_data=SimpleNamespace(data=self.image))] if self.image else []
        candidate = SimpleNamespace(content=SimpleNamespace(parts=parts))
        return SimpleNamespace(text=self.text, candidates=[candidate])


class FakeClient:
    def __init__(self, **kwargs):
        self.models = FakeModels(**kwargs)
