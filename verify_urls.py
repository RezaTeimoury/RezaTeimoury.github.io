#!/usr/bin/env python3
"""Verify all URLs through the running preview server, browser-style."""
import json, urllib.parse, subprocess, os

SITE = '/Users/rezateimoury/WebProjects/galleny/site'
d = json.load(open(f'{SITE}/src/data/site-data.json'))

def code(u):
    return subprocess.run(['curl', '-sS', '-o', '/dev/null', '-w', '%{http_code}', u],
                          capture_output=True, text=True, timeout=30).stdout.strip()

# 1. static pages
for u in ['/', '/courses/', '/blog/', '/faqs/', '/about-us/', '/contact-us/', '/terms-of-service/']:
    c = code(f'http://127.0.0.1:4321{u}')
    print(f'{c} {u}')

# 2. ALL courses via encoded URL (browser style)
fails = []
for c_ in d['courses']:
    u = f"http://127.0.0.1:4321/courses/{c_['slug']}/"
    got = code(u)
    if got != '200':
        fails.append(('course', c_['slug'][:40], got))
print('course check done, fails:', len(fails))

# 3. ALL categories
for cat in d['categories']:
    u = f"http://127.0.0.1:4321/course-category/{cat['slug']}/"
    got = code(u)
    if got != '200':
        fails.append(('cat', cat['slug'][:40], got))
print('category check done')

# 4. ALL posts (decoded persian path, quoted for wire)
for p in d['posts']:
    u = 'http://127.0.0.1:4321/' + urllib.parse.quote(p['pathSlug'], safe='/') + '/'
    got = code(u)
    if got != '200':
        fails.append(('post', p['pathSlug'][:40], got))
print('post check done')

# 5. all images referenced by cards exist in dist
missing_img = 0
for c_ in d['courses']:
    if not os.path.exists(f"{SITE}/dist{c_['thumb']}"):
        missing_img += 1
print('missing thumbs:', missing_img)

if fails:
    print('\nFAILURES:')
    for f in fails[:15]: print(' ', f)
else:
    print('\nALL URL CHECKS PASSED ✓')
