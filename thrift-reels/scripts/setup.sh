#!/usr/bin/env bash
# One-time setup per workspace. Safe to re-run.
set -e
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
export PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
WORK_KIT="${SFW_KIT_WORK:-$HOME/thrift-kit}"
# skill folders can be read-only: run the kit from a writable copy
mkdir -p "$WORK_KIT"
cp -r "$SKILL/kit/." "$WORK_KIT/"
if [ ! -d "$WORK_KIT/node_modules/playwright" ]; then
  (cd "$WORK_KIT" && npm install --no-audit --no-fund --omit=optional playwright@1.65.2 >/dev/null)
fi
python3 -c "import cv2, PIL, numpy" 2>/dev/null || pip install --break-system-packages -q opencv-python-headless pillow numpy
command -v ffmpeg >/dev/null || (apt-get install -y -qq ffmpeg >/dev/null 2>&1 || pip install --break-system-packages -q imageio-ffmpeg)
CH="$(command -v google-chrome || command -v chromium || ls /opt/pw-browsers/chromium-*/chrome-linux/chrome 2>/dev/null | head -1)"
echo "export CHROME_PATH=$CH"
echo "export SFW_KIT=$WORK_KIT"
echo "setup ok (kit at $WORK_KIT)"
