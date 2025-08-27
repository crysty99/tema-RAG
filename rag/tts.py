from pathlib import Path
from typing import Literal, Optional
from client import get_client

Voice = Literal["alloy", "verse", "aria", "ballad", "calypso", "sage", "ember", "luna", "sol", "river", "echo"]
Fmt = Literal["mp3", "wav", "opus", "flac", "pcm16"]

def save_tts(
        text: str,
        out_path: str = "speech.mp3",
        *,
        model: str = "gpt-4o-mini-tts",
        voice: Voice = "alloy",
        response_format: Fmt = "mp3",
        streaming: bool = True,
        instructions: Optional[str] = None,
) -> str:
    """
    Generează vorbire din text și salvează în fișierul out_path.
    Returnează calea fișierului salvat.
    """
    client = get_client()
    path = Path(out_path)

    kwargs = {
        "model": model,
        "voice": voice,
        "input": text,
        "response_format": response_format,
    }

    if instructions:
        kwargs["instructions"] = instructions

    if streaming:
        with client.audio.speech.with_streaming_response.create(**kwargs) as resp:
            resp.stream_to_file(path)
    else:

        resp = client.audio.speech.create(**kwargs)

        if hasattr(resp, "to_bytes"):
            path.write_bytes(resp.to_bytes())
        elif hasattr(resp, "read"):
            path.write_bytes(resp.read())
        elif hasattr(resp, "stream_to_file"):
            resp.stream_to_file(path)
        else:
            # fallback
            content = getattr(resp, "content", None)
            if content is None:
                raise RuntimeError("Nu am putut salva audio: răspuns necunoscut de la API.")
            path.write_bytes(content)

    return str(path)