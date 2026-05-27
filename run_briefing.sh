#!/bin/bash
# Wrapper script for cron - ensures correct PATH and env
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"
python3 viral_news_briefing.py >> "$SCRIPT_DIR/cron.log" 2>&1
