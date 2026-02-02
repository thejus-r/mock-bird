from mlx_audio.tts.utils import load_model

from app.config import TTSModelSettings


class TTSModel:
    def __init__(self, settings: TTSModelSettings) -> None:
        self.model = load_model(settings.model_path)

    def generate_audio(self, text: str):
        return self.model.generate(text=text)  # type: ignore
