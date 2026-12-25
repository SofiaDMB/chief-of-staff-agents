#!/bin/zsh
# Daily outreach run. Triggered by launchd (example: 06:00, label com.example.daily-outreach).
# Runs headless with an allowlist; anything not listed is refused. Gmail send/reply/forward are blocked.

# ---- config (set these in your environment or edit the defaults) ----
AGENTS_DIR="${AGENTS_DIR:-$HOME/agents}"          # repo root
CLAUDE_BIN="${CLAUDE_BIN:-$(command -v claude)}"  # path to the Claude Code CLI
# ---------------------------------------------------------------------

cd "$AGENTS_DIR" || exit 1
DATE=$(date +%F)
mkdir -p shared/daily daily-outreach/logs

# Helpers run in the background; headless mode stops them early by default.
# Wait up to 300 minutes for them instead.
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=18000000

# Run once per day even if launchd fires again after a wake.
[[ -f "shared/daily/$DATE.md" ]] && exit 0

# caffeinate keeps the Mac awake until the run ends.
/usr/bin/caffeinate -i -s "$CLAUDE_BIN" -p "Today is $DATE. Run the daily outreach: read $AGENTS_DIR/daily-outreach/RUN.md and follow it exactly." \
  --permission-mode dontAsk \
  --allowedTools \
    "Read" "Write" "Edit" "Glob" "Grep" "Agent" "WebSearch" "WebFetch" \
    "mcp__claude_ai_Gmail__create_draft" "mcp__claude_ai_Gmail__update_draft" "mcp__claude_ai_Gmail__list_drafts" "mcp__claude_ai_Gmail__search_threads" "mcp__claude_ai_Gmail__get_thread" \
    "mcp__claude_ai_HubSpot__search_crm_objects" "mcp__claude_ai_HubSpot__manage_crm_objects" "mcp__claude_ai_HubSpot__get_properties" \
    "Bash(python3 -I $AGENTS_DIR/tools/email-finder/find_email.py:*)" \
    "Bash(python3 -I $AGENTS_DIR/daily-outreach/company_gate.py:*)" \
    "Bash(python3 -I $AGENTS_DIR/tools/gmail-outreach/gmail2.py:*)" \
  --disallowedTools \
    "mcp__claude_ai_Gmail__send_message" "mcp__claude_ai_Gmail__reply" "mcp__claude_ai_Gmail__forward" \
    "WebFetch(domain:linkedin.com)" "WebFetch(domain:www.linkedin.com)" \
  >> "daily-outreach/logs/$DATE.log" 2>&1
