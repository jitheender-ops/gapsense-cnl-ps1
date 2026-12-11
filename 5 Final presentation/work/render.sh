#!/bin/zsh
# Build, validate, export PDF with Keynote, rasterize pages into render/.
set -e
W="${0:A:h}"; F="${W:h}"
cd "$W"
NODE_PATH=./node_modules node build_deck.js
SK="/Users/jitheendermanapuram/Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/4cfe4ca7-8b81-4ffa-aac7-3f09bacc4117/a27c806c-c24d-4ce6-b004-b65617f1419f/skills/pptx/scripts"
uv run -q --with python-pptx --with defusedxml --with lxml python "$SK/office/validate.py" "$F/GapSense_Panel_Aurelius.pptx"
rm -f "$F/GapSense_Panel_Aurelius.pdf"
open -g -b com.apple.Keynote
osascript <<OSA
delay 8
tell application id "com.apple.Keynote"
  set d to open POSIX file "$F/GapSense_Panel_Aurelius.pptx"
  export d to POSIX file "$F/GapSense_Panel_Aurelius.pdf" as PDF
  close d saving no
end tell
OSA
rm -rf render && mkdir render
pdftoppm -r 80 -png "$F/GapSense_Panel_Aurelius.pdf" render/p
ls render
