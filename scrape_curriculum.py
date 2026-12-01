#!/usr/bin/env python3
"""Fetch every course page and extract curriculum (sections/lessons), totals, instructors."""
import requests, re, json, html as htmlmod, time, os, sys

UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126.0 Safari/537.36'}
BASE = 'https://galleny.com'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data')
os.makedirs(f'{OUT}/courses_html', exist_ok=True)

courses = json.load(open(f'{OUT}/courses_raw.json'))
users = {int(k): v for k, v in json.load(open(f'{OUT}/users.json')).items()}

def unesc(s):
    return htmlmod.unescape(re.sub(r'<[^>]+>', '', s)).replace('\u200c', '\u200c').strip()

def parse_curriculum(page_html):
    """Extract sections/lessons from Tutor LMS curriculum tab."""
    i = page_html.find('id="tutor-course-tab-curriculum"')
    if i == -1:
        return None, None, None
    # curriculum tab ends at instructors tab or reviews tab
    j1 = page_html.find('tutor-course-tab-instructors', i)
    j2 = page_html.find('tutor-course-tab-reviews', i)
    ends = [x for x in (j1, j2) if x > 0]
    chunk = page_html[i:min(ends) if ends else i + 400000]

    # totals
    m_lessons = re.search(r'topics-total-lessons">([^<]+)<', chunk)
    m_dur = re.search(r'topics-total-duration">([^<]+)<', chunk)
    totals = {
        'lessons': unesc(m_lessons.group(1)) if m_lessons else '',
        'duration': unesc(m_dur.group(1)) if m_dur else ''
    }

    sections = []
    # split by topic blocks (use distinctive class combo to avoid matching topics-header)
    topics = re.split(r'<div class="tutor-course-topic tutor-topics-in-single-lesson', chunk)[1:]
    for t in topics:
        sm = re.search(r'<div class="tutor-course-title[^"]*"[^>]*>\s*<h4>(.*?)</h4>', t, re.S)
        if not sm:
            continue
        sec_title = unesc(sm.group(1))
        # drop the description span inside section title if present
        sec_title = re.sub(r'درس\s*$', '', sec_title).strip()
        lessons = []
        for lm in re.finditer(r'<div class="tutor-course-lesson">\s*<h5>(.*?)</h5>', t, re.S):
            body = lm.group(1)
            title_m = re.search(r'lesson-preview-title">(?:<i[^>]*></i>)?(.*?)(?:<span class=.tutor-lesson-duration.|</span>)', body, re.S)
            if not title_m:
                # fallback: strip tags from h5 minus duration
                tmp = re.sub(r'<span class="lesson-preview-icon.*?</span>', '', body, flags=re.S)
                title = unesc(re.sub(r'<span class=.tutor-lesson-duration.>.*?</span>', '', tmp, flags=re.S))
            else:
                title = unesc(title_m.group(1))
            dur_m = re.search(r"tutor-lesson-duration'>([^<]+)<|tutor-lesson-duration\">([^<]+)<", body)
            dur = (dur_m.group(1) or dur_m.group(2)) if dur_m else ''
            is_preview = 'btn-lesson-preview' in body
            lessons.append({'title': title, 'duration': dur.strip(), 'preview': is_preview})
        sections.append({'title': sec_title, 'lessons': lessons})
    n_lessons = sum(len(s['lessons']) for s in sections)
    return sections, totals, n_lessons

def parse_instructors(page_html):
    i = page_html.find('tutor-course-tab-instructors')
    if i == -1:
        return []
    j = page_html.find('tutor-course-tab-reviews', i)
    chunk = page_html[i:j if j > 0 else i + 100000]
    names = re.findall(r'instructor-name[^>]*>(.*?)</h3>', chunk, re.S)
    return list(dict.fromkeys(unesc(n) for n in names))

results = {}
fetch_fail = []
for idx, c in enumerate(courses):
    cid, slug = c['id'], c['link'].split('/courses/')[1].rstrip('/')
    path = f'{OUT}/courses_html/{cid}.html'
    if not os.path.exists(path) or os.path.getsize(path) < 50000:
        url = f'{BASE}/courses/{slug}/'
        try:
            r = requests.get(url, headers=UA, timeout=90)
            if r.status_code != 200:
                print(f'[{idx+1}/61] HTTP {r.status_code} {slug[:30]}'); fetch_fail.append(slug); continue
            open(path, 'w', encoding='utf-8').write(r.text)
        except Exception as e:
            print(f'[{idx+1}/61] ERR {slug[:30]}: {e}'); fetch_fail.append(slug); time.sleep(5); continue
    page_html = open(path, encoding='utf-8', errors='replace').read()
    sections, totals, n_lessons = parse_curriculum(page_html)
    instructors = parse_instructors(page_html)
    results[cid] = {'sections': sections or [], 'totals': totals or {}, 'n_lessons_extracted': n_lessons or 0, 'instructors': instructors}
    n_sec = len(sections or [])
    print(f'[{idx+1}/61] {cid} {slug[:28]:28s} sections={n_sec:2d} lessons={n_lessons or 0:3d} inst={len(instructors)}')

json.dump(results, open(f'{OUT}/curriculum.json', 'w'), ensure_ascii=False)
print('FAILS:', fetch_fail)
print('DONE')
