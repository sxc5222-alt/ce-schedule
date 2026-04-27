#!/usr/bin/env python3
"""
CE Course Scraper
Fetches course data from Implant Accelerator and Kois Center.
Run: python3 scraper.py
"""

import json
import re
import sys
from datetime import datetime

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependencies. Run: pip3 install requests beautifulsoup4")
    sys.exit(1)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

COURSE_PAGES = [
    {
        "id": "ia-foundation-26",
        "title": "The Foundation '26",
        "url": "https://www.implantaccelerator.com/thefoundation",
        "source": "implantaccelerator",
        "source_name": "Implant Accelerator",
    },
    {
        "id": "ia-residency-26",
        "title": "The Residency '26",
        "url": "https://www.implantaccelerator.com/theresidency",
        "source": "implantaccelerator",
        "source_name": "Implant Accelerator",
    },
    {
        "id": "ia-full-arch-26",
        "title": "Hybrid Full Arch '26",
        "url": "https://www.implantaccelerator.com/full-arch",
        "source": "implantaccelerator",
        "source_name": "Implant Accelerator",
    },
    {
        "id": "ia-perio-plastics-27",
        "title": "Perio Plastics '27",
        "url": "https://www.implantaccelerator.com/perio-plastics",
        "source": "implantaccelerator",
        "source_name": "Implant Accelerator",
    },
    {
        "id": "ia-soft-tissue",
        "title": "Soft Tissue Course",
        "url": "https://www.implantaccelerator.com/soft-tissue",
        "source": "implantaccelerator",
        "source_name": "Implant Accelerator",
    },
    {
        "id": "ia-gbr-sticky-bone",
        "title": "GBR with Sticky Bone",
        "url": "https://www.implantaccelerator.com/gbr-with-sticky-bone",
        "source": "implantaccelerator",
        "source_name": "Implant Accelerator",
    },
]


def fetch(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code == 200:
            return r.text
        print(f"  HTTP {r.status_code}: {url}")
    except Exception as e:
        print(f"  Error fetching {url}: {e}")
    return None


def extract_course_data(html, base):
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(separator="\n", strip=True)

    coming_soon = "coming soon" in text.lower()

    # Registration links (Google Forms)
    reg_links = [
        a["href"]
        for a in soup.find_all("a", href=True)
        if "forms.gle" in a["href"] or "docs.google.com/forms" in a["href"]
    ]

    # Prices ($X,XXX)
    prices = re.findall(r"\$[\d,]+(?:\s*[–-]\s*\$[\d,]+)?", text)
    unique_prices = list(dict.fromkeys(prices))  # deduplicate, preserve order

    # Named month dates  e.g. "February 19-21, 2026"
    named_dates = re.findall(
        r"(?:January|February|March|April|May|June|July|August|September|"
        r"October|November|December)\s+\d{1,2}(?:[-–]\d{1,2})?,?\s*\d{4}",
        text,
        re.IGNORECASE,
    )

    return {
        **base,
        "status": "coming_soon" if coming_soon else "open",
        "dates": " · ".join(named_dates) if named_dates else ("Coming Soon" if coming_soon else "TBD"),
        "price": " / ".join(unique_prices[:3]) if unique_prices else "TBD",
        "registration_url": reg_links[0] if reg_links else "",
        "description": base.get("description", ""),
        "location": base.get("location", "TBD"),
    }


def scrape_implant_accelerator():
    print("Scraping implantaccelerator.com...")
    courses = []

    for page in COURSE_PAGES:
        print(f"  Fetching: {page['title']}")
        html = fetch(page["url"])
        if html:
            course = extract_course_data(html, page)
            courses.append(course)
            print(f"    Status: {course['status']} | Price: {course['price']}")
        else:
            print(f"    Failed — skipping {page['title']}")

    # Add recurring events from main page
    courses += [
        {
            "id": "ia-info-session",
            "source": "implantaccelerator",
            "source_name": "Implant Accelerator",
            "title": "Live Info Session",
            "dates": "Last Wednesday of every month · 8:00–8:30 PM EST",
            "location": "Online (Zoom)",
            "price": "Free",
            "registration_url": "",
            "description": "Monthly live Q&A info session about upcoming programs.",
            "status": "recurring",
            "url": "https://www.implantaccelerator.com/",
        },
        {
            "id": "ia-webinar",
            "source": "implantaccelerator",
            "source_name": "Implant Accelerator",
            "title": "Bi-Monthly Webinar",
            "dates": "1st Tuesday of even months · 8:00 PM EST",
            "location": "Online (Zoom)",
            "price": "Free",
            "registration_url": "",
            "description": "Bi-monthly educational webinar series.",
            "status": "recurring",
            "url": "https://www.implantaccelerator.com/",
        },
    ]

    return courses


def scrape_kois_center():
    print("Scraping koiscenter.com...")
    html = fetch("https://www.koiscenter.com/")
    if not html:
        print("  koiscenter.com is blocked (likely Cloudflare). Add courses manually.")
        return []

    soup = BeautifulSoup(html, "html.parser")
    print("  koiscenter.com fetched successfully — parsing...")
    # TODO: parse course listings once access is possible
    return []


def main():
    courses = []
    courses += scrape_implant_accelerator()
    courses += scrape_kois_center()

    if not courses:
        print("No courses scraped. Keeping existing courses.json.")
        return

    output = {
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "sources": {
            "implantaccelerator": {
                "name": "Implant Accelerator",
                "url": "https://www.implantaccelerator.com",
                "color": "#2563eb",
            },
            "koiscenter": {
                "name": "Kois Center",
                "url": "https://www.koiscenter.com",
                "color": "#16a34a",
            },
        },
        "courses": courses,
    }

    with open("courses.json", "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\nDone! {len(courses)} courses saved to courses.json.")


if __name__ == "__main__":
    main()
