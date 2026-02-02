from pathlib import Path

from pydantic_settings import BaseSettings

cur_dir = Path(__file__).parent.parent
model_path = cur_dir / "models" / "qwen3-tts"


class TTSModelSettings(BaseSettings):
    model_path: Path = Path(model_path)
    voice: str = ""


ttsModelSettings = TTSModelSettings()
