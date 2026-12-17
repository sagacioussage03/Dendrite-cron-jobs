#!/data/data/com.termux/files/usr/bin/bash
# ============================================================
# Battery Monitor — TTS Voice Alert
# ============================================================
# Triggered by crond every 15 minutes (at :02, :17, :32, :47).
# Cron expression: 2,17,32,47 * * * *
#
# Reads the battery state from termux-battery-status and, if the
# charge is below the threshold while the phone is discharging,
# vibrates and speaks a reminder to plug in the charger.
# Does nothing (and logs nothing) when the battery is fine.
# ============================================================

# Cron has a minimal PATH; make sure termux-api tools are found
export PATH="/data/data/com.termux/files/usr/bin:$PATH"

THRESHOLD=15
LOG_FILE="$HOME/projects/Dendrite-cron-jobs/battery_checker/battery.log"

# Read battery info (JSON) and pull out the two fields we need
BATTERY_JSON="$(termux-battery-status 2>/dev/null)"
PERCENTAGE="$(echo "$BATTERY_JSON" | grep -o '"percentage": *[0-9]*' | grep -o '[0-9]*$')"
STATUS="$(echo "$BATTERY_JSON" | grep -o '"status": *"[A-Z_]*"' | grep -o '[A-Z_]*"$' | tr -d '"')"

# If we couldn't read the battery, log it and bail out
if [ -z "$PERCENTAGE" ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Could not read battery status" >> "$LOG_FILE"
    exit 1
fi

# Only alert when low AND discharging (not plugged in / bypass)
if [ "$PERCENTAGE" -lt "$THRESHOLD" ] && [ "$STATUS" = "DISCHARGING" ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Low battery alert: ${PERCENTAGE}% ($STATUS)" >> "$LOG_FILE"

    # Vibrate first to get attention (two short bursts)
    termux-vibrate -d 400
    sleep 0.5
    termux-vibrate -d 400

    # Announcement
    termux-tts-speak "Warning! Battery is at ${PERCENTAGE} percent. Please plug in the charger."
    sleep 3

    # Follow-up nudge
    termux-tts-speak "The server will shut down if the battery runs out. Plug in the charger now."

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Low battery alert completed" >> "$LOG_FILE"
fi
