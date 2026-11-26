"""Windows QA packaging contract for TikTok browser impersonation."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_runtime_explicitly_installs_curl_cffi():
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert any(
        line.strip().lower().startswith("curl_cffi")
        for line in requirements.splitlines()
    ), "yt-dlp[default] does not install curl_cffi browser impersonation"


def test_qa_build_collects_curl_cffi_and_has_separate_name():
    build = (ROOT / "build_tiktok_qa.bat").read_text(encoding="utf-8").lower()
    assert "--collect-all curl_cffi" in build
    assert "--name socialclip-tiktok-qa" in build
    assert "--name socialclip-tiktok-qa-cli" in build
    assert "cli.py" in build
