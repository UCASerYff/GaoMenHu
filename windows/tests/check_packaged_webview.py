"""Verify the frozen launcher contains WebView2 and no alternate browser backend."""

import argparse
from pathlib import Path

import pefile
from PyInstaller.archive.readers import CArchiveReader


EDGE_BACKENDS = {"webview.platforms.edgechromium", "webview.platforms.winforms"}
EDGE_LOADER = "webview/lib/runtimes/win-x64/native/WebView2Loader.dll"
EDGE_LIBRARIES = {
    "webview/lib/Microsoft.Web.WebView2.Core.dll",
    "webview/lib/Microsoft.Web.WebView2.WinForms.dll",
    EDGE_LOADER,
}
CLR_LOADER = "clr_loader/ffi/dlls/amd64/ClrLoader.dll"
BRIDGE_FILES = {
    "webview/js/api.js", "webview/js/customize.js", "webview/js/finish.js", "webview/js/state.js",
    "webview/js/lib/dom_json.js", "webview/js/lib/polyfill.js", "pythonnet/runtime/Python.Runtime.dll",
}


def check_packaged_webview(executable):
    archive = CArchiveReader(str(executable))
    pyz = next(name for name, record in archive.toc.items() if record[-1] == "z")
    modules = archive.open_embedded_archive(pyz).toc
    backends = {name for name in modules if name.startswith("webview.platforms.")}
    if backends != EDGE_BACKENDS:
        raise ValueError(f"Expected only the WinForms and Edge Chromium backends, found {sorted(backends)}")

    resources = executable.parent / "_internal"
    disk = {path.relative_to(resources).as_posix() for path in resources.rglob("*") if path.is_file()}
    embedded = {name.replace("\\", "/") for name in archive.toc}
    names = disk | embedded
    libraries = {name for name in names if name.startswith("webview/lib/")}
    edge_loaders = {name for name in names if name.rsplit("/", 1)[-1].casefold() == "webview2loader.dll"}
    clr_loaders = {name for name in names if name.rsplit("/", 1)[-1].casefold() == "clrloader.dll"}
    if (libraries != EDGE_LIBRARIES or edge_loaders != {EDGE_LOADER}
            or any(name.startswith("webview/platforms/") or "webbrowserinterop" in name.casefold() for name in names)):
        raise ValueError(f"Expected only the x64 WebView2 redistributables, found {sorted(libraries)}")
    if clr_loaders != {CLR_LOADER}:
        raise ValueError(f"Expected one x64 .NET Framework loader, found {sorted(clr_loaders)}")

    required = BRIDGE_FILES | EDGE_LIBRARIES | {CLR_LOADER}
    if missing := required - disk:
        raise ValueError(f"Missing on-disk WebView2 and .NET framework resources: {sorted(missing)}")
    for path in (executable, resources / EDGE_LOADER, resources / CLR_LOADER):
        with pefile.PE(str(path), fast_load=True) as binary:
            if binary.FILE_HEADER.Machine != pefile.MACHINE_TYPE["IMAGE_FILE_MACHINE_AMD64"]:
                raise ValueError(f"Expected an AMD64 PE: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    args = parser.parse_args()
    check_packaged_webview(args.executable)
    print(f"{args.executable.name}: verified only WebView2, with AMD64 WebView2 and .NET Framework loaders")
