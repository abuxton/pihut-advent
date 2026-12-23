#!/usr/bin/env bash
# say.sh – type a message, save it on the Pico, and scroll it on the Day 12 LCD.
#   ./let-it-glow/day12.5/say.sh                         asks you for the message
#   ./let-it-glow/day12.5/say.sh "Merry Christmas /tree"  uses this one
#   ./let-it-glow/day12.5/say.sh --emoticons             lists the /words
#   ./let-it-glow/day12.5/say.sh --save-only "..."       save it and restart the Pico (for main.py)
#   ./let-it-glow/day12.5/say.sh --dry-run "..."         show what it would do, do nothing
set -euo pipefail
cd "$(dirname "$0")/../.."

DAY="let-it-glow/day12.5"
MPR=".venv/bin/python -m mpremote"
DRY_RUN="false"
SAVE_ONLY="false"

log_info()    { echo "ℹ $*"; }
log_success() { echo "✓ $*"; }
log_warn()    { echo "⚠ $*" >&2; }
log_error()   { echo "✗ $*" >&2; }

emoticons() {
  echo "Emoticons: type the /word and it becomes a picture on the LCD"
  grep -oE '^    "[a-z]+":' "$DAY/scroller.py" | tr -d ' ":' | sed 's|^|  /|'
  echo "  /gift = /present, /snowflake = /snow, // = a plain /"
  echo "Split the rows with |, e.g.  Merry Christmas /tree|from the Pico /smile"
}

usage() { sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help)      usage; exit 0 ;;
    -e|--emoticons) emoticons; exit 0 ;;
    --save-only)    SAVE_ONLY="true"; shift ;;
    --dry-run)      DRY_RUN="true"; shift ;;
    --)             shift; break ;;
    -*)             log_error "Unknown option: $1"; usage >&2; exit 1 ;;
    *)              break ;;
  esac
done

text="$*"
if [ -z "$text" ]; then
  emoticons
  echo
  read -r -p "Your message: " text
fi
[ -n "$text" ] || { log_error "No message, nothing to do"; exit 1; }

if [ "$SAVE_ONLY" = "true" ]; then
  run=(+ reset)                        # restart: main.py, if it's installed, reads the new message
else
  run=(+ run "$DAY/scroller.py")
fi

if [ "$DRY_RUN" = "true" ]; then
  log_info "[DRY-RUN] Would write to $DAY/message.txt: $text"
  log_info "[DRY-RUN] Would execute: $MPR cp $DAY/message.txt :message.txt ${run[*]}"
  exit 0
fi

if pgrep -f "mpremote" >/dev/null 2>&1; then
  log_warn "Something else is using mpremote: only one thing can talk to the Pico at a time"
fi

printf '%s\n' "$text" > "$DAY/message.txt"
log_success "Saved: $text"
log_info "Copying it to the Pico as message.txt (BOOTSEL or Ctrl+C stops the scroll)"
$MPR cp "$DAY/message.txt" :message.txt "${run[@]}"
