#!/bin/bash
# Improved Linux Mint Cleaner
# backend script for Cleaner GUI
# Author: Antigravity & User

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check for root
if [ "$EUID" -ne 0 ]; then
  error "This script must be run as root (sudo)."
  exit 1
fi

get_space_mb() {
  df --output=avail -m / | tail -1 | tr -d ' '
}

get_space_gb() {
  df --output=avail -BG / | tail -1 | sed 's/G//' | tr -d ' '
}

BEFORE_SPACE=$(get_space_mb)


clean_apt() {
    log "Cleaning APT cache and unused dependencies..."
    apt-get autoremove -y
    apt-get autoclean -y
    apt-get clean -y
}

clean_thumbnails() {
    log "Cleaning thumbnail caches for all users..."
    for user_home in /home/*; do
        if [ -d "$user_home/.cache/thumbnails" ]; then
            rm -rf "$user_home/.cache/thumbnails/"*
            log "Cleaned thumbnails for $user_home"
        fi
    done
    # Root thumbnails
    rm -rf /root/.cache/thumbnails/* 2>/dev/null || true
}

clean_browser_cache() {
    log "Cleaning browser CACHES (History/Bookmarks preserved)..."
    
    # Firefox Cache
    for user_home in /home/*; do
        find "$user_home/.mozilla/firefox/" -type d -name "cache2" -exec rm -rf {}/* \; 2>/dev/null || true
    done
    
    # Chrome/Chromium Caches
    for user_home in /home/*; do
        rm -rf "$user_home/.cache/google-chrome/"* 2>/dev/null || true
        rm -rf "$user_home/.cache/chromium/"* 2>/dev/null || true
        rm -rf "$user_home/.config/google-chrome/Default/Cache/"* 2>/dev/null || true
        rm -rf "$user_home/.config/chromium/Default/Cache/"* 2>/dev/null || true
    done
}

clean_journal() {
    log "Vacuuming systemd journals (keeping last 3 days)..."
    journalctl --vacuum-time=3d
}

clean_trash() {
    log "Emptying trash for all users..."
    for user_home in /home/*; do
        rm -rf "$user_home/.local/share/Trash/files/"* 2>/dev/null || true
        rm -rf "$user_home/.local/share/Trash/info/"* 2>/dev/null || true
    done
    rm -rf /root/.local/share/Trash/* 2>/dev/null || true
}

clean_temp() {
    log "Cleaning /tmp directory..."
    # Only remove files older than 1 day to allow running processes to keep their files
    find /tmp -type f -atime +1 -delete 2>/dev/null || true
    find /var/tmp -type f -atime +1 -delete 2>/dev/null || true
}

show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo "Options:"
    echo "  --apt       Clean APT packages"
    echo "  --thumb     Clean thumbnails"
    echo "  --browsers  Clean browser caches"
    echo "  --journal   Clean system journals"
    echo "  --trash     Empty trash"
    echo "  --temp      Clean temp files"
    echo "  --all       Clean everything"
}

if [ $# -eq 0 ]; then
    show_usage
    exit 0
fi

while [[ "$#" -gt 0 ]]; do
    case $1 in
        --apt) clean_apt ;;
        --thumb) clean_thumbnails ;;
        --browsers) clean_browser_cache ;;
        --journal) clean_journal ;;
        --trash) clean_trash ;;
        --temp) clean_temp ;;
        --all) 
            clean_apt
            clean_thumbnails
            clean_browser_cache
            clean_journal
            clean_trash
            clean_temp
            ;;
        *) echo "Unknown parameter passed: $1"; show_usage; exit 1 ;;
    esac
    shift
done

AFTER_SPACE=$(get_space_mb)
TOTAL_FREE_GB=$(get_space_gb)
RECOVERED=$((AFTER_SPACE - BEFORE_SPACE))

# Prevent negative numbers if something wrote to disk during cleanup
if [ "$RECOVERED" -lt 0 ]; then RECOVERED=0; fi

echo "STATS:RECOVERED_MB:${RECOVERED}"
echo "STATS:TOTAL_FREE_GB:${TOTAL_FREE_GB}"

log "Cleanup finished successfully."

