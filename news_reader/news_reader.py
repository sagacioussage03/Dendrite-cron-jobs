#!/usr/bin/env python3

import datetime
import random
import re
import requests
import feedparser
import subprocess


# ============================================================
# CONFIG
# ============================================================

NUM_HEADLINES = 5
CITY = "Pune"

# Google RSS feeds
FEEDS = {
    "India": "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en",
    "World": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-IN&gl=IN&ceid=IN:en",
    "Technology": "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en-IN&gl=IN&ceid=IN:en",
}

OPENERS = [
    "Fetching today's briefing.",
    "Preparing your morning intelligence report.",
    "Compiling the latest developments.",
    "Scanning major news sources."
]

CLOSINGS = [
    "That concludes your briefing.",
    "End of report.",
    "News summary complete.",
    "All major developments have been covered."
]

QUOTES = [
    "Success is the sum of small efforts repeated day in and day out.",
    "Discipline is choosing what you want most over what you want now.",
    "Excellence is the gradual result of always striving to do better.",
    "Small improvements every day compound into remarkable results."
]


# ============================================================
# TTS
# ============================================================

def speak(text):
    """
    Sends text to Android TTS via Termux.
    """

    clean_text = re.sub(r'[^\w\s.,!?\'"-]', '', text)

    subprocess.run(
        [
            "termux-tts-speak",
            clean_text
        ]
    )


# ============================================================
# GREETING
# ============================================================

def get_greeting():
    hour = datetime.datetime.now().hour

    if hour < 12:
        return "Good morning"
    elif hour < 18:
        return "Good afternoon"
    else:
        return "Good evening"


def get_time_string():
    now = datetime.datetime.now()

    hour = now.strftime("%I").lstrip("0")
    minute = now.strftime("%M")

    return f"{hour}, {minute}"


# ============================================================
# WEATHER
# ============================================================

def get_weather(city=CITY):
    try:
        response = requests.get(
            f"https://wttr.in/{city}?format=j1",
            timeout=10
        )

        data = response.json()

        current = data["current_condition"][0]

        temp = current["temp_C"]
        desc = current["weatherDesc"][0]["value"]

        return (
            f"Currently, it is {temp} degrees Celsius in "
            f"{city}, with {desc.lower()} skies.")
    except Exception:
        return None


# ============================================================
# MARKET SNAPSHOT
# ============================================================

def get_market_summary():
    """
    Yahoo Finance public endpoints.
    No API key required.
    """

    indices = {
        "Nifty 50": "%5ENSEI",
        "S&P 500": "%5EGSPC",
        "NASDAQ": "%5EIXIC"
    }

    summaries = []

    for name, symbol in indices.items():
        try:
            url = (
                f"https://query1.finance.yahoo.com/"
                f"v8/finance/chart/{symbol}"
            )

            data = requests.get(url, timeout=10).json()

            result = data["chart"]["result"][0]

            meta = result["meta"]

            current = meta["regularMarketPrice"]
            previous = meta["previousClose"]

            change_pct = (
                (current - previous)
                / previous
            ) * 100

            direction = "up" if change_pct >= 0 else "down"

            summaries.append(
                f"{name} is {direction} "
                f"{abs(change_pct):.2f} percent."
            )

        except Exception:
            pass

    if not summaries:
        return None

    return "Market snapshot. " + " ".join(summaries)


# ============================================================
# NEWS
# ============================================================

def fetch_headlines(feed_url, limit=NUM_HEADLINES):
    feed = feedparser.parse(feed_url)

    headlines = []

    for entry in feed.entries[:limit]:

        title = entry.title

        # remove source name
        title = title.rsplit(" - ", 1)[0]

        headlines.append(title)

    return headlines


# ============================================================
# BRIEFING BUILDER
# ============================================================

def build_briefing():

    sections = []

    # Greeting

    sections.append(
        f"{get_greeting()}."
    )

    sections.append(
        f"The time is {get_time_string()}."
    )

    weather = get_weather()
    if weather:
        sections.append(weather)

    sections.append(
        random.choice(OPENERS)
    )

    # Markets

    market = get_market_summary()

    if market:
        sections.append("")
        sections.append(market)

    # News sections

    for category, url in FEEDS.items():

        headlines = fetch_headlines(url)

        if not headlines:
            continue

        sections.append("")
        sections.append(
            f"Moving to {category} news."
        )

        for idx, headline in enumerate(headlines, 1):

            sections.append(
                f"Headline {idx}. {headline}."
            )

    # Quote

    sections.append("")
    sections.append(
        "Quote of the day."
    )

    sections.append(
        random.choice(QUOTES)
    )

    # Closing

    sections.append("")
    sections.append(
        random.choice(CLOSINGS)
    )

    sections.append(
        "Have a productive day."
    )

    return "\n\n".join(sections)


# ============================================================
# MAIN
# ============================================================

def main():

    try:

        briefing = build_briefing()

        print("=" * 70)
        print(briefing)
        print("=" * 70)

        speak(briefing)

    except Exception as e:

        msg = (
            "I encountered an error while preparing "
            "your briefing."
        )

        print(msg)
        print(e)

        speak(msg)


if __name__ == "__main__":
    main()