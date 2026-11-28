"""Freeze only the x64 native bridge used by Python.NET's .NET Framework host."""

from pathlib import Path

from PyInstaller.utils.hooks import get_package_paths


_, package_path = get_package_paths("clr_loader")
native_directory = "ffi/dlls/amd64"
binaries = [(str(Path(package_path) / native_directory / "ClrLoader.dll"), f"clr_loader/{native_directory}")]
