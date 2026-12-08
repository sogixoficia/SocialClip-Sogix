"""Size-constrained MP4 encoding, isolated from the original file."""
import json
import math
import os
import subprocess
import tempfile

from utils.ffmpeg import ffmpeg_path, ffprobe_path
from utils.proc import no_window_kwargs

DEFAULT_LIMIT = 95_000_000


def video_bitrate(duration, limit=DEFAULT_LIMIT, audio=96000):
    if not math.isfinite(duration) or duration <= 0 or limit <= 0:
        raise ValueError("Invalid duration or size limit")
    rate = int(limit * 8 * 0.96 / duration) - audio
    if rate < 80000:
        raise ValueError("Video too long for selected size limit")
    return rate


def _run(args, cancel):
    if cancel and cancel():
        raise InterruptedError("Compression cancelled")
    with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          **no_window_kwargs()) as proc:
        while True:
            try:
                out, err = proc.communicate(timeout=0.5)
                break
            except subprocess.TimeoutExpired:
                if cancel and cancel():
                    proc.kill()
                    proc.communicate()
                    raise InterruptedError("Compression cancelled")
        if proc.returncode:
            raise RuntimeError(err.decode(errors="replace")[-2000:])
        return out


def compress_to_limit(path, limit=DEFAULT_LIMIT, cancel=None):
    """Replace staged MP4 only after a complete, verified encode."""
    if limit == 0 or os.path.getsize(path) <= limit:
        return False
    raw = _run([ffprobe_path(), "-v", "error", "-show_format",
                "-show_streams", "-of", "json", path], cancel)
    meta = json.loads(raw)
    duration = float(meta["format"]["duration"])
    streams = meta["streams"]
    audio = 96000 if any(s.get("codec_type") == "audio" for s in streams) else 0
    rate = video_bitrate(duration, limit, audio)
    with tempfile.TemporaryDirectory(prefix="size-", dir=os.path.dirname(os.path.abspath(path))) as work:
        output = os.path.join(work, "result.mp4")
        for attempt in range(3):
            common = [ffmpeg_path(), "-nostdin", "-v", "error", "-y", "-i", path,
                      "-map", "0:v:0", "-c:v", "libx264", "-preset", "fast",
                      "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                      "-b:v", str(rate), "-threads", "2",
                      "-passlogfile", os.path.join(work, "pass")]
            _run(common + ["-pass", "1", "-an", "-f", "null", os.devnull], cancel)
            args = common + ["-pass", "2", "-map", "0:a:0?", "-c:a", "aac",
                             "-b:a", "96000", "-map", "0:s?", "-c:s", "copy",
                             "-movflags", "+faststart", output]
            _run(args, cancel)
            size = os.path.getsize(output)
            if 0 < size <= limit:
                check = json.loads(_run([ffprobe_path(), "-v", "error",
                    "-show_format", "-show_streams", "-of", "json", output], cancel))
                actual = float(check["format"]["duration"])
                if abs(actual-duration) > max(0.5, duration*0.01):
                    raise RuntimeError("Encoded duration mismatch")
                if not any(s.get("codec_type") == "video" and s.get("codec_name") == "h264"
                           for s in check["streams"]):
                    raise RuntimeError("Missing H.264 stream")
                if audio and not any(s.get("codec_type") == "audio" and s.get("codec_name") == "aac"
                                     for s in check["streams"]):
                    raise RuntimeError("Missing AAC stream")
                os.replace(output, path)
                return True
            rate = int(rate * 0.85)
            if rate < 80000:
                break
        raise RuntimeError("Unable to satisfy video size limit")
