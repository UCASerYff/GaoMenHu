import ctypes
import sys
from types import SimpleNamespace

import pytest

from gaomenhu import desktop
from gaomenhu.errors import WebView2Unavailable


@pytest.mark.parametrize("runtime_available", [True, False])
def test_x64_loader_probe_handles_available_and_missing_runtime(monkeypatch, tmp_path, runtime_available):
    loader_path = tmp_path / desktop.WEBVIEW2_LOADER
    version = ctypes.create_unicode_buffer("125.0.2420.3")
    freed = []

    def probe(path, result):
        assert path is None
        if not runtime_available:
            return -2147024894
        ctypes.cast(result, ctypes.POINTER(ctypes.c_void_p))[0] = ctypes.addressof(version)
        return 0

    def free(pointer):
        freed.append(pointer.value)

    def library(path):
        if path == "ole32":
            return SimpleNamespace(CoTaskMemFree=free)
        assert path == str(loader_path)
        return SimpleNamespace(GetAvailableCoreWebView2BrowserVersionString=probe)

    monkeypatch.setattr(desktop.ctypes, "WinDLL", library, raising=False)
    if runtime_available:
        assert desktop.installed_webview2_version(loader_path) == "125.0.2420.3"
        assert freed == [ctypes.addressof(version)]
    else:
        with pytest.raises(WebView2Unavailable, match="Evergreen Runtime"):
            desktop.installed_webview2_version(loader_path)
        assert freed == []


@pytest.mark.parametrize("renderer", [None, "mshtml", "edgechromium"])
def test_desktop_probes_before_import_and_only_accepts_edgechromium(monkeypatch, tmp_path, renderer):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    fallback = "webview.platforms.mshtml"
    monkeypatch.setitem(sys.modules, fallback, object())
    del sys.modules[fallback]
    calls = []

    def probe(path):
        assert path == tmp_path / "webview" / desktop.WEBVIEW2_LOADER
        calls.append("probe")
        return "125.0.2420.3" if renderer else ""

    def initialize(selected):
        assert selected == "edgechromium"
        assert fallback in sys.modules and sys.modules[fallback] is None
        calls.append("initialize")
        return SimpleNamespace(renderer=renderer)

    webview = SimpleNamespace()
    monkeypatch.setitem(sys.modules, "webview", webview)
    monkeypatch.setitem(sys.modules, "webview.guilib", SimpleNamespace(initialize=initialize))
    monkeypatch.setattr(desktop, "installed_webview2_version", probe)
    if renderer == "edgechromium":
        assert desktop.require_webview2() is webview
    else:
        with pytest.raises(WebView2Unavailable, match="Evergreen Runtime"):
            desktop.require_webview2()
    assert calls == (["probe", "initialize"] if renderer else ["probe"])


def test_webview_without_loaded_page_does_not_start_tray_or_show():
    app = desktop.Desktop(SimpleNamespace(service=None, port=1234))
    calls = []
    app.webview = SimpleNamespace(renderer="edgechromium")
    app.windows["/"] = SimpleNamespace(events=SimpleNamespace(loaded=SimpleNamespace(wait=lambda _: False)),
                                         show=lambda: calls.append("show"))
    app._destroy_windows = lambda: calls.append("destroy")
    app._after_start()
    assert calls == ["destroy"]
    assert not app.ready.is_set()
