import os

from core.download import download_one
from core.manifest import DownloadResult


def test_repeated_download_keeps_old_file_and_numbers_new_one(monkeypatch, tmp_path):
    old = tmp_path / 'Video by hanedafz_h264.mp4'
    old.write_bytes(b'original')

    def fake_run(url, outtmpl, *args, **kwargs):
        staged = os.path.join(os.path.dirname(outtmpl), old.name)
        with open(staged, 'wb') as f:
            f.write(b'new video')
        return DownloadResult(status='ok', url=url, platform='Instagram',
                              title='Video by hanedafz', path=staged, extension='mp4')

    monkeypatch.setattr('core.download._run_download', fake_run)
    first = download_one('https://instagram.com/reel/a', str(tmp_path / '%(title)s.%(ext)s'), 'MP4', False, None)
    second = download_one('https://instagram.com/reel/a', str(tmp_path / '%(title)s.%(ext)s'), 'MP4', False, None)
    assert old.read_bytes() == b'original'
    assert os.path.basename(first.path) == 'Video by hanedafz_h264_001.mp4'
    assert os.path.basename(second.path) == 'Video by hanedafz_h264_002.mp4'
    assert os.path.isfile(first.path) and os.path.isfile(second.path)


def test_parallel_downloads_never_share_destination(monkeypatch, tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    def fake_run(url, outtmpl, *args, **kwargs):
        staged = os.path.join(os.path.dirname(outtmpl), 'same.mp4')
        with open(staged, 'wb') as f:
            f.write(url.encode())
        return DownloadResult(status='ok', url=url, platform='Instagram',
                              title='same', path=staged, extension='mp4')

    monkeypatch.setattr('core.download._run_download', fake_run)
    def run(i):
        return download_one(str(i), str(tmp_path / '%(title)s.%(ext)s'), 'MP4', False, None)
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(run, range(12)))
    assert all(x.status == 'ok' for x in results)
    assert len({x.path for x in results}) == 12
    assert {open(x.path, 'rb').read() for x in results} == {str(i).encode() for i in range(12)}
