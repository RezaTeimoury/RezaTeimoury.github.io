#!/usr/bin/env python3
"""Extract all content from galleny.com WordPress REST API into structured JSON."""
import requests, re, json, html as htmlmod, time, os, sys

UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126.0 Safari/537.36'}
BASE = 'https://galleny.com'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
os.makedirs(OUT, exist_ok=True)

def get(path, params=None, tries=4):
    for i in range(tries):
        try:
            r = requests.get(BASE + path, headers=UA, params=params, timeout=90)
            if r.status_code == 200:
                return r
            if r.status_code == 429:
                wait = int(r.headers.get('Retry-After', '15') or 15)
                print(f'  429, waiting {wait}s...'); time.sleep(wait); continue
            print(f'  HTTP {r.status_code} on {path} (try {i+1})')
            time.sleep(5)
        except Exception as e:
            print(f'  ERR {e} (try {i+1})'); time.sleep(8)
    return None

def clean_text(s):
    s = htmlmod.unescape(s or '')
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'&#8211;|&mdash;', '–', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def extract_first_paragraph(content_html):
    m = re.search(r'<p[^>]*>(.*?)</p>', content_html or '', re.S)
    if not m:
        txt = clean_text(content_html)
        return txt[:280] + ('…' if len(txt) > 280 else '')
    txt = clean_text(m.group(1))
    return txt[:280] + ('…' if len(txt) > 280 else '')

def strip_wp_links(html_str, done_ids=None):
    """Convert internal WP links to site-relative clean URLs."""
    if not html_str:
        return html_str

    def fix_link(m):
        url = m.group(1)
        if 'galleny.com' not in url:
            return m.group(0)
        # decode %XX
        path = url.split('galleny.com', 1)[1]
        import urllib.parse
        path = urllib.parse.unquote(path)
        return f'href="{path}"'
    return re.sub(r'href="([^"]+)"', fix_link, html_str)

# ============ 1. Taxonomies ============
print('== taxonomies ==')
cats, tags = [], []
r = get('/wp-json/wp/v2/course-category?per_page=100')
if r: cats = r.json()
r = get('/wp-json/wp/v2/course-tag?per_page=100')
if r: tags = r.json()
json.dump({'categories': cats, 'tags': tags}, open(f'{OUT}/taxonomies.json', 'w'), ensure_ascii=False)
print(f'categories: {len(cats)}, tags: {len(tags)}')

# ============ 2. Courses ============
print('== courses ==')
courses = []
for page in (1, 2):
    r = get('/wp-json/wp/v2/courses', {'per_page': 50, 'page': page})
    if r: courses += r.json()
json.dump(courses, open(f'{OUT}/courses_raw.json', 'w'), ensure_ascii=False)
print(f'courses: {len(courses)}')

# ============ 3. Blog posts ============
print('== posts ==')
posts = []
for page in (1, 2):
    r = get('/wp-json/wp/v2/posts', {'per_page': 50, 'page': page})
    if r: posts += r.json()
json.dump(posts, open(f'{OUT}/posts_raw.json', 'w'), ensure_ascii=False)
print(f'posts: {len(posts)}')

# ============ 4. Pages ============
print('== pages ==')
r = get('/wp-json/wp/v2/pages', {'per_page': 50, 'page': 1})
pages = r.json() if r else []
r = get('/wp-json/wp/v2/pages', {'per_page': 50, 'page': 2})
if r: pages += r.json()
json.dump(pages, open(f'{OUT}/pages_raw.json', 'w'), ensure_ascii=False)
print(f'pages: {len(pages)}')

# ============ 5. Events ============
print('== events ==')
r = get('/wp-json/wp/v2/tp_event?per_page=50')
events = r.json() if r else []
json.dump(events, open(f'{OUT}/events_raw.json', 'w'), ensure_ascii=False)
print(f'events: {len(events)}')

# ============ 6. Instructor info per course author ============
print('== users ==')
users = {}
r = get('/wp-json/wp/v2/users?per_page=30')
if r:
    for u in r.json():
        users[u['id']] = {'id': u['id'], 'name': u['name'], 'slug': u['slug'], 'description': u.get('description',''), 'avatar': u.get('avatar_urls',{}).get('96','')}
json.dump(users, open(f'{OUT}/users.json', 'w'), ensure_ascii=False)
print(f'users: {len(users)}')

print('DONE extraction')
