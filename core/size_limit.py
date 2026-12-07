"""Bound MP4 size before publication, using an isolated two-pass encode."""
import json
import math
import os
import subprocess
import tempfile
import time

from utils.ffmpeg import ffmpeg_path, ffprobe_path
from utils.proc import no_window_kwargs

MAX_BYTES = 95_000_000


class SizeLimitError(Exception):
    pass


class SizeLimitCancelled(SizeLimitError):
    pass


def bitrate_budget(duration, limit=MAX_BYTES, audio=128000):
    if not math.isfinite(duration) or duration <= 0:
        raise SizeLimitError("Duracao invalida para compressao.")
    video = int(limit * 8 * 0.95 / duration) - audio
    if video < 64000:
        raise SizeLimitError("Video longo demais para o limite escolhido.")
    return video


def _run(cmd, cancel=None):
    with tempfile.TemporaryFile() as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                                **no_window_kwargs())
        try:
            while proc.poll() is None:
                if cancel and cancel():
                    raise SizeLimitCancelled("Cancelado.")
                time.sleep(0.2)
            if proc.returncode:
                raise SizeLimitError("Falha no FFmpeg/FFprobe.")
            log.seek(0)
            return log.read()
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


def _probe(path, cancel):
    return json.loads(_run([ffprobe_path(), "-v", "error", "-show_format",
                            "-show_streams", "-of", "json", path], cancel))


def limit_mp4(path, limit=MAX_BYTES, cancel=None):
    """Replace only a staged file after successful size and stream checks."""
    if cancel and cancel():
        raise SizeLimitCancelled("Cancelado.")
    if os.path.getsize(path) <= limit:
        return False
    original = _probe(path, cancel)
    duration = float(original["format"]["duration"])
    streams = original["streams"]
    audio = any(s["codec_type"] == "audio" for s in streams)
    bitrate = bitrate_budget(duration, limit, 128000 if audio else 0)
    with tempfile.TemporaryDirectory(prefix="size-", dir=os.path.dirname(path)) as tmp:
        output = os.path.join(tmp, "limited.mp4")
        for attempt in range(3):
            common = [ffmpeg_path(), "-nostdin", "-y", "-i", path,
                      "-map", "0:v:0", "-c:v", "libx264", "-preset", "fast",
                      "-pix_fmt", "yuv420p", "-b:v", str(bitrate),
                      "-passlogfile", os.path.join(tmp, "pass")]
            _run(common + ["-pass", "1", "-an", "-f", "null", os.devnull], cancel)
            _run(common + ["-pass", "2", "-map", "0:a?", "-c:a", "aac",
                           "-b:a", "128k", "-map", "0:s?", "-c:s", "mov_text",
                           "-movflags", "+faststart", output], cancel)
            size = os.path.getsize(output)
            if 0 < size <= limit:
                checked = _probe(output, cancel)
                kinds = {s["codec_type"] for s in checked["streams"]}
                if "video" not in kinds or (audio and "audio" not in kinds):
                    raise SizeLimitError("Fluxos de midia ausentes.")
                if abs(float(checked["format"]["duration"]) - duration) > 1.0:
                    raise SizeLimitError("Duracao alterada na compressao.")
                if cancel and cancel():
                    raise SizeLimitCancelled("Cancelado.")
                os.replace(output, path)
                return True
            bitrate = int(bitrate * min(0.85, limit / max(size, 1) * 0.9))
            if bitrate < 64000:
                break
    raise SizeLimitError("Nao foi possivel atingir o limite de tamanho.")
