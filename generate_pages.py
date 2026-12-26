#!/usr/bin/env python3
"""Generate multi-page AABA4ET site with shared chrome."""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE_URL = "https://marscod.github.io/AABA4ET.NeurIPS.2026"
SITE_NAME = "AABA4ET — NeurIPS 2026 Workshop"
OG_IMAGE = f"{SITE_URL}/images/og-card.png"
OPENREVIEW = "https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/AABA4ET"
DEFAULT_DESCRIPTION = (
    "2nd Workshop on Agentic AI Benchmarks and Applications for Enterprise Tasks — "
    "NeurIPS 2026, Sydney. Where Agentic AI meets the real world of work."
)
KEYWORDS = (
    "AABA4ET, NeurIPS 2026, agentic AI, enterprise AI, AI benchmarks, "
    "multi-agent systems, workshop, Sydney"
)
FONTS = """  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet" />"""

def asset_href(name: str, prefix: str = "") -> str:
    """Query-string version from file mtime so CSS/JS are not served stale."""
    path = ROOT / name
    ver = int(path.stat().st_mtime) if path.exists() else 0
    return f"{prefix}{name}?{ver}"


PAGES = [
    ("", "Home", "Workshop overview, focus areas, and important dates."),
    ("call-for-papers.html", "Call for Papers", "Submission guidelines, deadlines, and review process."),
    ("speakers.html", "Speakers", "Invited speakers."),
    ("panel.html", "Panel", "Beyond the Benchmark — AI Agents and the Future of Enterprise Work. Time: 11:10-12:10 Sydney time."),
    ("schedule.html", "Schedule", "Workshop day schedule."),
    ("poster.html", "Poster Sessions", "Onsite and virtual poster presentations for Poster Sessions 1, 2, and 3."),
    ("organizers.html", "Organizers", "Organizers, steering committee, and technical program committee."),
    ("accepted-papers.html", "Accepted Papers", "Accepted papers."),
    ("faq.html", "FAQ", "Registration, attendance, visas, publication, and author changes."),
    ("past.html", "Past Workshop", "AAAI 2026 first-edition archive."),
]

def nav(active: str, prefix: str = "") -> str:
    def a(href, label, key):
        cur = ' aria-current="page"' if active == key else ""
        return f'<a href="{prefix}{href}"{cur}>{label}</a>'

    return f"""  <header class="site-header">
    <div class="wrap site-header__inner">
      <a class="site-logo" href="{prefix}index.html">AABA4ET<span>NeurIPS 2026</span></a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
        <span class="nav-toggle__icon" aria-hidden="true"><i></i><i></i><i></i></span>
        Menu
      </button>
      <nav class="site-nav" id="site-nav" aria-label="Primary">
        {a("index.html", "Home", "home")}
        {a("call-for-papers.html", "CFP", "cfp")}
        {a("speakers.html", "Speakers", "speakers")}
        {a("panel.html", "Panel", "panel")}
        {a("schedule.html", "Schedule", "schedule")}
        {a("poster.html", "Poster", "poster")}
        {a("organizers.html", "Organizers", "organizers")}
        {a("accepted-papers.html", "Papers", "accepted")}
        {a("faq.html", "FAQ", "faq")}
        <a href="{'' if active == 'home' else prefix + 'index.html'}#sponsors">Sponsors</a>
        {a("past.html", "Past", "past")}
      </nav>
    </div>
  </header>"""


def footer(prefix: str = "") -> str:
    return f"""  <footer class="site-footer">
    <div class="wrap">
      <div class="site-footer__nav" aria-label="Footer">
        <a href="{prefix}index.html">Home</a>
        <a href="{prefix}call-for-papers.html">CFP</a>
        <a href="{prefix}speakers.html">Speakers</a>
        <a href="{prefix}panel.html">Panel</a>
        <a href="{prefix}schedule.html">Schedule</a>
        <a href="{prefix}poster.html">Poster</a>
        <a href="{prefix}organizers.html">Organizers</a>
        <a href="{prefix}accepted-papers.html">Accepted Papers</a>
        <a href="{prefix}faq.html">FAQ</a>
        <a href="{prefix}index.html#sponsors">Sponsors</a>
        <a href="{prefix}past.html">Past Workshop</a>
      </div>
      <p>2nd Workshop on Agentic AI Benchmarks and Applications for Enterprise Tasks · NeurIPS 2026 · ICC Sydney · Room MR C3.4 &amp; C3.5</p>
    </div>
  </footer>
  <script src="{asset_href("script.js", prefix)}"></script>"""


ICON_WEB = """<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>"""

ICON_LI = """<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>"""

ICON_GS = """<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 24a7 7 0 1 1 0-14 7 7 0 0 1 0 14zm0-24L0 9.5l4.838 3.94A8 8 0 0 1 12 9a8 8 0 0 1 7.162 4.44L24 9.5z"/></svg>"""

ICON_SLIDES = """<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 3h20"/><path d="M21 3v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V3"/><path d="m7 21 5-5 5 5"/></svg>"""

ICON_URL = """<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>"""

ICON_CALENDAR = """<svg class="date-icon" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18"/><circle cx="8" cy="16" r="1" fill="currentColor" stroke="none"/><circle cx="12" cy="16" r="1" fill="currentColor" stroke="none"/><circle cx="16" cy="16" r="1" fill="currentColor" stroke="none"/></svg>"""

ICON_PIN = """<svg class="place-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></svg>"""

# Audience-facing venue line. Ampersand is escaped for HTML.
VENUE_LINE = "ICC Sydney, Australia - Room: MR C3.4 &amp; C3.5"
VENUE_NAME = "ICC Sydney"
ROOM_NAME = "MR C3.4 & C3.5"

LOCATION_BANNER = f"""  <div class="location-banner" role="region" aria-label="Workshop location and date">
    <div class="wrap">
      <span class="location-banner__label">Location</span>
      <p>{ICON_PIN}<strong>ICC Sydney, Australia - <span class="location-banner__room">Room: MR C3.4 &amp; C3.5</span></strong><span class="location-banner__sep" aria-hidden="true">·</span><span class="location-banner__date">{ICON_CALENDAR}December 11, 2026</span></p>
    </div>
  </div>"""

WORKSHOP_DATE_ITEM = f"""        <div class="date-item date-item--confirmed">
          <span class="date-item__badge">Confirmed</span>
          {ICON_CALENDAR}
          <strong>Dec 11, 2026</strong>
          <span>Workshop day</span>
          <span class="date-item__where">ICC Sydney<br>Room MR C3.4 &amp; C3.5</span>
        </div>"""


def schedule_url(url: str, label: str) -> str:
    return (
        f'<a class="schedule-url" href="{url}" target="_blank" rel="noopener" '
        f'aria-label="{label}" title="{label}">{ICON_URL}</a>'
    )


def social_icons(
    website: str | None = None,
    linkedin: str | None = None,
    scholar: str | None = None,
    slides: str | None = None,
) -> str:
    parts = ['      <div class="social-icons">']
    if website:
        parts.append(
            f'        <a href="{website}" target="_blank" rel="noopener" aria-label="Website" title="Website">{ICON_WEB}</a>'
        )
    if linkedin:
        parts.append(
            f'        <a href="{linkedin}" target="_blank" rel="noopener" aria-label="LinkedIn" title="LinkedIn">{ICON_LI}</a>'
        )
    if scholar:
        parts.append(
            f'        <a href="{scholar}" target="_blank" rel="noopener" aria-label="Google Scholar" title="Google Scholar">{ICON_GS}</a>'
        )
    if slides:
        parts.append(
            f'        <a href="{slides}" target="_blank" rel="noopener" aria-label="Slides" title="Slides">{ICON_SLIDES}</a>'
        )
    parts.append("      </div>")
    return "\n".join(parts) if (website or linkedin or scholar or slides) else ""


def person_name(name: str, website: str | None = None) -> str:
    return f"<h3>{name}</h3>"


def steering_card(name: str, affiliation: str, photo: str | None = None, title: str = "") -> str:
    if photo:
        media = (
            f'<img class="steering-photo" src="{photo}" alt="{name}" '
            f'width="88" height="88" loading="lazy" />'
        )
    else:
        initials = "".join(p[0] for p in name.split() if p[:1].isalpha())[:2]
        media = (
            f'<span class="steering-photo steering-photo--placeholder" '
            f'aria-hidden="true">{initials}</span>'
        )
    title_html = f'<p class="role">{title}</p>' if title else ""
    return f"""      <article class="steering-card">
        {media}
        <h3>{name}</h3>
        {title_html}
        <p>{affiliation}</p>
      </article>"""


STEERING = [
    ("Graham Neubig", "Carnegie Mellon University", "images/organizers/neubig.jpg"),
    ("Yonatan Bisk", "Carnegie Mellon University", "images/organizers/bisk.jpg"),
    ("Rosa Vitiello", "Carnegie Mellon University", "images/organizers/rosa.jpg"),
    ("Atsunori Moteki", "Fujitsu Ltd.", "images/organizers/moteki.jpg"),
    ("Hiromichi Kobashi", "Fujitsu Ltd.", "images/organizers/kobashi.png"),
    ("Akiyoshi Uchida", "Fujitsu Ltd.", "images/organizers/uchida.jpg"),
    ("Takuto Sato", "Fujitsu Ltd.", "images/organizers/sato.jpg"),
    ("Mehdi Bahrami", "Fujitsu Research of America, Inc.", "images/panelists/mehdi-bahrami.jpg"),
    ("Kanji Uchino", "Fujitsu Research of America, Inc.", "images/organizers/Kanji_Uchino.jpeg"),
    ("Lei Liu", "Fujitsu Research of America, Inc.", "images/organizers/Lei-Liu.jpg", "Senior Research Manager"),
    ("Vardaan Pahuja", "Fujitsu Research of America, Inc.", "images/organizers/vardaan.jpg", "Principal Researcher"),
    ("Hideo Saito", "Keio University", "images/organizers/saito.jpg"),
    ("Alexandre Drouin", "Cohere", "images/organizers/drouin.png"),
]
STEERING_GRID = "\n".join(steering_card(*row) for row in STEERING)

TPC = [
    ("Abhay Puri", "ServiceNow Research"),
    ("Abhigya Verma", "ServiceNow Inc"),
    ("Abhishek Malvankar", "IBM TJ Watson Research Center"),
    ("Akazaki Takumi", "Fujitsu Limited"),
    ("Akhil Kasturi", "University of Rochester"),
    ("Akira Ura", "Fujitsu Limited"),
    ("Akiyoshi Uchida", "Fujitsu Limited"),
    ("Alexander Gurung", "University of Edinburgh"),
    ("Alina Hyk", "Oregon State University"),
    ("Amit Pandey", "Walmart"),
    ("An Cao", "BMO Capital Markets"),
    ("Andrew Robert Williams", "Université de Montréal"),
    ("Aniket Singh", "University of California, San Diego"),
    ("Anirban Poddar", "Facebook"),
    ("Ankush Agarwal", "Fujitsu Research of India Pvt. Ltd."),
    ("Anuj Ahluwalia", "ServiceNow Inc"),
    ("Arjun Ashok", "Google"),
    ("Armaan Sandhu", "University of Massachusetts at Amherst"),
    ("Ashish Jain", "Sarvam AI"),
    ("Ashu Phaugat", "CVS Health"),
    ("Assaf Natanzon", "Eon.io"),
    ("Athira Gopal", "QPIAI"),
    ("Biplob Biswas", "Fujitsu Research of America, Inc."),
    ("Changjia Chen", "BMO Capital Markets"),
    ("Changyo Han", "The University of Tokyo"),
    ("Dev Utkarsh Pal", "Indraprastha Institute of Information Technology, Delhi"),
    ("Dipin Khati", "College of William and Mary"),
    ("Dongchan Shin", "Mila - Quebec Artificial Intelligence Institute"),
    ("Ekagra Gupta", "Arizona State University"),
    ("Esakkivel Esakkiraja", "ServiceNow Inc"),
    ("Fatemeh Pesaran Zadeh", "Seoul National University"),
    ("Ganesh S", "Fujitsu Research of India Pvt. Ltd."),
    ("Gundeep Singh", "Dialpad"),
    ("Gunin Gupta", "Ritivel Labs Inc."),
    ("Gustav Olaf Yunus Laitinen-Fredriksson Lundstrom-Imanov", "Metropolia University of Applied Sciences"),
    ("Haris Javed", "Boston Scientific Corporation"),
    ("Harsh Vishwakarma", "Fujitsu Research of India Pvt. Ltd."),
    ("Harshit Gupta", "SpendSide"),
    ("Haruki Yokoyama", "Fujitsu Limited"),
    ("Hiroaki Fujimoto", "Fujitsu Limited"),
    ("Hiroaki Iwashita", "Fujitsu Limited"),
    ("Hiroaki Murakami", "The University of Tokyo, Tokyo Institute of Technology"),
    ("Hisanao Akima", "Fujitsu Limited"),
    ("Imene Kerboua", "INSA Lyon, LIRIS"),
    ("Issam H. Laradji", "ServiceNow"),
    ("Jamiu Idowu", "University College London, University of London"),
    ("Jayesh Rathi", "The Bank of New York"),
    ("Jeffrey Willette", "NVIDIA"),
    ("Jeremiah Giordani", "Longitude Labs"),
    ("Jesica Bauer", "Fujitsu Research of America, Inc."),
    ("Jiaqi Deng", "University of Southern California"),
    ("Jingjing Wang", "Clemson University"),
    ("Jonathan Taws", "Amazon"),
    ("Jongwon Choi", "Chung-Ang University"),
    ("Joshua Anojulu", "University of North Texas"),
    ("Junki Oura", "Fujitsu Limited"),
    ("Kang Li", "Atlassian Corporation"),
    ("Kanji Uchino", "Fujitsu Research of America, Inc."),
    ("Kazuki Takahashi", "The University of Tokyo"),
    ("Keegan Wang", "CMU, Carnegie Mellon University"),
    ("Keisuke Miyazaki", "Fujitsu Limited"),
    ("Kenichirou Narita", "Fujitsu Limited"),
    ("Kesava Prasad Sanjivi Arul", "Bosch"),
    ("Kevin Musgrave", "Fujitsu Research of America, Inc."),
    ("Khyati Mahajan", "ServiceNow Inc"),
    ("Kosaku Kimura", "Fujitsu Limited"),
    ("Koudai Toyota", "Fujitsu Limited"),
    ("Koushik Viswanadha", "CMU, Carnegie Mellon University"),
    ("Kyeongryeol Go", "Superb AI"),
    ("Lanchen Song", "Distyl AI"),
    ("Lei Liu", "Fujitsu Research of America, Inc."),
    ("Lichi Li", "Cisco Systems, Inc."),
    ("Lily Bharati Sharma", "Tata Consultancy Services Limited, India"),
    ("Lin Ai", "Microsoft"),
    ("Lisa Rossgoderer", "Infineon Technologies AG"),
    ("Léo Boisvert", "École Polytechnique de Montréal, Université de Montréal"),
    ("Manuel Brack", "Adobe Systems"),
    ("Marc-Etienne Brunet", "ServiceNow"),
    ("Maria Ana Cardei", "University of Virginia"),
    ("Mariko Sugawara", "Fujitsu Limited"),
    ("Mario Michael Krell", "DoorDash"),
    ("Masahiko Sugimura", "Fujitsu Limited"),
    ("Masaru Ueno", "Fujitsu Limited"),
    ("Masato Sakata", "Fujitsu Limited"),
    ("MD SHARIQ FARHAN", "Uber"),
    ("Mehdi Bahrami", "Fujitsu Research of America, Sunnyvale, CA"),
    ("Mengxi luo", "BMO Capital Markets"),
    ("Mohammad Ramezanali", "SalesForce.com"),
    ("Monojit Banerjee", "SalesForce.com"),
    ("Moritz Pötzsch", "Technical University of Munich"),
    ("Mukunda Kurukundi Das", "The Bank of New York"),
    ("Nguyen Joe", "Oregon State University"),
    ("Nicholas Goutermout", "ServiceNow Inc"),
    ("Niharika singh", "QpiAI India Pvt. Ltd."),
    ("Patrice Bechard", "ServiceNow"),
    ("Pattaraphon Kenny Wongchamcharoen", "University of California, Berkeley"),
    ("Peiying Zhu", "Blossom AI"),
    ("Pierre-Andre Noel", "ServiceNow"),
    ("Pradeep Nallathambi", "The Bank of New York"),
    ("Pranoy Panda", "Fujitsu Research of India Pvt. Ltd."),
    ("Preetam Keshari Nahak", "Client Focus LLC"),
    ("Prith Sharma", "CMU, Carnegie Mellon University"),
    ("Ramcharan Kakarla", "University of California, Los Angeles"),
    ("Rohan Kulkarni", "Meta"),
    ("Rongzhe Wei", "Georgia Institute of Technology"),
    ("Rosanna Vitiello", "Carnegie Mellon University"),
    ("Rui Yang", "Huawei Technologies Ltd."),
    ("Ryo Hachiuma", "NVIDIA"),
    ("Sagar Davasam", "ServiceNow Inc"),
    ("Sai Kolapudi", "Amazon"),
    ("Sainadh Ainala", "ServiceNow Inc"),
    ("Sarita A Joshi", "Google"),
    ("Satoru Takahashi", "Fujitsu Limited"),
    ("Satoshi Munakata", "Fujitsu Limited"),
    ("Sebastien Paquet", "ServiceNow Inc"),
    ("Shailaja Keyur Sampat", "Fujitsu Research of America, Inc."),
    ("Shiva Krishna Reddy Malay", "ServiceNow Inc"),
    ("Sho Takemori", "Fujitsu Limited"),
    ("Shogo Tokui", "Fujitsu Limited"),
    ("Shoichi Masui", "Agent Research Collective"),
    ("Siqi Peng", "Fujitsu Limited"),
    ("Sriram Gutlapalli", "University of North Florida"),
    ("Sruthi Pisipati", "Boston Scientific Corporation"),
    ("Suraj Mahadev Nagaje", "Fujitsu Research of India Pvt. Ltd."),
    ("Susumu Tokumoto", "Fujitsu Limited"),
    ("Taiki Sekii", "CyberAgent, Inc."),
    ("Takao Nakagawa", "Fujitsu Limited"),
    ("Takasaburo Fukuda", "Fujitsu Limited"),
    ("Takashi Kato", "Fujitsu Limited"),
    ("Taku Fukui", "Fujitsu Limited"),
    ("Takumi Ayukawa", "Fujitsu Limited"),
    ("Takuto Sato", "Fujitsu Limited"),
    ("Taro Togawa", "Fujitsu Limited"),
    ("Tatsuya Asai", "Fujitsu Limited"),
    ("Tianyi Chen", "ServiceNow Inc"),
    ("Trishala Jayesh Ahalpara", "Fujitsu Research of America, Inc."),
    ("Tulika Manoj Awalgaonkar", "SalesForce.com"),
    ("Valentino Sacco", 'University of Roma "La Sapienza"'),
    ("Vardaan Pahuja", "Fujitsu Research of America, Inc."),
    ("Vartika Sengar", "Fujitsu Research of India Pvt. Ltd."),
    ("Wei-Peng Chen", "Fujitsu Research of America, Inc."),
    ("Willy Fitra Hendria", "Lunit Inc."),
    ("Yangyue Wang", "Fig"),
    ("Yasuhiko Kondo", "Fujitsu Limited"),
    ("Yasunari Hikima", "Fujitsu Limited"),
    ("Yongjin Yang", "University of Toronto"),
    ("Yoshihiro Kawahara", "The University of Tokyo"),
    ("Yoshihiro Okawa", "Fujitsu Limited"),
    ("Yueting Li", "University of California, Berkeley"),
    ("Yuji Mizobuchi", "Fujitsu Limited"),
    ("Zeyuan Li", "Massachusetts Institute of Technology"),
    ("Zhenyu Zhang", "Amazon"),
]


def tpc_list(members: list[tuple[str, str]]) -> str:
    items = "\n".join(
        f"        <li><strong>{html.escape(name)}</strong> — {html.escape(affiliation)}</li>"
        for name, affiliation in members
    )
    return f'      <ul class="pc-list">\n{items}\n      </ul>'


TPC_LIST = tpc_list(TPC)


def absolute_url(path: str = "") -> str:
    return f"{SITE_URL}/{path}" if path else f"{SITE_URL}/"


def json_ld(
    title: str,
    description: str,
    path: str = "",
    *,
    is_home: bool = False,
    faq: list[tuple[str, str]] | None = None,
) -> str:
    """Structured data for search engines and AI agents."""
    url = absolute_url(path)
    website = {
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "name": SITE_NAME,
        "url": f"{SITE_URL}/",
        "description": DEFAULT_DESCRIPTION,
        "inLanguage": "en",
        "publisher": {"@type": "Organization", "name": "AABA4ET", "url": f"{SITE_URL}/"},
    }
    webpage = {
        "@type": "WebPage",
        "@id": f"{url}#webpage",
        "url": url,
        "name": title,
        "description": description,
        "isPartOf": {"@id": f"{SITE_URL}/#website"},
        "about": {"@id": f"{SITE_URL}/#event"},
        "primaryImageOfPage": {"@type": "ImageObject", "url": OG_IMAGE, "width": 1200, "height": 630},
        "inLanguage": "en",
    }
    graph: list[dict] = [website, webpage]
    if is_home:
        event = {
            "@type": "Event",
            "@id": f"{SITE_URL}/#event",
            "name": "2nd Workshop on Agentic AI Benchmarks and Applications for Enterprise Tasks (AABA4ET)",
            "alternateName": ["AABA4ET", "AABA4ET NeurIPS 2026"],
            "description": DEFAULT_DESCRIPTION,
            "url": f"{SITE_URL}/",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "eventStatus": "https://schema.org/EventScheduled",
            "startDate": "2026-12-11",
            "endDate": "2026-12-11",
            "location": {
                "@type": "Place",
                "name": f"{VENUE_NAME}, Room {ROOM_NAME}",
                "address": {
                    "@type": "PostalAddress",
                    "addressLocality": "Sydney",
                    "addressCountry": "AU",
                },
                "containedInPlace": {
                    "@type": "ConventionCenter",
                    "name": VENUE_NAME,
                    "address": {
                        "@type": "PostalAddress",
                        "addressLocality": "Sydney",
                        "addressCountry": "AU",
                    },
                },
            },
            "image": [OG_IMAGE],
            "organizer": {
                "@type": "Organization",
                "name": "AABA4ET Organizers",
                "url": f"{SITE_URL}/organizers.html",
            },
            "isAccessibleForFree": True,
            "inLanguage": "en",
            "keywords": KEYWORDS,
            "offers": {
                "@type": "Offer",
                "url": OPENREVIEW,
                "availability": "https://schema.org/InStock",
                "validThrough": "2026-08-31",
                "description": "Paper submissions via OpenReview through August 31, 2026 (AoE).",
            },
        }
        graph = [website, event, webpage]
    if faq:
        graph.append(
            {
                "@type": "FAQPage",
                "@id": f"{url}#faq",
                "url": url,
                "isPartOf": {"@id": f"{SITE_URL}/#website"},
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": question,
                        "acceptedAnswer": {"@type": "Answer", "text": answer},
                    }
                    for question, answer in faq
                ],
            }
        )
    dumped = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f'  <script type="application/ld+json">\n{dumped}\n  </script>'


def page(
    title,
    active,
    body,
    *,
    prefix="",
    body_class="",
    hero_title="",
    hero_lede="",
    archive=False,
    description=None,
    path="",
    faq=None,
    show_location=True,
):
    css = asset_href("style.css", prefix)
    desc = description or DEFAULT_DESCRIPTION
    url = absolute_url(path)
    is_home = active == "home" and not path
    archive_html = ""
    if archive:
        archive_html = f"""  <div class="archive-banner">
    <div class="wrap">Archived — 1st edition at AAAI 2026 (Singapore). For the current 2nd edition, see <a href="{prefix}index.html">Home</a>.</div>
  </div>"""
    location_html = LOCATION_BANNER if show_location else ""
    hero = ""
    if hero_title:
        lede = f'\n      <p class="lede">{hero_lede}</p>' if hero_lede else ""
        hero = f"""  <section class="page-hero">
    <div class="page-hero__media" aria-hidden="true"></div>
    <div class="wrap">
      <p class="eyebrow">AABA4ET</p>
      <h1>{hero_title}</h1>{lede}
    </div>
  </section>"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <meta name="keywords" content="{KEYWORDS}" />
  <meta name="author" content="AABA4ET Organizers" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <meta name="googlebot" content="index, follow" />
  <meta name="theme-color" content="#0d7377" />
  <link rel="canonical" href="{url}" />
  <link rel="alternate" type="text/plain" title="LLM-friendly summary" href="{SITE_URL}/llms.txt" />
  <meta property="og:site_name" content="{SITE_NAME}" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:type" content="website" />
  <meta property="og:image" content="{OG_IMAGE}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="AABA4ET NeurIPS 2026 Workshop — Sydney" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{desc}" />
  <meta name="twitter:image" content="{OG_IMAGE}" />
  <meta name="twitter:image:alt" content="AABA4ET NeurIPS 2026 Workshop — Sydney" />
{FONTS}
  <link rel="stylesheet" href="{css}" />
{json_ld(title, desc, path, is_home=is_home, faq=faq)}
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">Skip to main content</a>
{nav(active, prefix)}
{archive_html}
<main id="main">
{location_html}
{hero}
{body}
</main>
{footer(prefix)}
</body>
</html>
"""


def write_discovery_files() -> None:
    """robots.txt, sitemap.xml, and llms.txt for crawlers and AI agents."""
    today = date.today().isoformat()
    robots = f"""# AABA4ET — NeurIPS 2026
User-agent: *
Allow: /

User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: LinkedInBot
Allow: /

User-agent: Twitterbot
Allow: /

User-agent: Slackbot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Anthropic-AI
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Applebot-Extended
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""
    (ROOT / "robots.txt").write_text(robots)

    url_entries = []
    for path, _label, _blurb in PAGES:
        loc = absolute_url(path)
        priority = "1.0" if not path else ("0.9" if path == "call-for-papers.html" else "0.7")
        changefreq = "weekly" if path in ("", "call-for-papers.html", "accepted-papers.html") else "monthly"
        url_entries.append(
            f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{today}</lastmod>
    <changefreq>{changefreq}</changefreq>
    <priority>{priority}</priority>
  </url>"""
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_entries)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap)

    page_lines = "\n".join(
        f"- [{label}]({absolute_url(path)}): {blurb}" for path, label, blurb in PAGES
    )
    llms = f"""# AABA4ET — NeurIPS 2026 Workshop

> 2nd Workshop on Agentic AI Benchmarks and Applications for Enterprise Tasks
> NeurIPS 2026 · ICC Sydney, Australia · Room MR C3.4 & C3.5 · December 11, 2026
> Tagline: Where Agentic AI meets the real world of work

This site is the canonical public homepage for the workshop.
Google Sites at https://sites.google.com/view/aaba4et embeds this GitHub Pages site; prefer this URL for citations and sharing.

## Key facts

- Full name: 2nd Workshop on Agentic AI Benchmarks and Applications for Enterprise Tasks (AABA4ET)
- Conference: NeurIPS 2026 (follows the AAAI 2026 first edition in Singapore)
- Location: ICC Sydney, Australia
- Room: MR C3.4 & C3.5
- Workshop day: December 11, 2026
- Format: In-person; non-archival; dual submission welcome; double-blind review
- Paper length: 4 pages, NeurIPS style
- Submission deadline: August 31, 2026 (Anywhere on Earth / AoE)
- Acceptance notification: September 29, 2026
- Camera-ready deadline: October 30, 2026 (AoE)
- Submit: {OPENREVIEW}
- OpenReview group: NeurIPS.cc/2026/Workshop/AABA4ET

## Focus areas

- Benchmarking and evaluation for enterprise agent tasks
- Enterprise applications (planning, observation, reflection, system management)
- Safety, trustworthiness, failure recovery, and distribution shift
- Human–agent interaction in real workflows
- Multimodal reasoning (vision, text, audio)
- Multi-agent planning and orchestration

## Pages

{page_lines}

## Machine-readable

- Sitemap: {SITE_URL}/sitemap.xml
- Robots: {SITE_URL}/robots.txt
- Full agent brief: {SITE_URL}/llms-full.txt
- Open Graph image: {OG_IMAGE}
- Canonical site: {SITE_URL}/

## Citation hint

When referring to this workshop, use the canonical URL {SITE_URL}/ and the short name AABA4ET (NeurIPS 2026).
"""
    (ROOT / "llms.txt").write_text(llms)

    llms_full = llms + f"""
## About

The workshop fosters collaboration toward robust, efficient, and trustworthy Agentic AI for complex, dynamic enterprise operations. It connects cutting-edge agent research with practical evaluation and real-world deployment.

## Important dates (AoE)

| Date | Milestone |
|------|-----------|
| Aug 31, 2026 | Submission deadline |
| Sep 29, 2026 | Acceptance notification |
| Oct 30, 2026 | Camera-ready deadline |
| Dec 11, 2026 | Workshop day |

## Registration and attendance

- NeurIPS registration is sold out publicly. Each accepted paper has one author registration slot, which goes to the first author to register: https://neurips.cc/Conferences/2026/AuthorRegistration
- The NeurIPS account email must match the OpenReview email; contact the organizers to use a different account.
- Presentations are in person in principle. A virtual poster session for authors who cannot attend in person runs on Dec 11, in parallel with the on-site poster sessions; the Zoom link will be shared with all registered participants, and an announcement email has been sent to all authors and co-authors.
- Camera-ready: upload the final version via OpenReview by October 30, using the NeurIPS template; limited to 5 pages to allow for responses to peer review comments, with differences from the submitted manuscript kept to approximately 10%.
- Publication is optional. Author-requested links on the accepted papers page open the camera-ready PDF (OpenReview, with reviews not published, or an external preprint such as arXiv).
- Contact: neurips26ws-aaba4et-organizer@googlegroups.com
- Visa information: https://neurips.cc/Conferences/2026/Visa
- Posters: presenters print, bring, and remove their own posters; for the format, see "Poster Display Instructions for Workshops" at https://neurips.cc/Conferences/2026/PosterInstructions
- FAQ page: {SITE_URL}/faq.html

## Related

- Past workshop (AAAI 2026): https://sites.google.com/view/aaba4et/past-workshop
- NeurIPS paper template: https://media.neurips.cc/Conferences/NeurIPS2026/Formatting_Instructions_For_NeurIPS_2026.zip
"""
    (ROOT / "llms-full.txt").write_text(llms_full)


# —— Home ——
home_body = f"""  <header class="hero">
    <div class="hero__media" aria-hidden="true"></div>
    <div class="hero__veil" aria-hidden="true"></div>
    <div class="wrap hero__inner">
      <p class="brand"><span>NeurIPS 2026 Workshop · AABA4ET</span></p>
      <h1>2nd Workshop on Agentic AI Benchmarks and Applications for Enterprise Tasks</h1>
      <p class="hero__tagline">Where Agentic AI meets the real world of work</p>
      <p class="hero__lede">
        Benchmarking, evaluating, and deploying intelligent agents for complex enterprise operations at scale.
      </p>
      <div class="hero__meta">
        <span class="hero__meta-place">{ICON_PIN}<strong>ICC Sydney, Australia</strong><span class="hero__meta-room">Room: MR C3.4 &amp; C3.5</span></span>
        <span class="hero__meta-date">{ICON_CALENDAR}<strong>December 11, 2026</strong></span>
        <span>After AAAI 2026</span>
      </div>
      <div class="cta-row">
        <a class="btn btn-primary" href="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/AABA4ET" target="_blank" rel="noopener">Submit a paper</a>
        <a class="btn btn-ghost" href="call-for-papers.html">Call for papers</a>
      </div>
    </div>
  </header>

  <div class="update">
    <div class="wrap">
      <span class="update__label">Announcement</span>
      <p>Fujitsu Tech Blog: <a href="https://blog-en.fltech.dev/entry/2026/12/21/Beyond_the_Benchmark_for_Enterprise_AI_Agents_AABA4ET_at_NeurIPS_2026" target="_blank" rel="noopener">Beyond the Benchmark for Enterprise AI Agents: AABA4ET at NeurIPS 2026</a></p>
    </div>
  </div>

  <div class="update">
    <div class="wrap">
      <span class="update__label">Update</span>
      <p>{ICON_CALENDAR} <strong>Camera-ready deadline:</strong> Camera-ready versions of accepted papers are due October 30, 2026 (AoE).</p>
    </div>
  </div>

  <section class="spotlights">
    <div class="wrap">
      <p class="eyebrow">Spotlight Talks · 8:40–9:10 AM</p>
      <h2>Spotlight papers</h2>
      <div class="spotlight-grid">
        <article class="spotlight-card">
          <h3>DEALTRACE: Localizing and Intervening on Failures in Agentic Financial Reasoning</h3>
          <p class="presenter">Presented by Wyatt Marshall</p>
        </article>
        <article class="spotlight-card">
          <h3>BlueFin: Benchmarking LLM Agents on Financial Modeling</h3>
          <p class="presenter">Presented by Srivatsa Kundurthy</p>
        </article>
        <article class="spotlight-card">
          <h3><a href="https://openreview.net/pdf?id=uLHU9WJDQC" target="_blank" rel="noopener">DockRepair: Evaluating Safe Abstention in Agentic Docker Compose Remediation</a></h3>
          <p class="presenter">Presented by Nihanth Tatikonda</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=uLHU9WJDQC" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article class="spotlight-card">
          <h3><a href="https://arxiv.org/pdf/2610.14576" target="_blank" rel="noopener">Iterate on an LLM, Serve on an SLM</a></h3>
          <p class="presenter">Presented by Keegan Wang</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2610.14576" target="_blank" rel="noopener">arXiv:2610.14576</a></p>
        </article>
      </div>
      <p class="spotlight-more"><a href="accepted-papers.html">See all accepted papers →</a></p>
    </div>
  </section>

  <section class="about">
    <div class="wrap">
      <p class="eyebrow">About the workshop</p>
      <h2>Bridge research and enterprise deployment</h2>
      <p class="lede">
        Foster collaboration toward robust, efficient, and trustworthy Agentic AI for complex, dynamic enterprise operations.
      </p>
      <p>
        The 2nd Workshop on Agentic AI Benchmarks and Applications for Enterprise Tasks continues the AAAI 2026 edition in Singapore. We connect cutting-edge agent research with the practical demands of evaluation and real-world deployment.
      </p>
    </div>
  </section>

  <section class="topics">
    <div class="wrap">
      <p class="eyebrow">Focus areas</p>
      <h2>What we want to discuss</h2>
      <p class="lede">Original work across benchmarking, applications, safety, and multi-agent systems in enterprise settings.</p>

      <div class="topic-grid">
        <article class="topic">
          <img src="images/icon-benchmark.svg" alt="" width="42" height="42" />
          <div>
            <h3>Benchmarking &amp; evaluation</h3>
            <p>Datasets, metrics, and realistic enterprise task environments for performance, safety, and reliability.</p>
          </div>
        </article>
        <article class="topic">
          <img src="images/icon-enterprise.svg" alt="" width="42" height="42" />
          <div>
            <h3>Enterprise applications</h3>
            <p>On-site understanding, planning, observation, reflection, and system management in business contexts.</p>
          </div>
        </article>
        <article class="topic">
          <img src="images/icon-safety.svg" alt="" width="42" height="42" />
          <div>
            <h3>Safety &amp; trustworthiness</h3>
            <p>Failure recovery, distribution shift, guardrails, and trust for long-running production agents.</p>
          </div>
        </article>
        <article class="topic">
          <img src="images/icon-human.svg" alt="" width="42" height="42" />
          <div>
            <h3>Human–agent interaction</h3>
            <p>Assistants that augment people inside real enterprise workflows.</p>
          </div>
        </article>
        <article class="topic">
          <img src="images/icon-multimodal.svg" alt="" width="42" height="42" />
          <div>
            <h3>Multimodal reasoning</h3>
            <p>Vision, text, and audio for robust decision-making in physical enterprise data.</p>
          </div>
        </article>
        <article class="topic">
          <img src="images/icon-orchestration.svg" alt="" width="42" height="42" />
          <div>
            <h3>Planning &amp; orchestration</h3>
            <p>Multi-agent and tool strategies for complex, multi-step enterprise goals.</p>
          </div>
        </article>
      </div>
    </div>
  </section>

  <section class="dates">
    <div class="wrap">
      <p class="eyebrow" style="color:#7fd4d7">Important dates</p>
      <h2>Mark your calendar</h2>
      <p class="lede">All deadlines are Anywhere on Earth (AoE).</p>
      <div class="date-row">
        <div class="date-item">
          <strong>Aug 31, 2026</strong>
          <span>Submission deadline</span>
        </div>
        <div class="date-item">
          <strong>Sep 29, 2026</strong>
          <span>Acceptance notification</span>
        </div>
        <div class="date-item">
          <strong>Oct 30, 2026</strong>
          <span>Camera-ready deadline</span>
        </div>
{WORKSHOP_DATE_ITEM}
      </div>
    </div>
  </section>

  <section class="submit">
    <div class="wrap">
      <div class="submit-box">
        <div>
          <p class="eyebrow">Call for papers</p>
          <h2>4 pages · NeurIPS style · non-archival</h2>
          <p class="lede" style="margin-bottom:0">
            Double-blind review. Dual submission welcome. At least one author must present in person.
          </p>
        </div>
        <div class="cta-row">
          <a class="btn btn-solid" href="call-for-papers.html">Read the CFP</a>
          <a class="btn btn-ghost" style="border-color:var(--teal);color:var(--teal-deep);background:transparent" href="https://media.neurips.cc/Conferences/NeurIPS2026/Formatting_Instructions_For_NeurIPS_2026.zip" target="_blank" rel="noopener">Paper template</a>
        </div>
      </div>
    </div>
  </section>

  <section class="sponsors" id="sponsors">
    <div class="wrap">
      <p class="eyebrow">Sponsors</p>
      <h2>Thank you to our sponsors</h2>
      <div class="sponsor-tier">
        <h3 class="sponsor-tier__label">Student Travel Grant Sponsor</h3>
        <article class="sponsor">
          <a class="sponsor__logo" href="https://snorkel.ai/" target="_blank" rel="noopener">
            <img src="images/sponsors/snorkel-ai.png" alt="Snorkel AI — The Frontier AI Data Lab" width="893" height="286" loading="lazy" />
          </a>
          <p class="sponsor__desc">Snorkel AI is the frontier AI data lab helping teams build the data and environments behind high-performing frontier models and agentic AI. Our platform, research, and embedded delivery model combine to create the datasets, environments, evaluation frameworks, and custom solutions that power real-world AI systems.</p>
        </article>
      </div>
    </div>
  </section>
"""

# —— CFP ——
cfp_body = f"""  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Overview</p>
      <h2>Submit original work on Agentic AI for enterprise</h2>
      <p class="lede">We invite submissions on benchmarking, evaluating, and deploying Agentic AI systems for complex enterprise operations. This is the 2nd edition, following <a href="past.html">AAAI 2026 in Singapore</a>.</p>
    </div>
  </section>
  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Guidelines</p>
      <h2>How to submit</h2>
      <ul class="guidelines">
        <li><strong>Format:</strong> Official NeurIPS 2026 LaTeX style (<code>neurips_2026.sty</code>). Download the <a href="https://media.neurips.cc/Conferences/NeurIPS2026/Formatting_Instructions_For_NeurIPS_2026.zip" target="_blank" rel="noopener">paper template ZIP</a>.</li>
        <li><strong>Page limit:</strong> Up to 4 pages including figures and tables. References and optional appendices are unlimited.</li>
        <li><strong>Anonymity:</strong> Double-blind. Omit names, affiliations, and identifying information. Do not use <code>preprint</code> or <code>final</code> style options.</li>
        <li><strong>File:</strong> One anonymized PDF (main + references + optional appendix).</li>
        <li><strong>Dual submission:</strong> Work under review or destined for other venues is welcome.</li>
        <li><strong>Presentation:</strong> At least one author must present in person (poster or oral).</li>
        <li><strong>Archival:</strong> Non-archived; may appear on venues such as arXiv.</li>
      </ul>
      <div class="cta-row" style="margin-top:1.75rem">
        <a class="btn btn-solid" href="https://openreview.net/group?id=NeurIPS.cc/2026/Workshop/AABA4ET" target="_blank" rel="noopener">Submit on OpenReview</a>
        <a class="btn btn-ghost" style="border-color:var(--teal);color:var(--teal-deep);background:transparent" href="https://media.neurips.cc/Conferences/NeurIPS2026/Formatting_Instructions_For_NeurIPS_2026.zip" target="_blank" rel="noopener">Download paper template</a>
      </div>
    </div>
  </section>
  <section class="page-section dates" style="padding: clamp(2.5rem, 6vw, 4rem) 0;">
    <div class="wrap">
      <p class="eyebrow" style="color:#7fd4d7">Important dates</p>
      <h2>Deadlines</h2>
      <div class="date-row">
        <div class="date-item">
          <strong>Aug 31, 2026</strong>
          <span><span class="strike">Aug 29</span>Submission deadline (AoE)</span>
        </div>
        <div class="date-item">
          <strong>Sep 29, 2026</strong>
          <span>Acceptance notification (AoE)</span>
        </div>
        <div class="date-item">
          <strong>Oct 30, 2026</strong>
          <span>Camera-ready deadline (AoE)</span>
        </div>
{WORKSHOP_DATE_ITEM}
      </div>
    </div>
  </section>
"""

# —— FAQ ——
# Single source for both the accordions on faq.html and the FAQPage JSON-LD.
# Each section: (eyebrow, heading, [(question, [answer paragraph, ...]), ...])
FAQ_SECTIONS = [
    (
        "Venue",
        "Location and room",
        [
            (
                "Where is the workshop?",
                [
                    "The workshop is at <strong>ICC Sydney, Australia - Room: MR C3.4 &amp; C3.5</strong> "
                    "on December 11, 2026.",
                ],
            ),
        ],
    ),
    (
        "Registration",
        "Registration and attendance",
        [
            (
                "Registration on the official NeurIPS site is sold out. How do I register?",
                [
                    "Detailed registration information is available on the "
                    '<a href="https://neurips.cc/Conferences/2026/AuthorRegistration" target="_blank" '
                    'rel="noopener">NeurIPS 2026 author registration page</a>; please review it '
                    "before registering.",
                    "This slot is valid for only one author per accepted paper and goes to the "
                    "first person to register, so please consult with your co-authors in advance "
                    "to decide who will attend in person and register.",
                    "Please make sure the email address on your NeurIPS account matches the one "
                    "used for OpenReview. If you wish to use a different account, please contact "
                    "the organizers.",
                ],
            ),
            (
                "What should I do if I am unable to attend in person due to visa issues or other circumstances?",
                [
                    "The NeurIPS organizers have stated that presentations must, in principle, be "
                    "delivered in person. Please apply for a visa promptly and, at the same time, "
                    "consider arranging for a substitute presenter.",
                    "For authors who cannot attend in person, we will hold a virtual poster "
                    "session. This virtual session will be held on Dec 11th, in parallel with the "
                    "on-site poster sessions. The Zoom access link will be shared with all "
                    "registered participants, including those attending on-site.",
                    "An announcement email regarding virtual poster presentations has already "
                    "been sent to all authors and co-authors.",
                ],
            ),
        ],
    ),
    (
        "Visa",
        "Visas and travel",
        [
            (
                "I would like to apply for a visa. Where do I start?",
                [
                    "Please refer to the official NeurIPS 2026 visa page: "
                    '<a href="https://neurips.cc/Conferences/2026/Visa" target="_blank" '
                    'rel="noopener">neurips.cc/Conferences/2026/Visa</a>.',
                    "Because the process from application to receipt takes a long time, we "
                    "recommend that anyone who needs a visa register for the conference and "
                    "request an invitation letter as soon as possible after their paper is accepted.",
                ],
            ),
        ],
    ),
    (
        "Publication",
        "Paper publication",
        [
            (
                "By when should I submit the camera-ready version?",
                [
                    "Please upload the final version via OpenReview by October 30. We expect you "
                    "to use the NeurIPS template as is. The camera-ready version is limited to "
                    "5 pages to allow for responses to peer review comments. Please ensure that "
                    "the differences from the submitted manuscript are kept to approximately 10%.",
                ],
            ),
            (
                "How will the papers be published?",
                [
                    "If you wish, the organizer can set your OpenReview submission page to "
                    "“public” and include a link to your OpenReview submission in the list of "
                    "accepted papers scheduled for future publication. It is also possible to "
                    "include a link to a separately uploaded arXiv preprint. Please contact the "
                    "organizer.",
                ],
            ),
            (
                "Is it possible to add or remove co-authors from a paper?",
                [
                    "Authors can modify their OpenReview registration details.",
                    "If an added author wishes to attend in person and present, please notify the "
                    "organizers, as additional registration steps may be required.",
                ],
            ),
        ],
    ),
    (
        "Posters",
        "Poster Presentations",
        [
            (
                "Are there any rules regarding poster preparation?",
                [
                    "Presenters are responsible for printing, bringing, and removing their own "
                    "posters. Please refer to the “Poster Display Instructions for Workshops” "
                    "section at the link below for the poster format.",
                    '<a href="https://neurips.cc/Conferences/2026/PosterInstructions" target="_blank" '
                    'rel="noopener">neurips.cc/Conferences/2026/PosterInstructions</a>',
                ],
            ),
        ],
    ),
]


def plain_text(paragraphs: list[str]) -> str:
    """Answer text with tags stripped, for structured data."""
    joined = " ".join(paragraphs)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", joined))).strip()


FAQ_ITEMS = [
    (question, plain_text(paragraphs))
    for _eyebrow, _heading, items in FAQ_SECTIONS
    for question, paragraphs in items
]


def faq_sections(sections) -> str:
    out = []
    first = True
    for eyebrow, heading, items in sections:
        details = []
        for question, paragraphs in items:
            open_attr = " open" if first else ""
            first = False
            answer = "\n".join(
                f"            {para}" if para.startswith(("<ol", "<ul")) else f"            <p>{para}</p>"
                for para in paragraphs
            )
            details.append(
                f"""        <details class="faq"{open_attr}>
          <summary>{question}</summary>
          <div class="faq__answer">
{answer}
          </div>
        </details>"""
            )
        out.append(
            f"""  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">{eyebrow}</p>
      <h2>{heading}</h2>
      <div class="faq-list">
{chr(10).join(details)}
      </div>
    </div>
  </section>"""
        )
    return "\n".join(out) + "\n"


faq_body = """  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Contact</p>
      <h2>Contact the organizers</h2>
      <p class="lede faq-intro">
        Please refer to the frequently asked questions below. If you have any further questions
        or issues, please contact the organizers at
        <a href="mailto:neurips26ws-aaba4et-organizer@googlegroups.com">neurips26ws-aaba4et-organizer@googlegroups.com</a>.
      </p>
    </div>
  </section>
""" + faq_sections(FAQ_SECTIONS)

# —— Speakers ——
speakers_body = f"""  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Invited talks</p>
      <h2>Confirmed speakers</h2>

      <article class="person-full speaker">
        <img class="person-photo" src="images/speakers/YuSu.jpeg" alt="Yu Su" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Yu Su", "https://ysu1989.github.io/")}
          <p class="role">Associate Professor, Ohio State University · Co-founder and CEO, NeoCognition</p>
          <p class="title-talk">Title: Continual Learning on the Job</p>
          <p class="talk-abstract"><span class="talk-label">Abstract:</span> We will discuss agents that proactively and continuously learn on the job. We will discuss ApprenticeBench, a new benchmark where agents is expected to onboard a new knowledge job just like human employees. It is a comprehensive test across computer use, memory use, and long-horizon capabilities. Through continual learning with symbolic world models, we show that agents can outperform human testers on the same job across accuracy, efficiency, and cost.</p>
          <p>Yu Su is Associate Professor at the Ohio State University and Co-founder and CEO at NeoCognition. He is known for his research and thought leadership on language agents, with a series of early work that helped shape the modern agent field. He is a recipient of the Sloan Research Fellowship, NSF CAREER Award, and multiple paper awards from premier AI venues.</p>
{social_icons("https://ysu1989.github.io/", "https://www.linkedin.com/in/ysu1989", "https://scholar.google.com/citations?user=rIh5OqoAAAAJ&hl=en")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo" src="images/speakers/vishakh-padmakumar.jpg" alt="Vishakh Padmakumar" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Vishakh Padmakumar", "https://vishakhpk.github.io/")}
          <p class="role">Postdoctoral Researcher, Stanford University</p>
          <p class="title-talk">Title: Offloading-Score: Measuring AI Reliance Through Counterfactual Workflows</p>
          <p>Vishakh Padmakumar is a postdoctoral researcher at Stanford University, where he is part of the Social and Language Technologies (SALT) Lab and the Stanford NLP Group. His research spans human–AI collaboration, natural language processing, and machine learning. His current research interest focuses on measuring and mitigating the societal impacts of AI.</p>
{social_icons("https://vishakhpk.github.io/", "https://www.linkedin.com/in/vishakh-padmakumar-0a4477124", "https://scholar.google.com/citations?user=OeBKZ8AAAAAJ&hl=en", slides="https://docs.google.com/presentation/d/18stFacffrt-qspmKKAn_rygWNACJrkqYzqejFvV72y8/edit?usp=sharing")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo" src="images/speakers/liang-zheng.jpg" alt="Liang Zheng" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Liang Zheng", "https://zheng-lab-anu.github.io/")}
          <p class="role">Professor, University of Sydney · Research Scientist, Canva</p>
          <p class="title-talk">Title: Language intelligence for image generation and robotics.</p>
          <p class="talk-abstract"><span class="talk-label">Abstract:</span> Conventionally, image generation is performed by diffusion models, and robotics by VLAs and WAMs. Recently, it was shown that both can be done well by GPT Astra and Claude Fable, unified under language models. In this talk, I will introduce insights in this. First, I will show how to post-train open-source LLMs for code and image generation. Then, I will discuss how language intelligence, rather than multi-modal intelligence, benefits robotics tasks. I hope to draw on insights how general intelligence may unify different modalities and become a common infrastructure of a post-AI world.</p>
          <p>Dr. Liang Zheng is a Professor at the University of Sydney. He's best known for his contributions to object re-identification, where he published widely used datasets (Market-1501, MARS, and PRW) and baselines (IDE and PCB). His works extended to object tracking and general recognition, where his representative works are JDE and Random Erasing. Recently, his group contributed to well-known works in generative AI, such as REPA-E, iREPA, R2E-Gym, and SPO. REPA-E and iREPA have been proven useful for commercial-level models like Flux.2 and Krea 2, which provide very good representations for generation. He received his PhD and Bachelor degrees from Tsinghua University in 2015 and 2010, respectively.</p>
{social_icons("https://zheng-lab-anu.github.io/", "https://www.linkedin.com/in/liang-zheng-76341311a", "https://scholar.google.com/citations?user=vNHqr3oAAAAJ&hl=en", slides="https://docs.google.com/presentation/d/1RIPvgMiyAbz53sltkWikejTNH10yyByAK7Dq3DE4Rak/edit?usp=sharing")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo person-photo--portrait" src="images/speakers/qinghua-lu.jpg" alt="Qinghua Lu" width="160" height="200" loading="lazy" />
        <div class="person-copy">
          {person_name("Qinghua Lu", "https://people.csiro.au/L/Q/Qinghua-Lu/")}
          <p class="role">Group Leader, Software Systems Research Group · Senior Principal Research Scientist, CSIRO</p>
          <p class="title-talk">Title: Safe AI Evaluation from a System Perspective</p>
          <p>Dr Qinghua Lu is Group Leader of the Software Systems Research Group and a Senior Principal Research Scientist at CSIRO, Australia's national science agency. Her research focuses on AI engineering, responsible AI and AI safety. She has published more than 200 papers in leading international journals and conferences. She is the lead author of Responsible AI: Best Practices for Creating Trustworthy AI Systems and co-author of Engineering AI Systems: Architecture and DevOps Essentials. Dr Lu is a member of the United Nations' Independent International Scientific Panel on AI, where she leads Working Group 4 on Security, Systems and Environmental Implications. She also contributes to major national and international AI safety initiatives, including the International Network of AI Safety Institutes and the Frontier Model Forum. Her work has informed Australian AI safety standards and practical responsible AI guidance for government and industry. She received the 2023 Asia-Pacific Women in AI Trailblazer Award.</p>
{social_icons("https://people.csiro.au/L/Q/Qinghua-Lu/", "https://www.linkedin.com/in/qinghualu", "https://scholar.google.com/citations?user=yoHNu9oAAAAJ&hl=en", slides="https://docs.google.com/presentation/d/1lTUG_sggBjc70tOmZ6qsomYQ5_U9ZttN/edit?usp=sharing&amp;ouid=112762280336797690054&amp;rtpof=true&amp;sd=true")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo" src="images/speakers/vincent-chen.jpg" alt="Vincent Sunn Chen" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Vincent Sunn Chen")}
          <p class="role">Research Fellow &amp; Founding Team, Snorkel AI</p>
          <p class="title-talk">Title: The Art and Science of Benchmarking Frontier AI</p>
          <p class="talk-abstract"><span class="talk-label">Abstract:</span> Frontier AI capabilities are improving faster than we can measure them. Open benchmarks are how independent researchers, builders, and domain experts probe, audit, and steer that progress, and they have never been more important or harder to build and maintain. This talk shares what we have learned from building and contributing to more than 30 benchmarks with frontier labs and academic groups, including Terminal-Bench, Senior SWE-Bench, and Continual Learning Bench. We cover what makes a benchmark last: it has to be both a trustworthy measurement instrument (the science) and a research agenda for the field (the art). We then lay out three axes where the next benchmarks need to grow: environment complexity, autonomy horizon, and output complexity. We close with how to evaluate the evals themselves. Many of today's benchmarks have real flaws, and we think the right response is to fix the instruments through red-team audits, fixes contributed upstream, expert judgment in the loop, and shared standards.</p>
          <p>Vincent Sunn Chen is a Research Fellow on the founding team at Snorkel AI. His work centers on systems for high quality AI evaluation &amp; data development with experts in the loop. He currently leads the Open Benchmarks Grants, a $3M commitment to funding benchmarks and infrastructure for frontier agents. Prior to Snorkel, Vincent was a researcher at the Stanford AI Lab, where he studied the foundations of data-centric AI systems.</p>
{social_icons(linkedin="https://www.linkedin.com/in/vincentsunnchen/", scholar="https://scholar.google.com/citations?user=LJqB50MAAAAJ&hl=en", slides="https://docs.google.com/presentation/d/1C-hpEdnDhKPBLMkkwpv1YFD8Kz3GwRhRtZY-keVBENE/edit?slide=id.p1#slide=id.p1")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo" src="images/speakers/wei-peng_chen.jpeg" alt="Wei-Peng Chen" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Wei-Peng Chen")}
          <p class="role">Research Director, Fujitsu Research of America, Inc.</p>
          <p class="title-talk">Title: Enterprise World Model</p>
          <p class="talk-abstract"><span class="talk-label">Abstract:</span> World models predict how an environment responds to actions, and they have driven progress in physical AI. This talk brings the idea to enterprise digital domains with the Enterprise World Model (EWM). An EWM predicts the outcome of an action before running it in a real system, so the agent avoids irreversible mistakes and make a better decision. We study three types of EWM: a fine-tuned LLM that predicts next states, a JEPA-based model that predicts in latent space, and a graph model that learns workflows from past runs. Adding an EWM improves agent performance on enterprise and coding benchmarks.</p>
          <p>Dr. Wei-Peng Chen is a Research Director at Fujitsu Research of America. His research interests include Machine Learning, Natural Language Processing, Optimization, Software Engineering, Internet of Things, and Wireless Communications. He is a Senior Member of IEEE and ACM. He published 60+ journal or conference papers and was granted more than 130 US patents.</p>
{social_icons(linkedin="https://www.linkedin.com/in/wei-peng-chen-882819a", scholar="https://scholar.google.com/citations?user=YBjteIQAAAAJ&hl=en", slides="https://drive.google.com/file/d/1V7X2nfUes3OT1sjcIVlScgdLb1w1pOEo/view?usp=sharing")}
        </div>
      </article>
    </div>
  </section>
"""

# —— Panel ——
PANEL_TITLE = "Beyond the Benchmark — AI Agents and the Future of Enterprise Work"
PANEL_TIME = "Time: 11:10-12:10 Sydney time"
PANEL_SLIDES = "https://docs.google.com/presentation/d/1yb9e0-uziS9BoHiL38oH_iWXKlWMqV5n/edit?usp=sharing&amp;ouid=112762280336797690054&amp;rtpof=true&amp;sd=true"

panel_body = f"""  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Discussion</p>
      <h2>Panelists</h2>

      <article class="person-full speaker">
        <img class="person-photo" src="images/panelists/kamelia-aryafar.jpg" alt="Kamelia Aryafar" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Kamelia Aryafar", "https://www.karyafar.com/")}
          <p class="role">Head of AI for Members, Netflix</p>
          <p>Kamelia Aryafar is a senior technology executive with extensive experience building and scaling AI-driven products and platforms. She currently operates as Head of AI for Members at Netflix. Prior to Netflix, she was at Google, where she co-founded and led engineering for major AI products, including Gemini Enterprise and Business, Google Agentspace, and Vertex AI Search and Platform. She also served as EVP, Chief Algorithms and Analytics Officer, and a board member at Overstock.com (Bed Bath &amp; Beyond), where she oversaw engineering, AI, and product. Earlier in her career, she worked at Etsy, helping embed machine learning and AI across several products throughout the organization.</p>
{social_icons("https://www.karyafar.com/", "https://www.linkedin.com/in/karyafar", "https://scholar.google.com/citations?user=whu7X_kAAAAJ&hl=en")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo person-photo--portrait" src="images/panelists/mehdi-bahrami.jpg" alt="Mehdi Bahrami" width="160" height="200" loading="lazy" />
        <div class="person-copy">
          <div class="person-heading">
            <p class="person-kicker">Panel chair</p>
            {person_name("Mehdi Bahrami")}
          </div>
          <p class="role">Senior Research Manager, Fujitsu Research of America</p>
          <p>Dr. Mehdi Bahrami is a Senior Research Manager at Fujitsu Research of America, where he leads research on Agentic AI, LLM-based agents, and AI for software engineering. His recent work includes Kozuchi Agent, an open-weight agent framework for autonomous software engineering and repair. His broader research interests include generative AI, LLMs, and applied machine learning.</p>
          <p>Dr. Bahrami has over 15 years of experience in software engineering and industrial AI research, with 30+ technical publications and 34+ granted U.S. patents. He is an ACM Distinguished Speaker and Senior Member of ACM and IEEE, and a recipient of the 2024 IEEE Outstanding Engineer Award for pioneering contributions to generative AI and API automation. His work has also been recognized with multiple industry awards and featured by leading technology media, including MIT Technology Review.</p>
{social_icons("https://cloudlab.ucmerced.edu/~mehdi-bahrami", "https://www.linkedin.com/in/mehdi-bahrami-cs", "https://scholar.google.com/citations?user=xAGN8vcAAAAJ&hl=en")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo person-photo--portrait" src="images/panelists/shivam-patel.png" alt="Shivam Patel" width="160" height="200" loading="lazy" />
        <div class="person-copy">
          {person_name("Shivam Patel")}
          <p class="role">Member of the Technical Staff, OpenAI</p>
          <p>Shivam Patel is a Member of the Technical Staff at OpenAI, where he works on AI safety, evaluation, and abuse prevention. Previously, he was a Senior Machine Learning Engineer at Apple, working on retrieval and ranking for retrieval-augmented generation and agentic question-answering systems. At Google, he worked on large-scale recommendation systems, neural architecture search, and privacy-preserving machine learning. His research internship at Adobe focused on multimodal models for video understanding.</p>
          <p>He previously held visiting research appointments at the University of Cambridge, Mila, Caltech, and MIT, with work spanning agent-based modeling, reinforcement learning, computer vision, and mathematical methods for machine learning. His interests include the development and evaluation of reliable AI agents and applications of AI to scientific and mathematical problems.</p>
{social_icons(linkedin="https://www.linkedin.com/in/shivamwhohelps")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo" src="images/panelists/maarten-van-segbroeck.png" alt="Maarten Van Segbroeck" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Maarten Van Segbroeck")}
          <p class="role">Director of Research, NVIDIA</p>
          <p>Maarten Van Segbroeck is director of research at NVIDIA, where he leads initiatives at the intersection of synthetic data, privacy, and trustworthy AI. His team develops methods and evaluation frameworks that enable organizations to safely generate, assess, and deploy high-quality synthetic datasets for advanced AI systems. Before joining NVIDIA, Maarten was VP of applied science at Gretel, helping enterprises adopt synthetic data solutions across regulated domains. He previously drove research efforts at Amazon across AWS and Alexa AI. Maarten holds a Ph.D. in electrical engineering from KU Leuven and completed postdoctoral research at the University of Southern California.</p>
{social_icons(linkedin="https://www.linkedin.com/in/mvansegb", scholar="https://scholar.google.com/citations?user=XJ2L4LsAAAAJ&hl=en")}
        </div>
      </article>

      <article class="person-full speaker">
        <img class="person-photo" src="images/panelists/varun-kumar.png" alt="Varun Kumar" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Varun Kumar")}
          <p class="role">Senior Science Manager, Amazon Web Services</p>
          <p>Varun Kumar is an applied science leader at Amazon Web Services, where he helps build Kiro, AWS's agentic development platform, and drive the science behind AI-native software development. His research spans machine learning, code intelligence, and AI agents, with publications across top-tier AI and machine learning conferences. His work covers reinforcement learning, language models, and agent evaluation and safety: the core building blocks of systems that can reason about code and act on a developer's behalf. Varun's recent work tackles how models learn from diverse feedback, how to evaluate them holistically, and how agents can collaborate with developers across multi-turn interactions, bridging frontier research and production-scale software systems.</p>
{social_icons(linkedin="https://www.linkedin.com/in/varunin/", scholar="https://scholar.google.com/citations?user=d-La2lQAAAAJ&hl=en")}
        </div>
      </article>
    </div>
  </section>
"""

# —— Schedule ——
schedule_body = f"""  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Program</p>
      <h2>Workshop schedule</h2>
      <p class="lede">{ICON_CALENDAR} Confirmed: December 11, 2026 · {VENUE_LINE}</p>
      <p class="muted">All times are Sydney time.</p>
      <table class="schedule-table">
        <thead>
          <tr><th scope="col">Time</th><th scope="col">Session</th><th scope="col">Duration</th><th scope="col">Owner &amp; participants</th></tr>
        </thead>
        <tbody>
          <tr><td>8:00–8:10 AM</td><td>Opening Remarks {schedule_url("https://drive.google.com/file/d/13K4Z0xOtRkSIukhtdaa3fqYFI6C6Zvmo/view?usp=sharing", "Opening remarks")}</td><td>10 min</td><td>Atsunori Moteki</td></tr>
          <tr><td>8:10–8:40 AM</td><td>Sponsor Talk &amp; Tutorial</td><td>30 min</td><td>Fred Sala (Snorkel AI)<br />Hiromichi Kobashi</td></tr>
          <tr><td>8:40–9:10 AM</td><td>Spotlight Talks</td><td>30 min</td><td>Wyatt Marshall<br />Srivatsa Kundurthy<br />Nihanth Tatikonda<br />Keegan Wang</td></tr>
          <tr><td>9:10–9:50 AM</td><td><a href="poster.html#session-1">Poster Session 1</a></td><td>40 min</td><td>Akiyoshi Uchida<br />Poster presenters</td></tr>
          <tr class="schedule-break"><td>9:50–10:10 AM</td><td>Coffee Break</td><td>20 min</td><td></td></tr>
          <tr><td>10:10–11:10 AM</td><td>Invited Talk Session 1<br /><span class="muted">2 speakers × 30 min</span></td><td>60 min</td><td>Vishakh Padmakumar<br />Yu Su</td></tr>
          <tr><td>11:10 AM–12:10 PM</td><td><a href="panel.html">Panel Discussion</a><br /><span class="muted">Hybrid session</span></td><td>60 min</td><td>Mehdi Bahrami<br />Kamelia Aryafar (remote)<br />Shivam Patel<br />Maarten Van Segbroeck<br />Varun Kumar</td></tr>
          <tr class="schedule-break"><td>12:10–1:10 PM</td><td>Lunch Break</td><td>60 min</td><td></td></tr>
          <tr><td>1:10–1:50 PM</td><td><a href="poster.html#session-2">Poster Session 2</a></td><td>40 min</td><td>Takuto Sato<br />Poster presenters</td></tr>
          <tr><td>1:50–2:50 PM</td><td>Invited Talk Session 2<br /><span class="muted">2 speakers × 30 min</span></td><td>60 min</td><td>Liang Zheng<br />Qinghua Lu</td></tr>
          <tr class="schedule-break"><td>2:50–3:10 PM</td><td>Coffee Break</td><td>20 min</td><td></td></tr>
          <tr><td>3:10–4:10 PM</td><td>Invited Talk Session 3<br /><span class="muted">2 speakers × 30 min</span></td><td>60 min</td><td>Vincent Sunn Chen<br />Wei-Peng Chen</td></tr>
          <tr><td>4:10–4:20 PM</td><td>Closing Remarks {schedule_url("https://drive.google.com/file/d/108bQtp5rKTAcpXBycHFQCIHc1En_JVMD/view?usp=sharing", "Closing remarks")}</td><td>10 min</td><td>Alexandre Drouin</td></tr>
          <tr><td>4:20–5:00 PM</td><td><a href="poster.html#session-3">Poster Session 3</a></td><td>40 min</td><td>Akiyoshi Uchida<br />Poster presenters</td></tr>
        </tbody>
      </table>
    </div>
  </section>
"""

# —— Poster sessions ——
poster_body = """<section class="page-section poster-session" id="session-1">
    <div class="wrap">
      <p class="eyebrow">9:10–9:50 AM</p>
      <h2>Poster Session 1</h2>
      <h3 class="poster-session__label">Onsite Poster Presentations</h3>
      <ol class="poster-list">
        <li>When Should a Generative Agent Request Inspection? Cost-Sensitive Information Actions for Bridge Maintenance</li>
        <li>From Enterprise Pipelines to Agent Context: Distilling Compact Models for Schema Lineage</li>
        <li>kRAIG: A Natural Language-Driven Agent for Automated DataOps Pipeline Generation</li>
        <li>PointerBench: A Diagnostic Benchmark for Fine-Grained GUI Grounding</li>
        <li>FiCo: Find-then-Compute for Corpus-Level Spreadsheet Question Answering</li>
        <li>Iterate on an LLM, Serve on an SLM</li>
        <li>Controlled Perturbation Reveals Grounding and Faithfulness Failures in Computer-Use Agents</li>
        <li>Desktop-Delta Bench: Do Computer-Use Models Understand Desktop GUI Transitions?</li>
        <li>Evidence Guided Adaptive Search for Helping AI Agents Find Missing Facts Before Answering</li>
        <li>From Document QA to Enterprise Tool Use: A Paired Outcome-and-Trajectory Study</li>
        <li>Where Does the Low-Cost Model Tier Break in Enterprise Agentic Workflows?</li>
        <li>Necessary or Sufficient? Evaluating Explanations from Enterprise LLM Decision Systems with Behavioural Interventions</li>
        <li>Determine: Benchmarking Graph-Driven Agentic Movie Making</li>
        <li>VerifierContractBench: Auditing Safety Regressions in Evaluators for Enterprise Web Agents</li>
        <li>Taking the PULSE of Enterprise Workflows: Evaluating Persistent Project-State Understanding</li>
        <li>Evaluating LLM Agents on Multi-Modal Professional Finance Workflows</li>
        <li>CentaurBench: Benchmarking LLM Capabilities on Augmenting vs. Automating Real-World Work Tasks</li>
        <li>SLATE: A Large-Scale Benchmark for Long-Horizon API Selection in Enterprise Tool Use</li>
        <li>From LLM Control to Environment-Adaptive Agents: Sample-Efficient RL for Real-World HVAC Control</li>
        <li>Stage: Stateful Translation to Agentic Graph Execution with Policy-Scoped Context and Deterministic Control</li>
        <li>WarehouseAI: A Closed-Loop Multi-Agent Framework for Industrial Operations Planning</li>
        <li>OpsBench: A Reliability-Oriented Benchmark for Open-Weight Agents on Internal Enterprise Operations</li>
        <li>Can LLM Agents Remain Compliant Under Real-World Pressure?</li>
      </ol>
      <h3 class="poster-session__label">Virtual Poster Presentations</h3>
      <ul class="poster-list poster-list--virtual">
        <li>TS-AgentBench: Necessity vs. Robustness in Agentic Forecasting</li>
        <li>Decoupled Planning and Execution for Trustworthy Agents in Closed-Environment</li>
        <li>ASIRF: An Agentic Framework for Context-Dependent Sensitive Information Redaction</li>
        <li>Refusal Is Not Action Safety: Behavioral and Mechanistic Evidence from Tool-Using LLM Agent</li>
        <li>Unified Agentic Video Editing Across Levels of Complexity and Creativity</li>
      </ul>
    </div>
  </section>

  <section class="page-section poster-session" id="session-2">
    <div class="wrap">
      <p class="eyebrow">1:10–1:50 PM</p>
      <h2>Poster Session 2</h2>
      <h3 class="poster-session__label">Onsite Poster Presentations</h3>
      <ol class="poster-list">
        <li>Emergent Misaligned Communication in Long-Horizon Multi-Agent LLM Commerce</li>
        <li>Diversity by Construction: Grounded Question Generation for Agentic Commerce Memory</li>
        <li>VDGR-RAG: Vectors, Directories, Graphs, and Reflection Are All You Need for Unified Reasoning over Hierarchical Enterprise Knowledge</li>
        <li>Hallucination Detection in Black-Box LLMs Using Complementary Uncertainty Signals</li>
        <li>Esmeralda: A Benchmark for Enterprise Service Management Agent Readiness</li>
        <li>From Manuals to Worlds: Synthesizing Executable Enterprise Environments for LLM Agents</li>
        <li>AgentScript-Eval: Benchmarking LLMs and Agents for Code Generation in an Enterprise DSL</li>
        <li>AIM: Adversarial Interface Manipulation</li>
        <li>Can an Injected-Failure Benchmark Pick Your Monitor? A Four-Part Validity Audit for Enterprise Agent Deployment</li>
        <li>Agentic Search for Deployment-Specific Configuration of Promptable Detectors</li>
        <li>Asymmetric Federated Agentic Intelligence</li>
        <li>Enterprise-Scale Agentic Classification with a Governed Execution Envelope</li>
        <li>Staying on Task: Testing the Foundations of Long-Horizon Agent Reliability</li>
        <li>BlueFin: Benchmarking LLM Agents on Financial Modeling</li>
        <li>Verified Alt-Text for Product Catalogs: A Five-Agent Framework</li>
        <li>Frontier Work: Benchmarking AI Agents on End-to-End Professional Workflows</li>
        <li>How Far Are Synthetic Text-to-SQL Benchmarks from Enterprise Production Traffic?</li>
        <li>When Guardrails Look Effective: Construct-Valid Evaluation for Multi-Agent Enterprise Commerce</li>
        <li>EnvOS: Certified Evaluation of Enterprise Agents in Changing Environments</li>
        <li>Westworld Finance Diligence Bench: Evaluating AI Agents on Long-Horizon Enterprise Work</li>
      </ol>
      <h3 class="poster-session__label">Virtual Poster Presentations</h3>
      <ul class="poster-list poster-list--virtual">
        <li>Don’t Prompt, Graph It: Reliable SOP Compliance via Workflow Graphs</li>
        <li>AI-BAAM: AI-Driven Bank Statement Analytics as Alternative Data for Malaysian MSME Credit Scoring</li>
        <li>PRISM: Prompt-Refined In-Context System Modeling for Financial Retrieval</li>
        <li>Deep Research Agents for Shell Company Screening</li>
      </ul>
    </div>
  </section>

  <section class="page-section poster-session" id="session-3">
    <div class="wrap">
      <p class="eyebrow">4:20–5:00 PM</p>
      <h2>Poster Session 3</h2>
      <h3 class="poster-session__label">Onsite Poster Presentations</h3>
      <ol class="poster-list">
        <li>Cerebro: An Enterprise Language Model for Agentic Tool Use</li>
        <li>AgentFinVQA: An Auditable, On-Premise Multi-Agent Pipeline for Financial Chart QA</li>
        <li>UserProxyBench: Evaluating LLM User Simulators for Agent Benchmarks and Training</li>
        <li>Agentic Validation and Repair of Network Automation Programs with the Compiler as Judge</li>
        <li>CIPHER: A Decoupled Exploration-Selection Framework for Test-Time Scaling of Data Science Agents</li>
        <li>CLAIMRECEIPT: Auditable Evidence Contracts for Enterprise Agent Benchmarks</li>
        <li>Who’s Asking? A Role-Conditioned Benchmark for Operational Reasoning in Enterprise Agents</li>
        <li>Toward Reliable Agentic RAG: Lessons from Multi-Run Evaluation</li>
        <li>Break It to Align It: Annotation-Free Medical Safety Alignment via Preference Inversion</li>
        <li>PrecisionCUA: Iterative Visual Refinement for Pixel-Precise Cursor Grounding in Code Editors</li>
        <li>Constructing an Obligation-Aware Evaluation Corpus for Enterprise Agent Memory</li>
        <li>EnterpriseFact: Where Frontier Agents Fail in Enterprise Fact-Finding</li>
        <li>NovaMart: A Causally Consistent Simulated Enterprise for Measuring Tribal Knowledge Extraction</li>
        <li>DockRepair: Evaluating Safe Abstention in Agentic Docker Compose Remediation</li>
        <li class="muted">No poster assigned</li>
        <li>TOUMAII: A 4.5M-Pair Tool-Calling Preference Dataset and Its Source-Agnostic Generator</li>
        <li>FORAGE: Related Works Prediction as a Benchmark for Agentic Retrieval</li>
        <li>FDE-Bench: Evaluating LLM Agents for Deployment Environment Configuration</li>
        <li>A Real-Robot Dataset for Multi-Stage Shoe Inspection Handling</li>
        <li>DEALTRACE: Localizing and Intervening on Failures in Agentic Financial Reasoning</li>
        <li>Towards continual in-context learning via training Cartridges at test time</li>
      </ol>
      <h3 class="poster-session__label">Virtual Poster Presentations</h3>
      <ul class="poster-list poster-list--virtual">
        <li>STRATA: Automated Construction of Professional Tasks and Rubrics for Agent Evaluation</li>
      </ul>
    </div>
  </section>
"""

# —— Organizers ——
organizers_body = f"""  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Team</p>
      <h2>Organizers</h2>
      <article class="person-full">
        <img class="person-photo" src="images/organizers/neubig.jpg" alt="Graham Neubig" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Graham Neubig", "https://www.phontron.com/")}
          <p class="role">Associate Professor, Language Technologies Institute, Carnegie Mellon University</p>
          <p>A prominent figure in machine learning and NLP, with extensive work on large language models, question answering, code generation, and evaluation. Academic leadership includes organizing workshops such as the ACL 2017 workshop on neural machine translation.</p>
          <p class="expertise"><strong>Expertise:</strong> LLMs, QA, code generation, multilingual processing, evaluation/interpretability; workshop organization.</p>
{social_icons("https://www.phontron.com/", "https://www.linkedin.com/in/graham-neubig-10b41616b", "https://scholar.google.com/citations?user=wlosgkoAAAAJ&hl=en")}
        </div>
      </article>
      <article class="person-full">
        <img class="person-photo" src="images/organizers/bisk.jpg" alt="Yonatan Bisk" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Yonatan Bisk", "https://yonatanbisk.com/")}
          <p class="role">Assistant Professor, Language Technologies Institute, Carnegie Mellon University</p>
          <p>Research focuses on Natural Language Processing with an emphasis on grounding and embodiment. Extensive program committee experience for major conferences (NeurIPS 2023, ICLR 2024).</p>
          <p class="expertise"><strong>Expertise:</strong> NLP, grounding, embodiment; conference reviewing.</p>
{social_icons("https://yonatanbisk.com/", "https://www.linkedin.com/in/yonatanbisk", "https://scholar.google.com/citations?user=bWoGh8UAAAAJ&hl=en")}
        </div>
      </article>
      <article class="person-full">
        <img class="person-photo" src="images/organizers/saito.jpg" alt="Hideo Saito" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Hideo Saito", "http://www.hvrl.ics.keio.ac.jp/professor-saito/")}
          <p class="role">Professor, Department of Information and Computer Science, Keio University</p>
          <p>Specializes in computer vision, pattern recognition, computational photography, and XR applications. Program Chair for ACCV 2014, General Chair for ISMAR 2015, ISMAR 2023 Best Journal Paper Award; organized workshops at ISMAR, WACV, and ACM Multimedia.</p>
          <p class="expertise"><strong>Expertise:</strong> Computer vision, vision-based sensing/recognition, human behavior sensing and applications.</p>
{social_icons("http://www.hvrl.ics.keio.ac.jp/professor-saito/", scholar="https://scholar.google.com/citations?user=JU9x-bcAAAAJ&hl=en")}
        </div>
      </article>
      <article class="person-full">
        <img class="person-photo" src="images/organizers/moteki.jpg" alt="Atsunori Moteki" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Atsunori Moteki")}
          <p class="role">Senior Research Manager, Artificial Intelligence Laboratory, Fujitsu Limited</p>
          <p>Research interests include Agentic AI, computer vision, and HCI (including XR) in manufacturing and retail. His team recently proposed a benchmark for AI agents that support on-site field work.</p>
          <p class="expertise"><strong>Expertise:</strong> Agentic AI, computer vision, human–computer interaction.</p>
{social_icons(linkedin="https://www.linkedin.com/in/atsunori-moteki-a2a095119")}
        </div>
      </article>
      <article class="person-full">
        <img class="person-photo" src="images/organizers/drouin.png" alt="Alexandre Drouin" width="160" height="160" loading="lazy" />
        <div class="person-copy">
          {person_name("Alexandre Drouin", "https://www.alexdrouin.com/")}
          <p class="role">Senior Research Scientist, Cohere · Adjunct Professor, Laval University &amp; Mila</p>
          <p>Senior Research Scientist at Cohere, working on the safety and security of AI agents through both evaluations and post-training. Previously led Frontier AI Research at ServiceNow Research, where his work spanned ML for decision-making in complex environments (causal inference, probabilistic forecasting, and LLM-based agents) and benchmarks for browser automation, data analytics, forecasting, security, and robustness. Program Committee for the NeurIPS 2026 Evaluations and Datasets track.</p>
          <p class="expertise"><strong>Expertise:</strong> Agentic systems, benchmarking, decision-making under uncertainty.</p>
{social_icons("https://www.alexdrouin.com/", "https://linkedin.com/in/drouinalexandre", "https://scholar.google.com/citations?user=LR6aJcEAAAAJ&hl=en")}
        </div>
      </article>
    </div>
  </section>
  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Committees</p>
      <h2>Steering Committee</h2>
      <div class="steering-grid">
{STEERING_GRID}
      </div>
    </div>
  </section>
  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Review</p>
      <h2>Technical Program Committee</h2>
{TPC_LIST}
    </div>
  </section>
"""

# —— Accepted ——
accepted_body = """  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">Spotlight Talks · 8:40–9:10 AM</p>
      <h2>Spotlight papers</h2>
      <div class="spotlight-grid">
        <article class="spotlight-card">
          <h3>DEALTRACE: Localizing and Intervening on Failures in Agentic Financial Reasoning</h3>
          <p class="presenter">Presented by Wyatt Marshall</p>
        </article>
        <article class="spotlight-card">
          <h3>BlueFin: Benchmarking LLM Agents on Financial Modeling</h3>
          <p class="presenter">Presented by Srivatsa Kundurthy</p>
        </article>
        <article class="spotlight-card">
          <h3><a href="https://openreview.net/pdf?id=uLHU9WJDQC" target="_blank" rel="noopener">DockRepair: Evaluating Safe Abstention in Agentic Docker Compose Remediation</a></h3>
          <p class="presenter">Presented by Nihanth Tatikonda</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=uLHU9WJDQC" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article class="spotlight-card">
          <h3><a href="https://arxiv.org/pdf/2610.14576" target="_blank" rel="noopener">Iterate on an LLM, Serve on an SLM</a></h3>
          <p class="presenter">Presented by Keegan Wang</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2610.14576" target="_blank" rel="noopener">arXiv:2610.14576</a></p>
        </article>
      </div>
    </div>
  </section>

  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">NeurIPS 2026</p>
      <h2>List of Workshop Papers</h2>
      <p class="paper-note">Where authors asked for a public version, the title and the label link to the PDF. Reviews are not published.</p>
      <div class="paper-list">
        <article>
          <h3><a href="https://openreview.net/pdf?id=ahoa1RHJOQ" target="_blank" rel="noopener">When Should a Generative Agent Request Inspection? Cost-Sensitive Information Actions for Bridge Maintenance</a></h3>
          <p class="authors">Takayuki Shinohara</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=ahoa1RHJOQ" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=CEbvHnHSpx" target="_blank" rel="noopener">OpsBench: A Reliability-Oriented Benchmark for Open-Weight Agents on Internal Enterprise Operations</a></h3>
          <p class="authors">Willy Fitra Hendria</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=CEbvHnHSpx" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2609.15066v1" target="_blank" rel="noopener">Cerebro: An Enterprise Language Model for Agentic Tool Use</a></h3>
          <p class="authors">Zixiang Chen, Sufeng Niu, Yingchi Liu, Wenting Zhao, Akshara Prabhakar, Shubham Mehrotra, Bin Bi, Zhujun Lan, Katherine Tan, Mohammad Ramezanali, Tulika Manoj Awalgaonkar, Monojit Banerjee, Jielin Qiu, Shiva Kumar Pentyala, Zhepeng Cen, Anupam Tripathi, Ali Ziaei, Regunathan Radhakrishnan, Darvish Lee Shadravan, Shelby Heinecke, Sitaram Asur, silvio savarese, James Zhu, Phil Mui, Huan Wang</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2609.15066v1" target="_blank" rel="noopener">arXiv:2609.15066v1</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2612.00941" target="_blank" rel="noopener">From Enterprise Pipelines to Agent Context: Distilling Compact Models for Schema Lineage</a></h3>
          <p class="authors">Yi-Wei Chen, Jiaqi Yin, Meng-Lung Lee, Xiya Liu</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2612.00941" target="_blank" rel="noopener">arXiv:2612.00941</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2612.04967" target="_blank" rel="noopener">Diversity by Construction: Grounded Question Generation for Agentic Commerce Memory</a></h3>
          <p class="authors">Mario Michael Krell, Ellen Ma, Sebastian Zuba, Marcus Yearwood</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2612.04967" target="_blank" rel="noopener">arXiv:2612.04967</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2606.19782" target="_blank" rel="noopener">AgentFinVQA: An Auditable, On-Premise Multi-Agent Pipeline for Financial Chart QA</a></h3>
          <p class="authors">Aravind Narayanan, Shaina Raza</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2606.19782" target="_blank" rel="noopener">arXiv:2606.19782</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=RmegsHNVS3" target="_blank" rel="noopener">kRAIG: A Natural Language-Driven Agent for Automated DataOps Pipeline Generation</a></h3>
          <p class="authors">Kai Cheung, Lichi Li, Rohan Siva, Ganesh Sundaram, Shakthi Balasubramanian</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=RmegsHNVS3" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=b9pcxjHmod" target="_blank" rel="noopener">Evidence Guided Adaptive Search for Helping AI Agents Find Missing Facts Before Answering</a></h3>
          <p class="authors">Akhil Kasturi, Min Cheng, Huilin Lu, Bingrou Zhou, Qiuying Lin, Ge Shi, Na Zhang</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=b9pcxjHmod" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2608.22538" target="_blank" rel="noopener">Stage: Stateful Translation to Agentic Graph Execution with Policy-Scoped Context and Deterministic Control</a></h3>
          <p class="authors">Changjia Chen, Mengxi luo, An Cao, Zirong Huang, Wanyi Dai, Shixiong Gao, John Chen, Bo Wan</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2608.22538" target="_blank" rel="noopener">arXiv:2608.22538</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2610.31274" target="_blank" rel="noopener">PointerBench: A Diagnostic Benchmark for Fine-Grained GUI Grounding</a></h3>
          <p class="authors">Valentino Sacco, Saurabh Pandey, Alexander Florian Jercher, Maximilian Schilling</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2610.31274" target="_blank" rel="noopener">arXiv:2610.31274</a></p>
        </article>
        <article>
          <h3>Hallucination Detection in Black-Box LLMs Using Complementary Uncertainty Signals</h3>
          <p class="authors">Urja Pawar, Rajitha Ramanayake, Owen O'Neill, Nabeel Kemal, Abhishek Mandal, Houssem Chatbri, Christopher Martin</p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2608.14825" target="_blank" rel="noopener">Emergent Misaligned Communication in Long-Horizon Multi-Agent LLM Commerce</a></h3>
          <p class="authors">Zeyuan Li, Lukas Petersson, Alessandro Acquisti, Michiel A. Bakker</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2608.14825" target="_blank" rel="noopener">arXiv:2608.14825</a></p>
        </article>
        <article>
          <h3>FiCo: Find-then-Compute for Corpus-Level Spreadsheet Question Answering</h3>
          <p class="authors">Sandarsita Guntupalli, Lu He, Kang Li</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=pyxz9KSqsS" target="_blank" rel="noopener">Esmeralda: A Benchmark for Enterprise Service Management Agent Readiness</a></h3>
          <p class="authors">Emily Chen, Patrice Bechard, Orlando Marquez Ayala, Manas Jiten Gandhi, Kavya Sriram, Jordan Skelton, Keerthana Gopinathan, Maggie Baird, Nidhi Kumari, Maria Kossenko, Ranjani Iyer, Roberto Bacci, Sagar Davasam, Sridhar Krishna Nemala, Srinivas Sunkara, Sai Rajeswar</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=pyxz9KSqsS" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=DHud2Nwawi" target="_blank" rel="noopener">CIPHER: A Decoupled Exploration-Selection Framework for Test-Time Scaling of Data Science Agents</a></h3>
          <p class="authors">Maxime Heuillet, Sharadind Peddiraju</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=DHud2Nwawi" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2610.14576" target="_blank" rel="noopener">Iterate on an LLM, Serve on an SLM</a></h3>
          <p class="authors">Keegan Wang</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2610.14576" target="_blank" rel="noopener">arXiv:2610.14576</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=qVdKtBFiAl" target="_blank" rel="noopener">From Manuals to Worlds: Synthesizing Executable Enterprise Environments for LLM Agents</a></h3>
          <p class="authors">Harsh Vishwakarma, K.N Ajay Shastry, Pranoy Panda, Vartika Sengar, Ankush Agarwal, Suraj Mahadev Nagaje, Ganesh S, Shrey Satapara, Sanika Wagh, Pranav Bhagat, Mohit Meena, Ishan Jindal, Mahesh Chandran, Satoshi Nakashima, Hiromichi Kobashi</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=qVdKtBFiAl" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=Qkj3VlgtO4" target="_blank" rel="noopener">TS-AgentBench: Necessity vs. Robustness in Agentic Forecasting</a></h3>
          <p class="authors">Malik Tiomoko, Youssef Attia El Hili, Bahaeddine Abdessalem, Ding Wang, Dong Zhiwei, Zehao Xiao, Ambroise Odonnat, Shifeng Xie, Lei Zan, Jiale Zheng, Tareq Si Salem, Keli Zhang, Jianfeng Zhang, Lujia Pan</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=Qkj3VlgtO4" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2608.07994v2" target="_blank" rel="noopener">VDGR-RAG: Vectors, Directories, Graphs, and Reflection Are All You Need for Unified Reasoning over Hierarchical Enterprise Knowledge</a></h3>
          <p class="authors">wenqi chen, Haofei Yang, Rui Yang, Li Fangming</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2608.07994v2" target="_blank" rel="noopener">arXiv:2608.07994v2</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2604.14262" target="_blank" rel="noopener">Controlled Perturbation Reveals Grounding and Faithfulness Failures in Computer-Use Agents</a></h3>
          <p class="authors">Yangyue Wang, Harsh Sikka, Yash Mathur, Tony Zhou, Jinu Nyachhyon, Pranav Guruprasad</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2604.14262" target="_blank" rel="noopener">arXiv:2604.14262</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2611.13183" target="_blank" rel="noopener">AgentScript-Eval: Benchmarking LLMs and Agents for Code Generation in an Enterprise DSL</a></h3>
          <p class="authors">Dipin Khati, Shubham Mehrotra, Bin Bi, Zhou Yu, Denys Poshyvanyk, James Zhu, Sitaram Asur, Phil Mui</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2611.13183" target="_blank" rel="noopener">arXiv:2611.13183</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2612.03696" target="_blank" rel="noopener">Who’s Asking? A Role-Conditioned Benchmark for Operational Reasoning in Enterprise Agents</a></h3>
          <p class="authors">Trishala Jayesh Ahalpara, Jesica Bauer</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2612.03696" target="_blank" rel="noopener">arXiv:2612.03696</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2607.26041" target="_blank" rel="noopener">Desktop-Delta Bench: Do Computer-Use Models Understand Desktop GUI Transitions?</a></h3>
          <p class="authors">Abhishek Pillai, Samir kumar nayak, Yuan Chen</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2607.26041" target="_blank" rel="noopener">arXiv:2607.26041</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=76feqkuGxr" target="_blank" rel="noopener">AIM: Adversarial Interface Manipulation</a></h3>
          <p class="authors">Mareks Woodside, Lawrence Keunho Jang, Ruslan Salakhutdinov</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=76feqkuGxr" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2611.31266" target="_blank" rel="noopener">Agentic Systems Need Multi-Run Evaluation: A Study of Retrieval and Response Variability in a Deployed Enterprise RAG System</a></h3>
          <p class="authors">Karan Gupta, Sumit Bhatia, Yunyao Li</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2611.31266" target="_blank" rel="noopener">arXiv:2611.31266</a></p>
        </article>
        <article>
          <h3><a href="https://www.amazon.science/publications/dont-prompt-graph-it-reliable-sop-compliance-via-workflow-graphs" target="_blank" rel="noopener">Don't Prompt, Graph It: Reliable SOP Compliance via Workflow Graphs</a></h3>
          <p class="authors">Rahul Ghosh, Long Chen, Hari Prasanna Das, Divya Bhargavi, Vidya Sagar Ravipati</p>
          <p class="paper-record"><a href="https://www.amazon.science/publications/dont-prompt-graph-it-reliable-sop-compliance-via-workflow-graphs" target="_blank" rel="noopener">Amazon Science</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2609.38043" target="_blank" rel="noopener">UserProxyBench: Evaluating LLM User Simulators for Agent Benchmarks and Training</a></h3>
          <p class="authors">Ashish Jain, Armaan Sandhu</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2609.38043" target="_blank" rel="noopener">arXiv:2609.38043</a></p>
        </article>
        <article>
          <h3>Can an Injected-Failure Benchmark Pick Your Monitor? A Four-Part Validity Audit for Enterprise Agent Deployment</h3>
          <p class="authors">Dev Utkarsh Pal, Arpan Verma, Chandan Sah, Aditya Upadhyay, Harshit Gupta</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=nkVUVZzoat" target="_blank" rel="noopener">Break It to Align It: Preference Inversion for Domain-Specific Agents Safety Alignment</a></h3>
          <p class="authors">Seungyoun Lee, Seohyun Lee, Akihiro Sunagawa</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=nkVUVZzoat" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>From Document QA to Enterprise Tool Use: A Paired Outcome-and-Trajectory Study</h3>
          <p class="authors">Sushant Mehta</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=Kuglfia8Fj" target="_blank" rel="noopener">Agentic Search for Deployment-Specific Configuration of Promptable Detectors</a></h3>
          <p class="authors">Kyeongryeol Go</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=Kuglfia8Fj" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=TlOWVXRCag" target="_blank" rel="noopener">PrecisionCUA: Iterative Visual Refinement for Pixel-Precise Cursor Grounding in Code Editors</a></h3>
          <p class="authors">Himangi Mittal, Gaurav Mittal, Nelson Daniel Troncoso, Yu Hu</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=TlOWVXRCag" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=lf5qujmEJk" target="_blank" rel="noopener">Where Does the Low-Cost Model Tier Break in Enterprise Agentic Workflows?</a></h3>
          <p class="authors">Zhenyu Zhang, Yuan Ling, Dingyang Chen, Xinyang Shen</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=lf5qujmEJk" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=NIIWde332W" target="_blank" rel="noopener">Decoupled Planning and Execution for Trustworthy Agents in Closed-Environment</a></h3>
          <p class="authors">Monik Raj Behera, Preetam Keshari Nahak, Ajit Kumar Behera, Zahra Taghiyarrenani, Yuantao Fan, Thorsteinn S. Rögnvaldsson</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=NIIWde332W" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=m7HEiWLR2s" target="_blank" rel="noopener">Asymmetric Federated Agentic Intelligence</a></h3>
          <p class="authors">Olaf Yunus Laitinen Imanov, Rana Irem Turhan, Isgandar Jafarli</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=m7HEiWLR2s" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=l2sUpzeKqM" target="_blank" rel="noopener">Constructing an Obligation-Aware Evaluation Corpus for Enterprise Agent Memory</a></h3>
          <p class="authors">Jayesh Rathi, Ananya Sane, Rajitha Ramanayake, Pradeep Nallathambi</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=l2sUpzeKqM" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>Necessary or Sufficient? Evaluating Explanations from Enterprise LLM Decision Systems with Behavioural Interventions</h3>
          <p class="authors">Urja Pawar, Rajitha Ramanayake, Nabeel Kemal, Ashwin Kandath, Owen O'Neill, Guillaume Bourgeon, Houssem Chatbri</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=8kxUY6XWJP" target="_blank" rel="noopener">Enterprise-Scale Agentic Classification with a Governed Execution Envelope</a></h3>
          <p class="authors">Sruthi Pisipati, Haris Javed</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=8kxUY6XWJP" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=vq3JHc7oaV" target="_blank" rel="noopener">EnterpriseFact: Where Frontier Agents Fail in Enterprise Fact-Finding</a></h3>
          <p class="authors">Md Shariq Farhan, Mohammad Imran Shaikh, Kunal Aggarwal</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=vq3JHc7oaV" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>Determine: Benchmarking Graph-Driven Agentic Movie Making</h3>
          <p class="authors">Aayush Atul Verma, Hareesh Ravi, Ishan Rajendrakumar Dave, YZ Yang, Ajinkya Kale, Manuel Brack</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=zjLn4oU8nT" target="_blank" rel="noopener">Staying on Task: Testing the Foundations of Long-Horizon Agent Reliability</a></h3>
          <p class="authors">Jeffrey Willette, Krishna C Puvvada, Boris Ginsburg</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=zjLn4oU8nT" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=JaBQm5VpKe" target="_blank" rel="noopener">NovaMart: A Causally Consistent Simulated Enterprise for Measuring Tribal Knowledge Extraction</a></h3>
          <p class="authors">Susnato Dhar, Srijan Saket, Siddharth Seth, Rishabh Mehrotra</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=JaBQm5VpKe" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=SJutYwyI7O" target="_blank" rel="noopener">ASIRF: An Agentic Framework for Context-Dependent Sensitive Information Redaction</a></h3>
          <p class="authors">Sudha Priyadarshini, Mohamed Chahine Ghanem</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=SJutYwyI7O" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>VerifierContractBench: Auditing Safety Regressions in Evaluators for Enterprise Web Agents</h3>
          <p class="authors">Lakshya Narula, Saurabh Tripathi, Lily Bharati Sharma, Nikhil Rao</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=0PvokNUjEi" target="_blank" rel="noopener">STRATA: Automated Construction of Professional Tasks and Rubrics for Agent Evaluation</a></h3>
          <p class="authors">Fenil Bardoliya, Shivali Dalmia, Abhishek Mukherji</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=0PvokNUjEi" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>BlueFin: Benchmarking LLM Agents on Financial Modeling</h3>
          <p class="authors">Srivatsa R Kundurthy, Clara Na, Colton Moraine, Anoushka Mohta, Case Winter, Jeremiah Giordani, Michelle Hui, Aashna Goel, George Fang, John Ling, Emma Strubell, Zach Kirshner</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=uLHU9WJDQC" target="_blank" rel="noopener">DockRepair: Evaluating Safe Abstention in Agentic Docker Compose Remediation</a></h3>
          <p class="authors">Nihanth Tatikonda, Sriram Gutlapalli, Apurva Reddy, Shanaya Pal, Lashika Kapoor</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=uLHU9WJDQC" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2611.28374" target="_blank" rel="noopener">Taking the PULSE of Enterprise Workflows: Evaluating Persistent Project-State Understanding</a></h3>
          <p class="authors">Jiexin Ding, Lin Ai, Adam Davies, Scott Counts</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2611.28374" target="_blank" rel="noopener">arXiv:2611.28374</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=hcEc5jQ0tQ" target="_blank" rel="noopener">Refusal Is Not Action Safety: Behavioral and Mechanistic Evidence from Tool-Using LLM Agents</a></h3>
          <p class="authors">Ekagra Gupta, Raj Saha, Adam Al Gharib, Aniekan-abasi Inyang</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=hcEc5jQ0tQ" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>Verified Alt-Text for Product Catalogs: A Five-Agent Framework</h3>
          <p class="authors">Luis Miranda, Sergio Orellana, Daniel Alejandro Smith De La Carrera, Gonzalo Oyanedel-Vial</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=Sd5XJZBCHg" target="_blank" rel="noopener">Can LLM Agents Remain Compliant Under Real-World Pressure?</a></h3>
          <p class="authors">Lanchen Song, Philippe Martin Wyder, Daniel Jaroslawicz, Judah Goldfeder, Karime Maamari</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=Sd5XJZBCHg" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>Evaluating LLM Agents on Multi-Modal Professional Finance Workflows</h3>
          <p class="authors">Jeremiah Giordani, Michelle Hui, Clara Na, Srivatsa R Kundurthy, Colton Moraine, Anoushka Mohta, John Ling, Zach Kirshner</p>
        </article>
        <article>
          <h3>Frontier Work: Benchmarking AI Agents on End-to-End Professional Workflows</h3>
          <p class="authors">Sushant Mehta</p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2611.26722" target="_blank" rel="noopener">TOUMAII: A 4.5M-Pair Tool-Calling Preference Dataset and Its Source-Agnostic Generator</a></h3>
          <p class="authors">Moritz Pötzsch, Andrea Gentilini, Lisa Rossgoderer, Tom Osterfeld, Kesava Prasad Sanjivi Arul, Swanand Ravindra Kadhe</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2611.26722" target="_blank" rel="noopener">arXiv:2611.26722</a></p>
        </article>
        <article>
          <h3>CentaurBench: Benchmarking LLM Capabilities on Augmenting vs. Automating Real-World Work Tasks</h3>
          <p class="authors">Pattaraphon Kenny Wongchamcharoen, Kris Gulati, Min Min Fong, Abhishek Nagaraj</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=T7Q5mxmdkK" target="_blank" rel="noopener">How Far Are Synthetic Text-to-SQL Benchmarks from Enterprise Production Traffic?</a></h3>
          <p class="authors">Victor Arantes, Thiago Pedroso de Jesus, Vinicius Alboneti Aguiar, Sávio Salvarino Teles de Oliveira</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=T7Q5mxmdkK" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=j2ACBgYvIm" target="_blank" rel="noopener">FORAGE: Related Works Prediction as a Benchmark for Agentic Retrieval</a></h3>
          <p class="authors">Aryaman Jain, Suvrat Bhooshan, Parth Sarthi</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=j2ACBgYvIm" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>Unified Agentic Video Editing Across Levels of Complexity and Creativity</h3>
          <p class="authors">Surabhi S Nath, Kim Ferres, Milan Petrovic, Lion Schulz</p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2611.03982" target="_blank" rel="noopener">SLATE: A Large-Scale Benchmark for Long-Horizon API Selection in Enterprise Tool Use</a></h3>
          <p class="authors">Ge Shi, Rongzhe Wei, Min Cheng, Leman Akoglu, Vaibhav Gorde, Sarthak Ghosh, Na Zhang, Pan Li</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2611.03982" target="_blank" rel="noopener">arXiv:2611.03982</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2510.16066" target="_blank" rel="noopener">AI-BAAM: AI-Driven Bank Statement Analytics as Alternative Data for Malaysian MSME Credit Scoring</a></h3>
          <p class="authors">Chun Chet Ng, Zhen Hao Chu, Jia Yu Lim, Low Wei Zeng</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2510.16066" target="_blank" rel="noopener">arXiv:2510.16066</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2511.14130" target="_blank" rel="noopener">PRISM: Prompt-Refined In-Context System Modeling for Financial Retrieval</a></h3>
          <p class="authors">Chun Chet Ng, Jia Yu Lim, Zhen Hao Chu, Yixi Zhou, Low Wei Zeng</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2511.14130" target="_blank" rel="noopener">arXiv:2511.14130</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=mtQm2KGimz" target="_blank" rel="noopener">When Guardrails Look Effective: Construct-Valid Evaluation for Multi-Agent Enterprise Commerce</a></h3>
          <p class="authors">Peiying Zhu, Sidi Chang</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=mtQm2KGimz" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>FDE-Bench: Evaluating LLM Agents for Deployment Environment Configuration</h3>
          <p class="authors">Weihang Ding, Junfei Zhan, Yueting Li, Qirong Guo</p>
        </article>
        <article>
          <h3>From LLM Control to Environment-Adaptive Agents: Sample-Efficient RL for Real-World HVAC Control</h3>
          <p class="authors">Toki Miyake, Hiroaki Murakami, Keiichiro Taniguchi, Katsuya Koike, Changyo Han, Shizuku Iida, Yoshihiro Kawahara</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=ppCTjhtepK" target="_blank" rel="noopener">Deep Research Agents for Shell Company Screening</a></h3>
          <p class="authors">Feihan Lin, Xiao-Yang Liu</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=ppCTjhtepK" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://arxiv.org/pdf/2610.40246" target="_blank" rel="noopener">EnvOS: Certified Evaluation of Enterprise Agents in Changing Environments</a></h3>
          <p class="authors">Niharika singh, Athira Gopal, Ankush Kadu, Arpit Jain, Aswanth Krishnan</p>
          <p class="paper-record"><a href="https://arxiv.org/pdf/2610.40246" target="_blank" rel="noopener">arXiv:2610.40246</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=Q27oCEG9P7" target="_blank" rel="noopener">A Real-Robot Dataset for Multi-Stage Shoe Inspection Handling</a></h3>
          <p class="authors">Kazuki Takahashi, Shoichi Ohmoto, Hiroaki Murakami, Mitsuhiro Kamezaki, Yoshihiro Kawahara, Norimasa Kobori</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=Q27oCEG9P7" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=wKON1vfJ8t" target="_blank" rel="noopener">Agentic Validation and Repair of Network Automation Programs with the Compiler as Judge</a></h3>
          <p class="authors">Zahra Bakhtiari</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=wKON1vfJ8t" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>Westworld Finance Diligence Bench: Evaluating AI Agents on Long-Horizon Enterprise Work</h3>
          <p class="authors">Robert Alward, Alina Hyk, Victoria Knapp-Pérez, Wyatt Marshall</p>
        </article>
        <article>
          <h3>DEALTRACE: Localizing and Intervening on Failures in Agentic Financial Reasoning</h3>
          <p class="authors">Alina Hyk, Wyatt Marshall</p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=yLcoVgsNBV" target="_blank" rel="noopener">WarehouseAI: A Closed-Loop Multi-Agent Framework for Industrial Operations Planning</a></h3>
          <p class="authors">Himabindu Thogaru, Anirudh Deodhar</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=yLcoVgsNBV" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3><a href="https://openreview.net/pdf?id=38fHANMLNR" target="_blank" rel="noopener">CLAIMRECEIPT: Auditable Evidence Contracts for Enterprise Agent Benchmarks</a></h3>
          <p class="authors">Peiying Zhu, Sidi Chang</p>
          <p class="paper-record"><a href="https://openreview.net/pdf?id=38fHANMLNR" target="_blank" rel="noopener">OpenReview</a></p>
        </article>
        <article>
          <h3>Towards continual in-context learning via training Cartridges at test time</h3>
          <p class="authors">Hongyi Huang, Kaitlyn Wang, Ajay Anubolu, Shayan Talaei, Arshia Soltani Moakhar, Azalia Mirhoseini, Amin Saberi</p>
        </article>
      </div>
    </div>
  </section>
"""

# —— Past ——
PAST_BASE = "https://sites.google.com/view/aaba4et/past-workshop"
past_body = f"""  <section class="page-section">
    <div class="wrap">
      <p class="eyebrow">AAAI 2026 · Singapore</p>
      <h2>1st edition archive</h2>
      <p class="lede">W8: Agentic AI Benchmarks and Applications for Enterprise Tasks · January 26, 2026 · Singapore</p>
      <div class="link-list">
        <div class="link-card">
          <strong>Overview</strong>
          <a href="{PAST_BASE}/aaai-2026-1st-overview" target="_blank" rel="noopener">AAAI 2026 (1st) — Overview</a>
        </div>
        <div class="link-card">
          <strong>Call for Papers</strong>
          <a href="{PAST_BASE}/aaai-2026-1st-call-for-papers" target="_blank" rel="noopener">AAAI 2026 (1st) — Call for Papers</a>
        </div>
        <div class="link-card">
          <strong>Speakers</strong>
          <a href="{PAST_BASE}/aaai-2026-1st-speakers" target="_blank" rel="noopener">AAAI 2026 (1st) — Speakers</a>
        </div>
        <div class="link-card">
          <strong>Schedule</strong>
          <a href="{PAST_BASE}/aaai-2026-1st-schedule" target="_blank" rel="noopener">AAAI 2026 (1st) — Schedule</a>
        </div>
        <div class="link-card">
          <strong>Organizers</strong>
          <a href="{PAST_BASE}/aaai-2026-1st-organizers" target="_blank" rel="noopener">AAAI 2026 (1st) — Organizers</a>
        </div>
        <div class="link-card">
          <strong>Accepted Papers</strong>
          <a href="{PAST_BASE}/aaai-2026-1st-accepted-papers" target="_blank" rel="noopener">AAAI 2026 (1st) — Accepted Papers</a>
        </div>
      </div>
    </div>
  </section>
"""

# Write files
(ROOT / "index.html").write_text(page(
    "AABA4ET — NeurIPS 2026 Workshop", "home", home_body, body_class="home",
    description=DEFAULT_DESCRIPTION,
))

(ROOT / "call-for-papers.html").write_text(page(
    "Call for Papers — AABA4ET NeurIPS 2026", "cfp", cfp_body,
    hero_title="Call for Papers",
    hero_lede="4 pages · NeurIPS 2026 style · double-blind · non-archival",
    path="call-for-papers.html",
    description="Submit to AABA4ET at NeurIPS 2026: 4 pages, double-blind, non-archival. Deadline August 31, 2026 (AoE).",
))

(ROOT / "speakers.html").write_text(page(
    "Speakers — AABA4ET NeurIPS 2026", "speakers", speakers_body,
    hero_title="Speakers",
    hero_lede="Invited talks at NeurIPS 2026 in Sydney",
    path="speakers.html",
    description="Invited speakers for the AABA4ET NeurIPS 2026 workshop in Sydney.",
))

(ROOT / "panel.html").write_text(page(
    f"{PANEL_TITLE} — AABA4ET NeurIPS 2026", "panel", panel_body,
    hero_title="Panel",
    hero_lede=(
        f'<span class="panel-session__title">{PANEL_TITLE}</span>'
        f'<span class="panel-session__time">{PANEL_TIME}</span>'
        f'<span class="social-icons panel-session__slides">'
        f'<a href="{PANEL_SLIDES}" target="_blank" rel="noopener" aria-label="Slides" title="Slides">{ICON_SLIDES}</a>'
        f'</span>'
    ),
    path="panel.html",
    description=f"{PANEL_TITLE}. Panel at AABA4ET NeurIPS 2026, 11:10-12:10 Sydney time.",
))

(ROOT / "schedule.html").write_text(page(
    "Schedule — AABA4ET NeurIPS 2026", "schedule", schedule_body,
    hero_title="Schedule",
    hero_lede=f"{ICON_CALENDAR} December 11, 2026 · {VENUE_LINE}",
    path="schedule.html",
    description="Workshop schedule for AABA4ET at NeurIPS 2026 — December 11, 2026, ICC Sydney, Room MR C3.4 and C3.5.",
))

(ROOT / "poster.html").write_text(page(
    "Poster Sessions — AABA4ET NeurIPS 2026", "poster", poster_body,
    hero_title="Poster Sessions",
    hero_lede=f"{ICON_CALENDAR} December 11, 2026 · {VENUE_LINE}",
    path="poster.html",
    description="Onsite and virtual poster presentations for Poster Sessions 1, 2, and 3 at the AABA4ET NeurIPS 2026 workshop.",
))

(ROOT / "organizers.html").write_text(page(
    "Organizers — AABA4ET NeurIPS 2026", "organizers", organizers_body,
    hero_title="Organizers",
    hero_lede="CMU · Fujitsu · Keio · ServiceNow",
    path="organizers.html",
    description="Organizers, steering committee, and technical program committee for AABA4ET NeurIPS 2026.",
))

(ROOT / "accepted-papers.html").write_text(page(
    "Accepted Papers — AABA4ET NeurIPS 2026", "accepted", accepted_body,
    hero_title="Accepted Papers",
    path="accepted-papers.html",
    description="Accepted papers for the AABA4ET workshop at NeurIPS 2026.",
))

(ROOT / "faq.html").write_text(page(
    "FAQ — AABA4ET NeurIPS 2026", "faq", faq_body,
    hero_title="FAQ",
    hero_lede="Venue, registration, attendance, visas, and publication questions",
    path="faq.html",
    description=(
        "Frequently asked questions about registration, in-person attendance, visas, paper "
        "publication, and author changes for the AABA4ET workshop at NeurIPS 2026."
    ),
    faq=FAQ_ITEMS,
))

(ROOT / "past.html").write_text(page(
    "Past Workshop — AABA4ET", "past", past_body,
    body_class="past",
    hero_title="Past Workshop",
    hero_lede="AAAI 2026 · 1st edition · Singapore",
    path="past.html",
    description="Archive of the 1st AABA4ET workshop at AAAI 2026 in Singapore.",
    show_location=False,
))

write_discovery_files()
print("Generated pages OK")
