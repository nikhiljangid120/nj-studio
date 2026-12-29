# Troubleshooting NJ Studio

Run these checks from the repository root. For installation commands, see the [setup guide](setup.md).

## FFmpeg is missing

If a render reports `ffmpeg: command not found` or `FileNotFoundError`, check which executable the shell finds.

| Windows PowerShell | macOS and Linux |
| --- | --- |
| `Get-Command ffmpeg` | `command -v ffmpeg` |

If neither finds an executable on your platform, install FFmpeg using the setup guide. If it is already installed, add the directory containing the executable to your PATH and restart the terminal or editor that launches NJ Studio. Run `ffmpeg -version` in that same terminal before retrying.

## Node or TypeScript reports a version error

Run `node -v` and `npm -v`. The setup guide requires Node 18 or newer. CI uses Node 20. If you switched Node versions, reopen the terminal and check again.

For the Hello Short example, use the dependencies pinned in its lockfile. These commands work in PowerShell and Unix shells.

```sh
cd examples/hello-short
npm ci
npm exec -- tsc --version
npm run check
```

Run the check from this directory so it uses the example's TypeScript configuration and local compiler. Return to the repository root before the Python checks.

## Python cannot import pytest or engine

Use Python 3.10 or later. CI uses Python 3.12. Create a virtual environment once and invoke its interpreter directly so installation and testing use the same Python.

Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests/
```

macOS and Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest tests/
```

For `No module named 'engine'`, check that the current directory contains both `engine/` and `tests/`. Running `python -m pytest` from there puts the repository on the import path.

## Assets or cache files appear in the wrong directory

NJ Studio defaults to the repository root. `NJ_STUDIO_ROOT` overrides that location for assets and cache files. Relative paths depend on the launch directory. Use an absolute path and check the resolved root before rendering.

Windows PowerShell

```powershell
$env:NJ_STUDIO_ROOT = (Get-Location).Path
python -c "from engine.paths import get_root; print(get_root())"
Remove-Item Env:NJ_STUDIO_ROOT
```

macOS and Linux

```sh
export NJ_STUDIO_ROOT="$PWD"
python3 -c "from engine.paths import get_root; print(get_root())"
unset NJ_STUDIO_ROOT
```

The last command restores the default for subsequent runs in the current shell. Check the [assets layout](../assets/README.md) under the resolved root.
