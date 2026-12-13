import os
import re
import subprocess
import sys
from urllib.parse import urlsplit

from utils.proc import no_window_kwargs

_SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*://", re.IGNORECASE)
_HOSTISH = re.compile(r"^[\w-]+(\.[\w-]+)+(/\S*)?$")


def looks_like_url(text: str) -> bool:
    text = (text or "").strip()
    if not text:
        return False
    if any(c.isspace() for c in text) or "\\" in text:
        return False
    try:
        parsed = urlsplit(text if _SCHEME.match(text) else "https://" + text)
        host = parsed.hostname or ""
        if parsed.scheme not in ("http", "https") or parsed.username or parsed.password:
            return False
        if parsed.port not in (None, 80, 443):
            return False
        if not re.fullmatch(r"[a-zA-Z0-9-]+(?:\\.[a-zA-Z0-9-]+)+", host):
            return False
        if re.search(r"https?$", host, re.IGNORECASE):
            return False
        if "instagram" in host and not (host == "instagram.com" or host.endswith(".instagram.com")):
            return False
        return True
    except ValueError:
        return False


def collect_video_urls(fields):
    """Validate up to four individual video fields, preserving their order."""
    from sites.collections import classify_url

    urls, rejected, seen = [], [], set()
    for raw in list(fields)[:4]:
        url = (raw or "").strip()
        if not url:
            continue
        key = url.rstrip("/").lower()
        if key in seen or not looks_like_url(url) or classify_url(url) == "collection":
            rejected.append(url)
            continue
        seen.add(key)
        urls.append(url)
    return urls, rejected


def reveal_command(path: str, platform: str = None) -> list:
    """Build the command that reveals `path` in the OS file manager.

    `path` may be a file (select it) or a directory (open it).
    """
    platform = platform or sys.platform
    is_dir = os.path.isdir(path)
    if platform.startswith("win"):
        native = path.replace("/", "\\")
        if is_dir:
            return ["explorer", '"{}"'.format(native)]
        # explorer.exe parses its OWN argument line, not argv, so an unquoted
        # /select,<path> (especially with spaces) silently opens the default
        # folder (Documents) instead of selecting the file. Quote it.
        return ["explorer", '/select,"{}"'.format(native)]
    if platform == "darwin":
        return ["open", "-R", path]
    # Linux: xdg-open opens a directory directly; for a file, open its parent.
    return ["xdg-open", path if is_dir else os.path.dirname(path)]


def reveal_shell_string(path: str, platform: str = None):
    """The Windows reveal command as ONE command-line string, or None.

    explorer.exe parses a single raw command line rather than argv. Passing a
    pre-quoted argv element (``["explorer", '/select,"C:\\..."']``) is misread
    and opens the default folder (Documents) instead of selecting the file.
    Passing the whole command as one string -- ``explorer /select,"C:\\..."`` --
    works. Verified on Windows; returns None on other platforms, which use the
    argv form from ``reveal_command``.
    """
    platform = platform or sys.platform
    if not platform.startswith("win"):
        return None
    native = path.replace("/", "\\")
    if os.path.isdir(path):
        return 'explorer "{}"'.format(native)
    return 'explorer /select,"{}"'.format(native)


def reveal_in_folder(path: str) -> None:
    """Reveal `path` in the file manager.

    If the file no longer exists, open its containing folder instead, so the
    user never lands in an unrelated default directory.
    """
    if path and not os.path.exists(path):
        parent = os.path.dirname(path)
        if parent and os.path.isdir(parent):
            path = parent
    try:
        shell_string = reveal_shell_string(path)
        if shell_string is not None:
            # Windows: one command string, or explorer opens the default folder.
            subprocess.run(shell_string, shell=True, check=False,
                           **no_window_kwargs())
        else:
            subprocess.run(reveal_command(path), check=False,
                           **no_window_kwargs())
    except Exception:
        pass


def open_command(path: str, platform: str = None) -> list:
    """The command that opens `path` in the OS default application."""
    platform = platform or sys.platform
    if platform.startswith("win"):
        # `start` is a cmd builtin; the empty "" is the window-title slot, or a
        # quoted path would be swallowed as the title.
        return ["cmd", "/c", "start", "", path]
    if platform == "darwin":
        return ["open", path]
    return ["xdg-open", path]


def open_file(path: str) -> bool:
    """Open a file with the OS default application. False on any failure.

    A directory or a missing path is refused: this is for playing a download,
    not for browsing.
    """
    if not path or not os.path.isfile(path):
        return False
    try:
        if sys.platform == "win32":
            os.startfile(path)          # noqa: S606  (Windows-only API)
        else:
            subprocess.Popen(open_command(path), **no_window_kwargs())
        return True
    except Exception:
        return False
