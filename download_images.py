#!/usr/bin/env python3
"""Download course thumbnails, blog images, logos, static pages images into static assets."""
import requests, json, os, re, time
from urllib.parse import unquote

UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126.0 Safari/537.36'}
BASE = 'https://galleny.com'
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'static_src')
os.makedirs(f'{ASSETS}/thumbs', exist_ok=True)
os.makedirs(f'{ASSETS}/content', exist_ok=True)
os.makedirs(f'{ASSETS}/brand', exist_ok=True)

def dl(url, dest, tries=3):
    if os.path.exists(dest) and os.path.getsize(dest) > 500:
        return True
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=90)
            if r.status_code == 200 and r.content:
                open(dest, 'wb').write(r.content)
                return True
        except Exception as e:
            print(f'  err {str(e)[:60]} (try {i+1})'); time.sleep(4)
    return False

def media_url(mid, tries=5):
    import time as _t
    for i in range(tries):
        try:
            r = requests.get(f'{BASE}/wp-json/wp/v2/media/{mid}', headers=UA, timeout=60)
            if r.status_code == 200:
                return r.json().get('source_url')
            if r.status_code == 404:
                return None
        except Exception as e:
            print(f'  media {mid} err {str(e)[:50]} (try {i+1})'); _t.sleep(5)
    return None

courses = json.load(open(f'{HERE}/data/courses_raw.json'))
posts = json.load(open(f'{HERE}/data/posts_raw.json'))
pages = json.load(open(f'{HERE}/data/pages_raw.json'))

# ---- 1. Course thumbnails ----
print('== course thumbs ==')
ok = fail = 0
for c in courses:
    fm = c.get('featured_media')
    slug = c['link'].split('/courses/')[1].rstrip('/')[:50]
    dest = f"{ASSETS}/thumbs/{c['id']}.jpg"
    if not fm:
        print(f"  {c['id']} NO featured_media!"); continue
    url = media_url(fm)
    if url and dl(url, dest): ok += 1
    else:
        fail += 1; print(f"  FAIL {c['id']} {slug}")
json.dump({str(c['id']): media_url(c['featured_media']) for c in courses if c.get('featured_media')},
          open(f'{HERE}/data/thumb_urls.json','w'), ensure_ascii=False)
print(f"thumbs ok={ok} fail={fail}")

# ---- 2. Brand logo (from homepage html saved earlier) ----
print('== brand ==')
dl('https://galleny.com/wp-content/uploads/2022/02/galleny-logo-360x92.png', f'{ASSETS}/brand/galleny-logo.png')
dl('https://galleny.com/wp-content/uploads/2020/08/logo-1.png', f'{ASSETS}/brand/galleny-logo-full.png')
print('logo saved')

# ---- 3. Blog content images ----
print('== blog images ==')
import html as htmlmod
blog_imgs = {}
for p in posts:
    urls = re.findall(r'<img[^>]+src="([^"]+)"', p.get('content', {}).get('rendered', ''))
    urls = [u for u in urls if 'galleny.com' in u or 'arvanstorage' in u]
    if urls: blog_imgs[str(p['id'])] = urls
n_ok = 0
for pid, urls in blog_imgs.items():
    os.makedirs(f'{ASSETS}/content/blog/{pid}', exist_ok=True)
    for u in urls:
        fname = unquote(u.split('/')[-1].split('?')[0])[:80]
        if not re.search(r'\.(jpe?g|png|gif|webp|svg)$', fname, re.I):
            fname += '.jpg'
        if dl(u, f'{ASSETS}/content/blog/{pid}/{fname}'): n_ok += 1
print(f"blog images downloaded: {n_ok}")

# ---- 4. Course content images ----
print('== course content images ==')
course_imgs = {}
for c in courses:
    urls = re.findall(r'<img[^>]+src="([^"]+)"', c.get('content', {}).get('rendered', ''))
    urls = [u for u in urls if 'galleny.com' in u or 'arvanstorage' in u]
    if urls: course_imgs[str(c['id'])] = urls
n_ok = 0
for cid, urls in course_imgs.items():
    os.makedirs(f'{ASSETS}/content/courses/{cid}', exist_ok=True)
    for u in urls:
        fname = unquote(u.split('/')[-1].split('?')[0])[:80]
        if not re.search(r'\.(jpe?g|png|gif|webp|svg)$', fname, re.I):
            fname += '.jpg'
        if dl(u, f'{ASSETS}/content/courses/{cid}/{fname}'): n_ok += 1
print(f"course images downloaded: {n_ok}")

json.dump({'blog': blog_imgs, 'courses': course_imgs}, open(f'{HERE}/data/content_image_map.json','w'), ensure_ascii=False)
print('DONE')
