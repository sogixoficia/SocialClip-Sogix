import json
import subprocess

from utils.ffmpeg import ffprobe_path
from utils.proc import no_window_kwargs

_EMPTY = {"vcodec": "", "acodec": "", "height": 0, "container": ""}


def _default_runner(cmd):
    return subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
        **no_window_kwargs(),
    )


def probe_duration_seconds(path, runner=None):
    """Return measured media duration, rounded to whole seconds (0 on error)."""
    probe = _default_runner if runner is None else runner
    try:
        cmd = [ffprobe_path(), "-v", "error", "-show_entries",
               "format=duration", "-of", "json", path]
        proc = probe(cmd)
        if proc.returncode != 0:
            return 0
        duration = float((json.loads(proc.stdout).get("format") or {}).get("duration") or 0)
        return max(0, round(duration)) if duration < float("inf") else 0
    except (ValueError, TypeError, OverflowError, OSError, KeyError):
        return 0


def probe_media(path, runner=None):
    probe = _default_runner if runner is None else runner
    try:
        cmd = [
            ffprobe_path(), "-v", "error",
            "-show_streams", "-show_format", "-of", "json", path,
        ]
        proc = probe(cmd)
        if proc.returncode != 0:
            return dict(_EMPTY)

        data = json.loads(proc.stdout)
        info = dict(_EMPTY)
        seen_video = seen_audio = False
        for stream in data.get("streams", []):
            kind = stream.get("codec_type")
            if kind == "video" and not seen_video:
                info["vcodec"] = stream.get("codec_name") or ""
                info["height"] = int(stream.get("height") or 0)
                seen_video = True
            elif kind == "audio" and not seen_audio:
                info["acodec"] = stream.get("codec_name") or ""
                seen_audio = True
        info["container"] = (data.get("format") or {}).get("format_name") or ""
        return info
    except Exception:
        return dict(_EMPTY)
