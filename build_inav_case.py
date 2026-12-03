"""Render the client-owned Ranger case without implying aircraft ownership or piloting."""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parent
D = ROOT / 'docs'
def load(n):
    return json.loads((ROOT / 'content' / n).read_text(encoding='utf-8-sig'))
def esc(v):
    return html.escape(str(v), quote=True)

project = next(x for x in load('projects.json') if x['id'] == 'inav-fixed-wing')
post = next(x for x in load('project-stories.json') if x.get('case') == project['id'])
papers = {x['id']: x for x in load('papers.json')}
clips = load('story-media.json').get(project['id'], [])
path = D / 'projects' / project['id'] / 'index.html'
old = path.read_text(encoding='utf-8')
prefix = old[:old.index('<main')]
suffix = old[old.index('<footer class="footer"'):]
prefix = re.sub(r'<title>.*?</title>', '<title>' + esc(project['title']) + ' | Achraf RAHIBE</title>', prefix)
prefix = prefix.replace('</head>', '<link rel="stylesheet" href="../../assets/inav-case.css?v=20261202"></head>')

def figure(item):
    return '<figure><a href="../../' + esc(item['src']) + '" target="_blank" rel="noopener"><img src="../../' + esc(item['src']) + '" alt="' + esc(item['caption']) + '" loading="lazy"></a><figcaption>' + esc(item['caption']) + '</figcaption></figure>'

role = '''<section class="inav-roles" aria-label="Project responsibilities"><div><p class="kicker">Client's role</p><h2>His aircraft. His flights.</h2><p>Aircraft ownership, build, installation, physical changes and piloting.</p></div><div><p class="kicker">My role</p><h2>Remote engineering support.</h2><p>Configuration review, troubleshooting, test questions, flight-evidence review and technical documentation.</p></div></section>'''
hero = '<figure class="inav-hero"><img src="../../' + esc(project['image']) + '" alt="Client flight image from the Ranger diagnostic report"><figcaption>' + esc(project['caption']) + '</figcaption></figure>'
chapters = []
for section in post['sections']:
    text = ''.join('<p>' + esc(p) + '</p>' for p in section[1].split('\n\n'))
    gallery = '<div class="inav-gallery">' + ''.join(figure(im) for im in section[2]) + '</div>' if len(section) > 2 else ''
    chapters.append('<section class="inav-chapter"><div class="inav-copy"><h2>' + esc(section[0]) + '</h2>' + text + '</div>' + gallery + '</section>')
video = ''
if clips:
    video = '<section class="inav-chapter" id="flight-recordings"><h2>Client flight and log review</h2><p>One complete 87-second recording, with its original audio track. The client operated the aircraft; I supported the investigation remotely.</p><div class="inav-gallery">' + ''.join('<figure><h3>' + esc(v.get('title','Project recording')) + '</h3><video controls playsinline preload="metadata"' + (' poster="../../' + esc(v['poster']) + '"' if v.get('poster') else '') + '><source src="../../' + esc(v['file']) + '" type="video/mp4"></video><figcaption>' + esc(v['caption']) + '</figcaption></figure>' for v in clips) + '</div></section>'
documents = []
for key in project['papers']:
    p = papers[key]
    documents.append('<article class="inav-document"><h3>' + esc(p['title']) + '</h3><p>' + esc(p['description']) + '</p><p class="caption">' + esc(p['scope']) + '</p><div class="links"><a href="../../' + esc(p['file']) + '" target="_blank" rel="noopener">Read the report</a><a href="../../technical-notes/' + esc(key) + '/">Document preview</a></div></article>')
body = '<main id="main" class="wrap inav-case"><header class="case-top"><p class="breadcrumb"><a href="../">Projects</a> / Client engineering</p><p class="kicker">October 2025 · Fixed-wing UAV · Remote support</p><h1>' + esc(project['title']) + '</h1><p class="lead">' + esc(project['problem']) + '</p><div class="tags">' + ''.join('<span>' + esc(t) + '</span>' for t in project['tags']) + '</div></header>' + role + hero + ''.join(chapters) + video + '<section class="inav-chapter"><h2>Delivered documents</h2><div class="inav-gallery">' + ''.join(documents) + '</div></section><section class="scope"><h2>Project record</h2><p>' + esc(project['scope']) + '</p></section><div class="links"><a href="../../blog/' + esc(post['id']) + '/">Read the complete project story</a><a href="../">All engineering projects</a></div></main>'
path.write_text(prefix + body + suffix, encoding='utf-8')
css = '''.inav-case{max-width:1180px;padding-bottom:65px}.inav-case .case-top{padding-bottom:24px}.inav-case .lead{max-width:920px}.inav-roles{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:8px 0 32px}.inav-roles>div{padding:25px 28px 22px 0}.inav-roles>div+div{border-left:1px solid var(--line);padding-left:28px}.inav-roles h2{font-size:22px;margin:5px 0 10px;font-weight:500}.inav-roles p{font-size:14px;color:var(--muted)}.inav-hero{margin:0 0 48px}.inav-hero img{display:block;width:100%;max-height:490px;object-fit:contain;background:#111}.inav-case figcaption{font-size:12px;line-height:1.65;color:var(--muted);margin-top:12px;max-width:900px}.inav-chapter{margin:45px 0;padding-top:28px;border-top:1px solid var(--line)}.inav-copy{max-width:820px}.inav-chapter h2{font:400 clamp(25px,3vw,32px)/1.25 Georgia,serif;letter-spacing:-.02em}.inav-copy p{font-size:16px;line-height:1.9;color:var(--muted)}.inav-gallery{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px;margin-top:25px;align-items:start}.inav-gallery figure{margin:0}.inav-gallery figure:only-child{grid-column:1/-1;max-width:950px}.inav-gallery img{display:block;width:100%;height:auto;max-height:550px;object-fit:contain;background:#fff;border:1px solid var(--line)}.inav-gallery video{display:block;width:100%;max-height:550px;object-fit:contain;background:#111}.inav-document{padding:25px;border:1px solid var(--line);background:var(--card)}.inav-document h3{font-size:21px;font-weight:500;margin:0 0 15px}.inav-document p{font-size:14px;color:var(--muted)}@media(max-width:700px){.inav-roles,.inav-gallery{grid-template-columns:1fr}.inav-roles>div+div{border-left:0;border-top:1px solid var(--line);padding-left:0}.inav-case{padding-inline:22px}.inav-chapter{margin-top:30px}.inav-copy p{font-size:15px}}'''
(D / 'assets/inav-case.css').write_text(css, encoding='utf-8')

# Keep the promoted card and its metadata aligned with this case study.
for index, pre in [(D / 'index.html', ''), (D / 'projects/index.html', '../')]:
    document = index.read_text(encoding='utf-8')
    def update_card(match):
        card = match[0]
        if 'href="' + pre + 'projects/inav-fixed-wing/"' not in card:
            return card
        card = re.sub(r'<h3>.*?</h3>', '<h3>' + esc(project['title']) + '</h3>', card, count=1)
        card = re.sub(r'<img[^>]*>', '<img src="' + pre + esc(project['image']) + '" alt="Client flight image from the Ranger diagnostic report" loading="lazy">', card, count=1)
        card = re.sub(r'<p class="summary">.*?</p>', '<p class="summary">Remote configuration review, throttle-dependent yaw troubleshooting and Blackbox guidance for a client-owned aircraft.</p>', card, count=1)
        card = card.replace('cover report-cover', 'cover')
        return card
    document = re.sub(r'<article class="project showcase-card".*?</article>', update_card, document, flags=re.S)
    index.write_text(document, encoding='utf-8')
metadata = load('showcase.json')
metadata['titles'][project['id']] = project['title']
(ROOT / 'content/showcase.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
print('Rendered client-owned Ranger case with', 1 + sum(len(s[2]) for s in post['sections'] if len(s) > 2), 'reviewed images and', len(clips), 'verified clips.')
