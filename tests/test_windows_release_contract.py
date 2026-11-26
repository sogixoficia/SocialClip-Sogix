"""Contract for the Windows-only GitHub release gate."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_sogix_version_is_bumped():
    version = (ROOT / "core/version.py").read_text(encoding="utf-8")
    assert '__version__ = "0.15.2"' in version


def test_release_is_windows_only_and_collects_tiktok_backend():
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert '"sogix-v*"' in workflow
    assert "macos-latest" not in workflow
    assert "ubuntu-latest" not in workflow.split("  release:", 1)[0]
    assert workflow.count("--collect-all curl_cffi") >= 2
    assert "python -m pytest -q" in workflow
    assert "sha256sum" in workflow
    assert "imageio-ffmpeg" in workflow
    assert "deno" in workflow
    assert "bundled/ffprobe.exe" in workflow
    assert workflow.count('--add-binary "bundled/ffprobe.exe:."') == 2
    assert "branches:" in workflow
    assert "Smoke packaged CLI" in workflow
    assert "pyi-archive_viewer" in workflow
    assert "SocialClip-Sogix-Windows-${{ github.sha }}" in workflow
    assert "if: startsWith(github.ref, 'refs/tags/')" in workflow


def test_ci_accepts_sogix_version_tag():
    workflow = (ROOT / ".github/workflows/python-package.yml").read_text(encoding="utf-8")
    assert "sogix-v$version" in workflow
    assert 'python-version: ["3.11", "3.12"]' in workflow
