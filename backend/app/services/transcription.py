import subprocess
import tempfile
from pathlib import Path

from openai import AsyncOpenAI

from app.core.config import settings


def _make_audio_chunks(source: Path, output_dir: Path) -> list[Path]:
    pattern = output_dir / "chunk-%03d.mp3"
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(source),
        "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k",
        "-f", "segment", "-segment_time", "600",
        "-reset_timestamps", "1", str(pattern),
    ]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=7200)
    except FileNotFoundError as exc:
        raise RuntimeError("Audio processing service is unavailable because FFmpeg is not installed") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Audio conversion exceeded the processing time limit") from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "").strip()[-1200:]
        raise RuntimeError(f"Unable to convert the audio file: {detail}") from exc

    chunks = sorted(output_dir.glob("chunk-*.mp3"))
    if not chunks:
        raise RuntimeError("No audio data was found in the uploaded file")
    return chunks


async def transcribe_audio(source: Path) -> dict:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured")

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    all_segments: list[dict] = []
    full_text_parts: list[str] = []
    offset_seconds = 0.0

    with tempfile.TemporaryDirectory(prefix="thejustnote-transcribe-") as temp:
        chunk_dir = Path(temp)
        chunks = _make_audio_chunks(source, chunk_dir)

        for chunk in chunks:
            with chunk.open("rb") as audio_file:
                response = await client.audio.transcriptions.create(
                    model=settings.transcription_model,
                    file=audio_file,
                    response_format="verbose_json",
                    timestamp_granularities=["segment"],
                )
            text = (getattr(response, "text", "") or "").strip()
            if text:
                full_text_parts.append(text)

            for item in (getattr(response, "segments", None) or []):
                start = float(getattr(item, "start", 0.0)) + offset_seconds
                end = float(getattr(item, "end", start)) + offset_seconds
                segment_text = (getattr(item, "text", "") or "").strip()
                if segment_text:
                    all_segments.append({
                        "start_seconds": round(start, 3),
                        "end_seconds": round(end, 3),
                        "text": segment_text,
                        "speaker": None,
                    })

            probe = subprocess.run(
                [
                    "ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1", str(chunk),
                ],
                check=True, capture_output=True, text=True, timeout=30,
            )
            offset_seconds += float(probe.stdout.strip() or 0)

    full_text = " ".join(full_text_parts).strip()
    if not full_text:
        raise RuntimeError("The transcription service returned an empty transcript")

    return {
        "full_text": full_text,
        "segments": all_segments,
        "language": getattr(response, "language", None),
    }
