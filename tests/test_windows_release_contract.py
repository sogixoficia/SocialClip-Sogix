"""Contract for the Windows-only GitHub release gate."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_sogix_version_is_bumped():
    version = (ROOT / "core/version.py").read_text(encoding="utf-8")
    assert '__version__ = "0.15.7"' in version


def test_release_is_windows_only_and_collects_tiktok_backend():
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert '"sogix-v*"' in workflow
    assert "macos-latest" not in workflow
    assert "ubuntu-latest" not in workflow.split("  release:", 1)[0]
    assert workflow.count("--collect-all curl_cffi") >= 2
    assert "python -m pytest -q" in workflow
    assert "sha256sum" in workflow
    assert "SocialClip-Sogix-Setup.exe" in workflow
    assert "Inno Setup" in workflow
    assert "imageio-ffmpeg" in workflow
    assert "deno" in workflow


def test_installer_preserves_existing_state_and_shortcut():
    script = (ROOT / "installer/SocialClip.iss").read_text(encoding="utf-8")
    assert "PrivilegesRequired=lowest" in script
    assert "{localappdata}\\Programs\\SocialClip" in script
    assert "SocialClip.previous.exe" in script
    assert "DeinitializeSetup" in script
    assert "ewWaitUntilTerminated" in script
    assert "HealthExitCode <> 0" in script
    assert "{autodesktop}\\SocialClip Downloader" in script
    assert "{app}\\SocialClip.exe" in script
    assert "AppData\\Local\\SocialClip Downloader" not in script


def test_ci_accepts_sogix_version_tag():
    workflow = (ROOT / ".github/workflows/python-package.yml").read_text(encoding="utf-8")
    assert "sogix-v$version" in workflow
    assert 'python-version: ["3.11", "3.12"]' in workflow
