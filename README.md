# ⏰ Dendrite-cron-jobs

Scheduled scripts for the Xiaomi 11 Lite 5G NE Termux server. `crond` (from `cronie`) runs them on a schedule, and the **Cron** tab in [Synapse](../Synapse) lets you view and toggle them.

```
crond ──reads──▶ crontab ──runs──▶ scripts in ~/projects/Dendrite-cron-jobs/
                    ▲
Synapse Cron tab ───┘ (comments / uncomments crontab lines)
```

Deployment and manual crontab commands are in [SETUP.md](./SETUP.md).

---

## Jobs

| Job | Script | Schedule | Cron expression | What it does |
|-----|--------|----------|-----------------|--------------|
| **Stand-Up Reminder** | `stand_up_reminder/stand_up_reminder.sh` | Hourly, 8 AM – 10 PM | `0 8-22 * * *` | Vibrates twice, then speaks three escalating reminders via `termux-tts-speak`. Logs to `reminder.log` (see Notes). |
| **News Reader** | `news_reader/news_reader_reminder.sh` | Daily 8:05 AM | `5 8 * * *` | Activates `.venv_news_reader` and runs `news_reader.py`, which speaks a spoken briefing: greeting, time, weather (wttr.in, city `Pune`), market snapshot (Nifty 50, S&P 500, NASDAQ via Yahoo Finance), 5 headlines each for India / World / Technology (Google News RSS), a quote and a sign-off. |
| **Battery Checker** | `battery_checker/battery_monitor.sh` | Every 15 min (:02, :17, :32, :47) | `2,17,32,47 * * * *` | Reads `termux-battery-status`. If the charge is below 15% and the phone is `DISCHARGING`, vibrates and speaks a request to plug in the charger. Silent otherwise. Logs to `battery_checker/battery.log`. |

---

## Repository layout

```
Dendrite-cron-jobs/
├── stand_up_reminder/
│   └── stand_up_reminder.sh
├── news_reader/
│   ├── news_reader.py          # the briefing generator
│   ├── news_reader_reminder.sh # venv wrapper used by cron
│   └── requirements.txt        # feedparser, requests
├── battery_checker/
│   └── battery_monitor.sh
├── README.md
└── SETUP.md
```

The News Reader needs its own virtualenv next to its scripts:

```bash
cd ~/projects/Dendrite-cron-jobs/news_reader
python -m venv .venv_news_reader
source .venv_news_reader/bin/activate
pip install -r requirements.txt
```

---

## How Synapse integrates

Synapse (`backend/routers/cronjobs/`) combines two sources:

| Source | Role |
|--------|------|
| **Live crontab** (`crontab -l`) | **Source of truth** for whether a job is enabled. A job is enabled if a line containing its script name is not commented out. |
| **`Synapse/backend/routers/cronjobs/jobs.json`** | Display metadata: `id`, `name`, `description`, `script`, `cron_expression`, `enabled`, `created_at`. |

`script` in `jobs.json` is relative to this repo's directory (e.g. `news_reader/news_reader_reminder.sh`). Synapse looks for this repo at **`~/projects/Dendrite-cron-jobs`**.

### Synapse API

| Method | Path | Purpose |
|--------|------|---------|
| GET  | `/api/cron-jobs` | `{"jobs": [...]}` with live enabled state and a human-readable schedule |
| POST | `/api/cron-jobs/{id}/toggle` | Body `{"enabled": true\|false}`. Comments/uncomments the crontab line |
| GET  | `/api/cron-jobs/daemon` | Is `crond` running? |
| POST | `/api/cron-jobs/daemon` | Body `{"enabled": true\|false}`. Starts/stops `crond` |
| GET  | `/api/cron-jobs/crontab-raw` | Raw crontab text |

> Enabling a job that has no crontab line **adds** one (`<cron_expression> ~/projects/Dendrite-cron-jobs/<script>`). Disabling a job that has no line returns an error. So you can bootstrap jobs from the UI, but the schedule then comes from `jobs.json`.

---

## Adding a new job

1. Create `<job_name>/<job_name>.sh` here, start it with `#!/data/data/com.termux/files/usr/bin/bash`, use **absolute paths** (cron has a minimal `$PATH`), and commit it.
2. Pull/copy it to the phone and `chmod +x` it (see [SETUP.md](./SETUP.md)).
3. Add its line to the crontab (`crontab -e`).
4. Add its entry to `Synapse/backend/routers/cronjobs/jobs.json`, so the Cron tab can show it.

---

## Notes

- Logs: `stand_up_reminder/reminder.log` and `battery_checker/battery.log`, both inside this repo's folders on the phone.
- While the battery stays below 15% and discharging, the battery alert repeats every 15 minutes. The threshold is `THRESHOLD` at the top of the script.
- With ACC charge limiting, `status` may read `NOT_CHARGING` while plugged in, which correctly does not trigger the alert.
- Jobs rely on **Termux:API** (TTS, vibration). The Android app must be installed, not just the `termux-api` package.
- The phone's media volume must be audible for TTS jobs.
