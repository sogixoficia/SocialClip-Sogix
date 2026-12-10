import shutil
import subprocess

import pytest

from core.size_limit import compress_to_limit, video_bitrate


def test_bitrate():
    assert video_bitrate(60) == 12064000
    with pytest.raises(ValueError):
        video_bitrate(0)


def test_small_and_unlimited(tmp_path):
    p = tmp_path / "video.mp4"
    p.write_bytes(b"original")
    assert not compress_to_limit(p, 100)
    assert not compress_to_limit(p, 0)
    assert p.read_bytes() == b"original"


def test_cancel_preserves_original(tmp_path):
    p = tmp_path / "video.mp4"
    p.write_bytes(b"original")
    with pytest.raises(InterruptedError):
        compress_to_limit(p, 1, lambda: True)
    assert p.read_bytes() == b"original"


@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="media tools unavailable")
def test_real_encode(tmp_path):
    p = tmp_path / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc2=size=640x360:rate=30", "-f", "lavfi",
                    "-i", "sine=frequency=440", "-t", "5", "-c:v", "libx264",
                    "-crf", "12", "-c:a", "aac", str(p)], check=True)
    assert p.stat().st_size > 180000
    assert compress_to_limit(p, 180000)
    assert 0 < p.stat().st_size <= 180000
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "null", "-"], check=True)
