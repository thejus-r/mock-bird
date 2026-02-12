import io
from pprint import pprint

import soundfile as sf
from mlx_audio.tts.utils import load_model

from app.config import TTSModelSettings


class TTSModel:
    def __init__(self, settings: TTSModelSettings) -> None:
        self.model = load_model(settings.model_path)

    def generate_audio(self, text: str) -> io.BytesIO:
        results = list(self.model.generate(text=text))  # type: ignore

        audio = results[0].audio
        sample_rate = results[0].sample_rate

        buffer = io.BytesIO()
        sf.write(buffer, audio, samplerate=sample_rate, format="WAV")

        buffer.seek(0)

        return buffer
