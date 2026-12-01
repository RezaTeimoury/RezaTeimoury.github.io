#!/usr/bin/env python3
"""Build clean site data (site-data.json) from raw WP exports + curriculum scrape."""
import json, re, html as htmlmod, os, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = f'{HERE}/data'

def unesc(s):
    return htmlmod.unescape(s or '').strip()

def txt(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', unesc(s))).strip()

def rel_link(link):
    """galleny.com link → site-relative path preserving old URL structure."""
    if not link:
        return '/'
    path = link.split('galleny.com', 1)[1] if 'galleny.com' in link else link
    path = urllib.parse.unquote(path)
    return path

courses = json.load(open(f'{DATA}/courses_raw.json'))
posts = json.load(open(f'{DATA}/posts_raw.json'))
tax = json.load(open(f'{DATA}/taxonomies.json'))
users = json.load(open(f'{DATA}/users.json'))
curriculum = json.load(open(f'{DATA}/curriculum.json'))
events = json.load(open(f'{DATA}/events_raw.json'))

cat_by_id = {c['id']: c for c in tax['categories']}
tag_by_id = {t['id']: t for t in tax['tags']}
users = {int(k): v for k, v in users.items()}

# ---------------- categories ----------------
categories = []
for c in sorted(tax['categories'], key=lambda x: x.get('count') or 0, reverse=True):
    categories.append({
        'id': c['id'],
        'name': unesc(c['name']),
        'slug': c['slug'],
        'url': f"/course-category/{c['slug']}/",
        'count': c.get('count') or 0,
        'description': unesc(c.get('description') or ''),
    })

# ---------------- courses ----------------
out_courses = []
for c in courses:
    cid = c['id']
    slug = c['link'].split('/courses/')[1].rstrip('/')
    cur = curriculum.get(str(cid), {})
    cats = [{'id': i, 'name': unesc(cat_by_id[i]['name']), 'slug': cat_by_id[i]['slug'], 'url': f"/course-category/{cat_by_id[i]['slug']}/"} for i in c.get('course-category', []) if i in cat_by_id]
    tags = [unesc(tag_by_id[i]['name']) for i in c.get('course-tag', []) if i in tag_by_id]
    author = users.get(c.get('author'), {})
    # rewrite internal links in content
    content = c.get('content', {}).get('rendered', '')
    content = re.sub(r'href="(https?://galleny\.com[^"]*)"', lambda m: f'href="{urllib.parse.unquote(m.group(1).split("galleny.com",1)[1])}"', content)
    excerpt = txt(c.get('excerpt', {}).get('rendered', '')) or txt(content)[:200]
    out_courses.append({
        'id': cid,
        'slug': slug,
        'url': f'/courses/{slug}/',
        'title': unesc(c['title']['rendered']),
        'excerpt': excerpt[:300],
        'content': content,
        'categories': cats,
        'tags': tags,
        'author': author.get('name', ''),
        'instructors': cur.get('instructors', []),
        'sections': cur.get('sections', []),
        'totals': cur.get('totals', {}),
        'nLessons': cur.get('n_lessons_extracted', 0),
        'thumb': f"/assets/thumbs/{cid}.jpg",
        'date': c.get('date', ''),
        'videoUrl': '',   # <- future YouTube link per course
    })

# ---------------- posts ----------------
def rewrite_img_src(html_str, prefix):
    """Rewrite wp-content image URLs to local /assets/content paths (handled by builder)."""
    return html_str

out_posts = []
for p in posts:
    pid = p['id']
    content = p.get('content', {}).get('rendered', '')
    content = re.sub(r'href="(https?://galleny\.com[^"]*)"', lambda m: f'href="{urllib.parse.unquote(m.group(1).split("galleny.com",1)[1])}"', content)
    cats = p.get('categories', [])
    out_posts.append({
        'id': pid,
        'slug': p['slug'],
        'url': rel_link(p['link']),
        'title': unesc(p['title']['rendered']),
        'excerpt': (txt(p.get('excerpt', {}).get('rendered', '')) or txt(content)[:200])[:300],
        'content': content,
        'author': users.get(p.get('author'), {}).get('name', ''),
        'date': p.get('date', '')[:10],
        'categories': [unesc('عمومی')],
        'thumb': f"/assets/thumbs/post-{pid}.jpg" if p.get('featured_media') else '',
        'featuredMedia': p.get('featured_media', 0),
    })

json.dump({'categories': categories, 'courses': out_courses, 'posts': out_posts},
          open(f'{DATA}/site-data.json', 'w'), ensure_ascii=False)

print(f"site-data.json written: {len(categories)} categories, {len(out_courses)} courses, {len(out_posts)} posts")
n_video_placeholder = sum(1 for c in out_courses if not c['videoUrl'])
print(f"courses with empty videoUrl: {n_video_placeholder} (expected 61 — user will fill later)")
