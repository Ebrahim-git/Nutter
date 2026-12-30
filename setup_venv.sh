#!/usr/bin/env bash

set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$ROOT_DIR/venv-build"
PYTHON="${PYTHON:-python3}"

fail() {
    echo
    echo "[Nutter] ERROR: $1" >&2
    exit 1
}

echo "[Nutter] Checking build dependencies..."

command -v meson >/dev/null 2>&1 ||
    fail "Meson was not found."
command -v ninja >/dev/null 2>&1 ||
    fail "Ninja was not found."

# 1. Check Python itself.
command -v "$PYTHON" >/dev/null 2>&1 ||
    fail "Python was not found. Install Python 3."

"$PYTHON" --version ||
    fail "Python could not be executed."

# 2. Check the C compiler.
command -v cc >/dev/null 2>&1 ||
    fail "No C compiler found. Install build-essential."

# 3. Check Python development headers.
PY_INCLUDE="$("$PYTHON" -c \
    'import sysconfig; print(sysconfig.get_path("include"))')"

[[ -f "$PY_INCLUDE/Python.h" ]] ||
    fail "Python.h is missing. Install the matching Python development package (python3-dev on Debian)."

# 4. Check PyGObject and required typelibs.
"$PYTHON" - <<'PY' || fail "GTK3/WebKit2GTK Python bindings or typelibs are missing. Install python3-gi, gir1.2-gtk-3.0 and gir1.2-webkit2-4.1."
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")

from gi.repository import Gtk, WebKit2
PY

# 5. Check that venv AND pip can actually be created.
PROBE_DIR="$(mktemp -d)"
trap 'rm -rf "$PROBE_DIR"' EXIT

"$PYTHON" -m venv --system-site-packages "$PROBE_DIR/test" \
    >/dev/null 2>&1 ||
    fail "Python venv could not be created. Install python3-venv."

"$PROBE_DIR/test/bin/python" -m pip --version \
    >/dev/null 2>&1 ||
    fail "pip could not be bootstrapped inside the venv. Check your python3-venv installation."

echo "[Nutter] System build dependencies passed."

# 6. Check for an existing build environment.
if [[ -e "$VENV_DIR" && ! -x "$VENV_DIR/bin/python" ]]; then
    fail "venv-build exists but is incomplete. Remove it and rerun this script."
fi

# 7. Create the actual build environment.
if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    echo "[Nutter] Creating build virtual environment..."

    "$PYTHON" -m venv --system-site-packages "$VENV_DIR" ||
        fail "Could not create venv-build."
fi

VENV_PYTHON="$VENV_DIR/bin/python"

# 8. Verify pip inside the actual environment.
"$VENV_PYTHON" -m pip --version \
    >/dev/null 2>&1 ||
    fail "pip is unavailable inside venv-build."

# 9. Verify the system GTK bindings are visible inside the venv.
"$VENV_PYTHON" -c \
    'import gi; gi.require_version("Gtk","3.0"); gi.require_version("WebKit2","4.1")' ||
    fail "The build venv cannot access the system PyGObject bindings."

# 10. Install Python build tools.
echo "[Nutter] Installing Python build dependencies..."

"$VENV_PYTHON" -m pip install --ignore-installed \
    -r "$ROOT_DIR/requirements-build.txt"

# 11. Check installed tools.
meson --version
ninja --version
"$VENV_PYTHON" -m nuitka --version

# 12. Optional tooling.
if ! command -v patchelf >/dev/null 2>&1; then
    echo "[Nutter] WARNING: patchelf was not found."
    echo "[Nutter] Consider installing it for ELF handling."
fi

echo
echo "[Nutter] Build environment successfully configured."
echo "[Nutter] Python: $VENV_PYTHON"
echo "[Nutter] Meson:  $(command -v meson)"
echo "[Nutter] Ninja:  $(command -v ninja)"
echo "[Nutter] Nuitka: $VENV_PYTHON -m nuitka"
