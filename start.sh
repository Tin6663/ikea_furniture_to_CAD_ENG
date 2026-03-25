#!/bin/bash
# ============================================================
# IKEA furniture parametric design system - Start the script with one click（macOS / Linux）
# How to use: bash start.sh
# ============================================================

set -e

PYTHON=""
PIP=""

# ── 1. Detection Python ───────────────────────────────────────────
for cmd in python3 python; do
    if command -v "$cmd" &>/dev/null; then
        VER=$("$cmd" -c "import sys; print(sys.version_info.major)")
        if [ "$VER" = "3" ]; then
            PYTHON="$cmd"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    echo "❌ not found Python 3，Please install first Python 3.9+ (https://python.org)"
    exit 1
fi

echo "✅ Python: $($PYTHON --version)"

# ── 2. Detection pip ──────────────────────────────────────────────
for cmd in pip3 pip; do
    if command -v "$cmd" &>/dev/null; then
        PIP="$cmd"
        break
    fi
done

if [ -z "$PIP" ]; then
    PIP="$PYTHON -m pip"
fi

# ── 3. Install dependencies ──────────────────────────────────────────────
echo ""
echo "📦 Checking and installing dependent libraries（Slow first run，About 2-5 minutes）..."
$PIP install -q zhipuai pydantic streamlit pandas requests httpx python-dotenv Jinja2 sniffio anyio cadquery 2>&1 | grep -E "(Successfully|already|ERROR|error)" || true
echo "✅ Dependency installation completed"

# ── 4. Initialize database ──────────────────────────────────────────
echo ""
echo "🗄️  Initializing IKEA parts database..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
$PYTHON data/init_db.py
echo "✅ Database ready"

# ── 5. start up WebUI ────────────────────────────────────────────
echo ""
echo "🚀 Starting WebUI..."
echo "   Browser access: http://localhost:8501"
echo "   according to Ctrl+C Stop service"
echo ""

# try to find streamlit executable file
STREAMLIT=""
for candidate in \
    "$($PYTHON -m site --user-base)/bin/streamlit" \
    "$(dirname $($PYTHON -c 'import sys; print(sys.executable)'))/streamlit" \
    "streamlit"; do
    if command -v "$candidate" &>/dev/null 2>&1; then
        STREAMLIT="$candidate"
        break
    fi
done

if [ -z "$STREAMLIT" ]; then
    # reveal all the details：use python -m streamlit
    $PYTHON -m streamlit run app.py --server.port 8501
else
    "$STREAMLIT" run app.py --server.port 8501
fi
