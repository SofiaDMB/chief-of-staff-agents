#!/bin/zsh
# Weekly PR run (PR helper). launchd fires it on Wednesdays (example label com.example.pr-weekly).
# Headless claude with an allowlist. Gmail: main account read-only; outreach account only through gmail2.py (draft-only). No LinkedIn.

# ---- config ----
AGENTS_DIR="${AGENTS_DIR:-$HOME/agents}"
CLAUDE_BIN="${CLAUDE_BIN:-$(command -v claude)}"
RUN_WEEKDAY="${RUN_WEEKDAY:-3}"   # 1 = Monday ... 7 = Sunday
# ----------------

cd "$AGENTS_DIR" || exit 1
BASE="$AGENTS_DIR/pr"
DATE=$(date +%F)
mkdir -p "$BASE/weekly" "$BASE/logs" "$BASE/pitches/$DATE"
# Run day only (launchd can fire late after a wake), once per day.
[[ $(date +%u) -ne $RUN_WEEKDAY ]] && exit 0
[[ -f "$BASE/weekly/$DATE.md" ]] && exit 0
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=10800000
unset CLAUDECODE
G="$AGENTS_DIR/tools/gmail-outreach/gmail2.py"
/usr/bin/caffeinate -i -s "$CLAUDE_BIN" -p "Today is $DATE. You are the owner's PR helper. Run the weekly PR run: read $BASE/RUN.md and follow it exactly until its 'Done means' list is true." \
  --permission-mode dontAsk \
  --allowedTools \
    "Read" "Write" "Edit" "Glob" "Grep" "WebSearch" "WebFetch" "Skill" \
    "mcp__claude_ai_Gmail__search_threads" "mcp__claude_ai_Gmail__get_thread" "mcp__claude_ai_Gmail__list_drafts" \
    "Bash(python3 -I $G search:*)" "Bash(python3 -I $G thread:*)" "Bash(python3 -I $G list_drafts:*)" "Bash(python3 -I $G get_draft:*)" "Bash(python3 -I $G create_draft:*)" \
    "Bash(python3 -I $AGENTS_DIR/tools/email-finder/find_email.py:*)" \
  --disallowedTools \
    "WebFetch(domain:linkedin.com)" "WebFetch(domain:www.linkedin.com)" \
    "mcp__claude_ai_Gmail__send_message" "mcp__claude_ai_Gmail__reply" "mcp__claude_ai_Gmail__forward" \
  >> "$BASE/logs/$DATE.log" 2>&1
