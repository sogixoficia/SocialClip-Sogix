from utils.ui_helpers import collect_video_urls


def test_four_fields_accept_distinct_reels():
    inputs = [
        "https://www.instagram.com/reel/AAAA/",
        "https://www.instagram.com/reel/BBBB/",
        "https://www.instagram.com/reel/CCCC/",
        "https://www.instagram.com/reel/DDDD/",
    ]
    assert collect_video_urls(inputs) == (inputs, [])


def test_four_fields_reject_duplicates_invalid_and_profiles():
    inputs = [
        "https://www.instagram.com/reel/AAAA/",
        "https://www.instagram.com/reel/AAAA/",
        "not a url",
        "https://www.instagram.com/example/",
    ]
    accepted, rejected = collect_video_urls(inputs)
    assert accepted == [inputs[0]]
    assert len(rejected) == 3


def test_four_fields_skip_blank_entries():
    assert collect_video_urls(["", "  ", "https://www.instagram.com/reel/X/", ""]) == (
        ["https://www.instagram.com/reel/X/"], []
    )


def test_four_fields_allow_other_supported_video_sites():
    generic = "https://example.com/watch/123"
    assert collect_video_urls([generic]) == ([generic], [])


def test_download_tab_exposes_four_numbered_fields_and_emits_batch(monkeypatch, tmp_path):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt5 import QtWidgets
    from ui.single_tab import SingleTab

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    tab = SingleTab({"path": ""})
    tab.save_dir_input.setText(str(tmp_path))
    urls = ["https://www.instagram.com/reel/%04d/" % i for i in range(4)]
    for widget, url in zip([tab.url_input] + tab.extra_url_inputs, urls):
        widget.setText(url)
    seen = []
    tab.batch_requested.connect(lambda items, options: seen.append((items, options)))
    tab.on_download_four()
    assert len(tab.extra_url_inputs) == 3
    assert tab.url_input.accessibleName() == "Video URL"
    assert [item.accessibleName() for item in tab.extra_url_inputs] == [
        "Video URL 2", "Video URL 3", "Video URL 4"
    ]
    assert len(seen) == 1
    assert seen[0][0] == urls
    assert seen[0][1]["outtmpl"].startswith(str(tmp_path))
    tab.close()
    assert app is not None


def test_primary_download_routes_multiple_filled_fields_to_queue(tmp_path):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt5 import QtWidgets
    from ui.single_tab import SingleTab

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    tab = SingleTab({"path": ""})
    tab.save_dir_input.setText(str(tmp_path))
    urls = ["https://www.instagram.com/reel/AAAA/",
            "https://www.instagram.com/reel/BBBB/"]
    tab.url_input.setText(urls[0])
    tab.extra_url_inputs[0].setText(urls[1])
    emitted = []
    tab.batch_requested.connect(lambda items, options: emitted.append(items))
    tab.on_download()
    assert emitted == [urls]
    assert not hasattr(tab, "four_download_btn")
    tab.close()
    assert app is not None


def test_primary_download_keeps_single_video_flow_without_extra_fields():
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt5 import QtWidgets
    from ui.single_tab import SingleTab

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    tab = SingleTab({"path": ""})
    tab.url_input.setText("https://www.instagram.com/reel/AAAA/")
    emitted = []
    tab.batch_requested.connect(lambda items, options: emitted.append(items))
    tab.on_download()
    assert emitted == []
    assert tab.worker is None
    tab.close()
    assert app is not None
