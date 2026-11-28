"""Freeze pywebview's JavaScript bridge and x64 WebView2 redistributables."""

from pathlib import Path

from PyInstaller.utils.hooks import copy_metadata, get_package_paths


_, package_path = get_package_paths("webview")
package = Path(package_path)
loader_directory = "lib/runtimes/win-x64/native"

datas = [(str(package / "js"), "webview/js"), *copy_metadata("pywebview")]
binaries = [
    (str(package / "lib" / name), "webview/lib")
    for name in ("Microsoft.Web.WebView2.Core.dll", "Microsoft.Web.WebView2.WinForms.dll")
]
binaries.append((str(package / loader_directory / "WebView2Loader.dll"), f"webview/{loader_directory}"))
hiddenimports = ["webview.platforms.winforms", "webview.platforms.edgechromium"]
