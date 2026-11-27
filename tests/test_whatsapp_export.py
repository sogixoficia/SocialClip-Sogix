from types import SimpleNamespace

from core.convert import convert_whatsapp_file


def test_whatsapp_export_builds_safe_command(tmp_path, monkeypatch):
    source = tmp_path / "4k#video.mp4"
    source.write_bytes(b"source")
    commands = []

    def runner(cmd, **kwargs):
        commands.append(cmd)
        return SimpleNamespace(returncode=0, stderr=b"")

    monkeypatch.setattr("core.convert.ffmpeg_path", lambda: "ffmpeg")
    result = convert_whatsapp_file(str(source), runner=runner)
    cmd = commands[0]
    assert result.status == "ok"
    assert result.path == str(tmp_path / "4k#video_whatsapp.mp4")
    assert source.read_bytes() == b"source"
    assert cmd[cmd.index("-map") + 1] == "0:v:0"
    assert cmd.count("-map") == 2
    assert "0:a:0?" in cmd
    assert "min(1080" in cmd[cmd.index("-vf") + 1]
    assert "+faststart" in cmd
    assert cmd[cmd.index("-fpsmax") + 1] == "30"
    assert cmd[cmd.index("-maxrate") + 1] == "5M"
    assert "-n" in cmd
    assert "-y" not in cmd


def test_whatsapp_export_rejects_existing_output(tmp_path):
    source = tmp_path / "video.mp4"
    source.write_bytes(b"source")
    (tmp_path / "video_whatsapp.mp4").write_bytes(b"existing")
    result = convert_whatsapp_file(str(source))
    assert result.status != "ok"
    assert (tmp_path / "video_whatsapp.mp4").read_bytes() == b"existing"


def test_whatsapp_export_cleans_partial_file_on_encoder_error(tmp_path):
    source = tmp_path / "video.mp4"
    source.write_bytes(b"original")

    def failed_runner(cmd, **kwargs):
        (tmp_path / "video_whatsapp.mp4").write_bytes(b"partial")
        return SimpleNamespace(returncode=1, stderr=b"encoder error")

    result = convert_whatsapp_file(str(source), runner=failed_runner)
    assert result.status != "ok"
    assert not (tmp_path / "video_whatsapp.mp4").exists()
    assert source.read_bytes() == b"original"
