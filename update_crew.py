#!/usr/bin/env python3
import csv
import re
from urllib.parse import unquote
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "_private" / "crew_responses.csv"
ATTRS = ["Strength", "Perception", "Endurance", "Charisma", "Intelligence", "Agility", "Luck"]
# Only these approved personnel are displayed. Add new members here.
CREW = [
    ("Maverick", "Podcast host", "maverick.webp"),
    ("Jaxxis", "Podcast host", "jaxxis.webp"),
    ("Sassylady", "Podcast host", "sassylady.webp"),
    ("Romer", "Podcast Member", "romer.webp"),
    ("Suliore", "Podcast Member", "suliore.webp"), 
    ("Viper", "Director of Community Engagement", "viper.webp"),
    ("Phoenix", "Social Media Admin", "phoenix.webp"),
]
# Optional public profile details, entered only after approval.
PROFILES = {
    # "Phoenix": {"Motto": "...", "Faction": "...", "Favorite game": "...", "Nuka Flavor of Choice": "...", "Radio song": "...", "Biography": "..."},
}

def key(s):
    return s.strip().casefold()

records = {}
profiles = {}
FIELDS = {"Motto": "Personal Motto or catchphrase", "Faction": "Faction allegiance", "Favorite game": "Favorite Fallout Game", "Nuka Flavor of Choice": "Nuka-Cola Flavor of Choice", "Radio song": "Favorite Fallout radio song"}
if DATA.exists():
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        stat_header = next((h for h in reader.fieldnames or [] if h.startswith("S.P.E.C.I.A.L. Personnel Aptitude Assessment")), None)
        if not stat_header or "Name/Wasteland Callsign" not in (reader.fieldnames or []):
            raise SystemExit("Wrong CSV: export Form Responses 1, not SPECIAL Stats.")
        for row in reader:
            name = key(row.get("Name/Wasteland Callsign") or "")
            if not name:
                continue
            profiles[name] = {label: (row.get(header) or "").strip() for label, header in FIELDS.items()}
            records.pop(name, None)
            raw = unquote(row.get(stat_header) or "")
            try:
                values = []
                for attr in ATTRS:
                    matches = re.findall(r"(?im)^\s*" + re.escape(attr) + r":\s*(\d+)\s*/10\s*$", raw)
                    if len(matches) != 1:
                        raise ValueError("missing or duplicate attribute")
                    values.append(int(matches[0]))
                if sum(values) != 40 or not all(1 <= v <= 10 for v in values):
                    raise ValueError("invalid allocation")
            except ValueError:
                print(f"Skipping invalid stats: {name}")
                continue
            records[name] = values
else:
    raise SystemExit("Missing _private/crew_responses.csv")

parts = ['```{=html}', '<section class="crew-directory">', '<div class="crew-signal">● RECEIVING SIGNAL — 900 AM</div>', '<h2>Meet the Roundtable</h2>', '<p>The voices behind the wasteland broadcasts.</p>', '<div class="crew-grid">']
for i, (name, role, photo) in enumerate(CREW, 1):
    stats = records.get(key(name))
    profile = {**profiles.get(key(name), {}), **PROFILES.get(name, {})}
    parts += [f'<article class="crew-card"><img class="crew-portrait" src="images/crew/{escape(photo)}" alt="{escape(name)}" /><div class="crew-details">', f'<div class="crew-file">PERSONNEL FILE {i:03d}</div><h3>{escape(name)}</h3><div class="crew-role">{escape(role)}</div>']
    if profile.get("Motto"):
        parts.append(f'<p class="crew-motto">“{escape(profile["Motto"])}”</p>')
    parts.append('<div class="crew-special-tiles" aria-label="SPECIAL summary">')
    for j,a in enumerate(ATTRS):
        v = stats[j] if stats else "–"
        parts.append(f'<div title="{a}"><span>{a[0]}</span><strong>{v}</strong></div>')
    parts.append('</div><details class="crew-dossier"><summary>ACCESS FULL PERSONNEL FILE</summary>')
    parts.append('<h4>S.P.E.C.I.A.L. ASSESSMENT</h4>')
    if stats:
        for a,v in zip(ATTRS,stats):
            bars = ''.join('<span class="filled"></span>' if j<v else '<span></span>' for j in range(10))
            parts.append(f'<div class="crew-stat"><span>{a}</span><div class="crew-stat-bar" aria-hidden="true">{bars}</div><strong>{v}/10</strong></div>')
        parts.append('<p class="crew-status">● ASSESSMENT COMPLETE — 40/40</p>')
    else:
        parts.append('<p class="crew-status">AWAITING PERSONNEL ASSESSMENT</p>')
    fields = [a for a in ("Faction", "Favorite game", "Nuka Flavor of Choice", "Radio song") if profile.get(a)]
    if fields:
        parts.append('<h4>WASTELAND PROFILE</h4><dl class="crew-profile">')
        for a in fields:
            parts.append(f'<dt>{a}</dt><dd>{escape(profile[a])}</dd>')
        parts.append('</dl>')
    parts.append('</details></div></article>')
parts += ['</div><div class="crew-footer">WASTELAND BROADCASTING NETWORK • PERSONNEL DIRECTORY</div></section>', '```', '']
(ROOT / "_crew-list.qmd").write_text("\n".join(parts), encoding="utf-8")
print(f"Parsed {len(records)} valid assessments from {len(profiles)} responses.")
print(f"Generated {len(CREW)} crew cards; {sum(key(n) in records for n,_,_ in CREW)} with valid stats.")
for n in profiles.keys() - {key(n) for n,_,_ in CREW}:
    print(f"Unlisted callsign (not published): {n}")
