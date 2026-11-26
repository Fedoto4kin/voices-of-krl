#!/usr/bin/env bash
# Voices of KRL launcher.
#   bash run.sh           — быстрый старт (без pip/dpkg, если venv уже готов)
#   bash run.sh --setup   — полная проверка системных пакетов и установка зависимостей

set -e
cd "$(dirname "$0")"

SETUP=0
if [[ "${1:-}" == "--setup" ]]; then
    SETUP=1
fi

REQUIRED_LIBS=(
    libxcb-cursor0
    libxcb-xinerama0
    libxcb-xinput0
    libxcb-render-util0
    libxcb-icccm4
    libxcb-image0
    libxcb-keysyms1
    libxcb-randr0
    libxcb-shape0
    libxcb-xfixes0
    libxkbcommon-x11-0
    libglu1-mesa
)

VERSION="0.0.0"
if [[ -f VERSION ]]; then
    VERSION="$(tr -d '[:space:]' < VERSION)"
fi

check_system_deps() {
    echo "Checking system dependencies..."
    MISSING=()
    for LIB in "${REQUIRED_LIBS[@]}"; do
        dpkg -s "$LIB" &> /dev/null || MISSING+=("$LIB")
    done

    if [ ${#MISSING[@]} -ne 0 ]; then
        echo "Missing system packages:"
        for LIB in "${MISSING[@]}"; do
            echo "  - $LIB"
        done
        echo ""
        echo "Install them with:"
        echo "sudo apt install ${MISSING[*]}"
        exit 1
    fi
    echo "All system dependencies are installed."
}

ensure_python() {
    if ! command -v python3 &> /dev/null; then
        echo "Python3 not found. Please install Python 3.10+"
        exit 1
    fi
}

install_python_deps() {
    echo "Installing Python dependencies..."
    pip install --upgrade pip
    if [[ -f requirements.txt ]]; then
        pip install -r requirements.txt
        sha256sum requirements.txt | awk '{print $1}' > venv/.deps_hash
    fi
}

deps_outdated() {
    [[ ! -f requirements.txt ]] && return 1
    [[ ! -f venv/.deps_hash ]] && return 0
    local current
    current="$(sha256sum requirements.txt | awk '{print $1}')"
    [[ "$(cat venv/.deps_hash)" != "$current" ]]
}

# --- bootstrap ---
ensure_python

if [[ ! -d venv ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    SETUP=1
fi

# shellcheck disable=SC1091
source venv/bin/activate

if [[ "$SETUP" -eq 1 ]]; then
    check_system_deps
    install_python_deps
elif deps_outdated; then
    echo "requirements.txt changed — updating dependencies..."
    install_python_deps
fi

echo "Starting Voices of KRL v${VERSION}..."
python3 -m src.main
