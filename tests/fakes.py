from types import SimpleNamespace


class FakeModels:
    def __init__(self, text="hello", image=None):
        self.calls = []
        self.text = text
        self.image = image

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        parts = [SimpleNamespace(inline_data=SimpleNamespace(data=self.image))] if self.image else []
        candidate = SimpleNamespace(content=SimpleNamespace(parts=parts))
        return SimpleNamespace(text=self.text, candidates=[candidate])


class FakeClient:
    def __init__(self, **kwargs):
        self.models = FakeModels(**kwargs)
