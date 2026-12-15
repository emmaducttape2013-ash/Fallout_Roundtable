from pathlib import Path
import argparse
import xml.etree.ElementTree as ET
from urllib.request import urlopen, Request
from urllib.parse import urlsplit
from email.utils import parsedate_to_datetime
from html import escape, unescape
from html.parser import HTMLParser
import re

BASE = Path(__file__).resolve().parent
CACHE = BASE / 'roundtable_rss.xml'
URL = 'https://feeds.megaphone.fm/ROBR8637619355'
NS = {'i': 'http://www.itunes.com/dtds/podcast-1.0.dtd'}

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts = []
    def handle_data(self, data): self.parts.append(data)
    def handle_starttag(self, tag, attrs):
        if tag in ('p', 'br', 'div', 'li'): self.parts.append('\n')

def description(item):
    p = PlainText(); p.feed(unescape(item.findtext('description', '')))
    lines = ''.join(p.parts).splitlines()
    clean = []
    for line in lines:
        line = line.strip()
        if re.match(r'(?i)^(links\s*:|youtube\s*[-:]|twitch\s*[-:]|instagram\s*[-:]|x\s*[-:]|podcast email\s*[-:]|discord\s*[-:])', line): continue
        # Remove Megaphone advertising disclosure
        line = re.sub(
            r'Learn more about your ad choices\.\s*Visit\s+(?:https?://)?megaphone\.fm/adchoices\.?',
            '', line, flags=re.IGNORECASE
        ).strip()
        if line: clean.append(line)
    return '\n'.join(clean)

def parse(data):
    root = ET.fromstring(data)
    items = root.findall('./channel/item')
    if not items: raise ValueError('No episodes in feed')
    return sorted(items, key=lambda x: parsedate_to_datetime(x.findtext('pubDate')), reverse=True)

def card(item, latest=False):
    title = escape(item.findtext('title','Untitled').strip())
    date = parsedate_to_datetime(item.findtext('pubDate'))
    dur = item.findtext('i:duration','',NS)
    if dur.isdigit():
        h, rem = divmod(int(dur),3600); m,s = divmod(rem,60)
        dur = f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'
    meta = date.strftime('%b %d, %Y') + (' • '+dur if dur else '')
    if item.findtext('i:explicit','',NS).lower() in ('yes','true'): meta += ' • Explicit'
    enclosure = item.find('enclosure'); url = enclosure.get('url','') if enclosure is not None else ''
    audio = f'<audio controls preload="none" src="{escape(url, quote=True)}" aria-label="{title}"></audio>' if urlsplit(url).scheme in ('https','http') else ''
    desc = '<br>'.join(escape(x) for x in description(item).splitlines())
    return f'''<article class="rt-episode{' rt-latest' if latest else ''}">
<div class="rt-episode-head"><img src="images/logo.webp" alt="" loading="lazy"><div><div class="rt-signal">{'● LATEST TRANSMISSION' if latest else 'ARCHIVED TRANSMISSION'}</div><h3>{title}</h3><div class="rt-meta">{escape(meta)}</div></div></div>
<p class="rt-description">{desc}</p>
{audio}
</article>'''

def write(name, html):
    (BASE/name).write_text('```{=html}\n'+html+'\n```\n', encoding='utf-8')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--offline',action='store_true'); args=ap.parse_args()
    if not args.offline:
        try:
            with urlopen(Request(URL,headers={'User-Agent':'RoundtableWebsite/1.0'}),timeout=20) as response: data=response.read()
            parse(data); CACHE.write_bytes(data)
        except Exception as e: print(f'Feed refresh failed; using cached RSS: {e}')
    items=parse(CACHE.read_bytes())
    write('_latest-episode.qmd',card(items[0],True))
    archive = card(items[0],True) + f'''<h2>Previous transmissions</h2><label for="rt-search">Search the archives</label><input id="rt-search" type="search" placeholder="Search titles, descriptions or dates…"><p id="rt-count" aria-live="polite">{len(items)-1} archived transmissions</p><div id="rt-archive">'''+ '\n'.join(card(x) for x in items[1:])+'''</div><script>
(() => {const input=document.getElementById('rt-search'); const cards=[...document.querySelectorAll('#rt-archive .rt-episode')]; const count=document.getElementById('rt-count'); input.addEventListener('input',()=>{const q=input.value.toLowerCase().trim();let n=0;cards.forEach(c=>{c.hidden=!c.textContent.toLowerCase().includes(q);if(!c.hidden)n++;});count.textContent=n+' archived transmissions';});})();
</script>'''
    write('_episode-list.qmd',archive)
    print(f'Generated {len(items)} episodes.')
if __name__=='__main__': main()
