# 🔧 Cron Jobs — Setup & Deployment Guide

> How to deploy and manage the jobs in this repo on the Xiaomi 11 Lite 5G NE Termux server. See [README.md](./README.md) for what each job does and how Synapse integrates.

---

## Prerequisites

```bash
pkg install cronie termux-api git
```

- **`cronie`** provides the `crond` daemon and `crontab` command.
- **`termux-api`** provides `termux-tts-speak`, `termux-vibrate`, `termux-battery-status`, etc.

> [!NOTE]
> The **Termux:API Android app** (F-Droid/GitHub) must also be installed. The package alone does not work.

---

## Deploying the repo

The repo lives at `~/projects/Dendrite-cron-jobs` on the phone (Synapse expects exactly this path).

```bash
ssh xiaomi-server
mkdir -p ~/projects && cd ~/projects
git clone <your-repo-url> Dendrite-cron-jobs     # first time
# later: cd Dendrite-cron-jobs && git pull

chmod +x Dendrite-cron-jobs/*/*.sh
```

### News Reader virtualenv

```bash
cd ~/projects/Dendrite-cron-jobs/news_reader
python -m venv .venv_news_reader
source .venv_news_reader/bin/activate
pip install -r requirements.txt
deactivate
```

### Test a script by hand first

```bash
~/projects/Dendrite-cron-jobs/stand_up_reminder/stand_up_reminder.sh
termux-tts-speak "Hello, this is a test."     # if nothing is heard
```

---

## Adding crontab entries

Either use the **Synapse Cron tab** (enabling a job that has no entry adds it) or do it by hand:

```bash
crontab -e
```

```
0 8-22 * * *        ~/projects/Dendrite-cron-jobs/stand_up_reminder/stand_up_reminder.sh
5 8 * * *           ~/projects/Dendrite-cron-jobs/news_reader/news_reader_reminder.sh
2,17,32,47 * * * *  ~/projects/Dendrite-cron-jobs/battery_checker/battery_monitor.sh
```

Verify with `crontab -l`.

> [!IMPORTANT]
> Synapse recognises a job by finding its `script` path from `jobs.json` (e.g. `news_reader/news_reader_reminder.sh`) inside a crontab line. Keep that substring intact when editing by hand.

---

## Starting `crond`

```bash
crond
pgrep crond && echo "Running" || echo "Not running"
```

### Start on boot

```bash
cat > ~/.termux/boot/start-crond << 'EOF'
#!/data/data/com.termux/files/usr/bin/bash
crond
EOF
chmod +x ~/.termux/boot/start-crond
```

Boot scripts run in alphabetical order. `start-crond` runs after `start-sshd`, with no ordering dependency.

---

## Managing jobs from the command line

(Synapse does the equivalent through its API.)

```bash
# List
crontab -l

# Add without opening an editor
(crontab -l 2>/dev/null; echo "*/15 9-17 * * 1-5 ~/projects/Dendrite-cron-jobs/hydration/hydration.sh") | crontab -

# Remove
crontab -l | grep -v "stand_up_reminder.sh" | crontab -

# Disable (comment out)
crontab -l | sed 's|^\(.*stand_up_reminder.sh\)$|#\1|' | crontab -

# Enable (uncomment)
crontab -l | sed 's|^#\(.*stand_up_reminder.sh\)$|\1|' | crontab -

# crond control
crond            # start
pkill crond      # stop
pkill crond && crond   # restart
```

---

## Cron expression cheat sheet

| Expression | Meaning |
|---|---|
| `0 8-22 * * *` | Every hour from 8 AM to 10 PM |
| `5 8 * * *` | 8:05 AM daily |
| `2,17,32,47 * * * *` | Four times an hour, every 15 minutes |
| `*/15 * * * *` | Every 15 minutes |
| `0 9 * * 1-5` | 9 AM, Monday to Friday |
| `0 */2 * * *` | Every 2 hours |
| `0 0 1 * *` | Midnight on the 1st of every month |

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Job doesn't run | Is `crond` running? `pgrep crond` |
| TTS doesn't speak | Test `termux-tts-speak "test"`. Check that the Termux:API app is installed |
| Runs but no sound | Phone on silent. Check the media volume |
| `crontab: command not found` | `pkg install cronie` |
| Works manually, not from cron | Use absolute paths in scripts. Cron has a minimal `$PATH` |
| News Reader prints "Virtual environment not found" | Create `.venv_news_reader` (see above) |
| Battery Checker never speaks | It only fires below 15% **and** `DISCHARGING`. Test with `termux-battery-status` and lower `THRESHOLD` temporarily |
