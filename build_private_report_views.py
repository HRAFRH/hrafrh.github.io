from pathlib import Path
import fitz,html,json,os,re,shutil,urllib.parse,hashlib
ROOT=Path(__file__).resolve().parent;D=ROOT/'docs';archive=ROOT/'private-source-reports';archive.mkdir(exist_ok=True)
manifest_path=archive/'manifest.json'
manifest=json.loads(manifest_path.read_text(encoding='utf8')) if manifest_path.exists() else {p.name:'reports/'+p.name for p in archive.glob('*.pdf')}
reports=D/'reports';readers={};titles={p['file']:p['title'] for p in json.loads((ROOT/'content/papers.json').read_text(encoding='utf-8-sig'))}
for source in list(D.rglob('*.pdf')):
 rel=source.relative_to(D).as_posix();slug=source.stem if rel.startswith('reports/') else source.stem+'-'+hashlib.sha1(rel.encode()).hexdigest()[:8];out=reports/'view'/slug;out.mkdir(parents=True,exist_ok=True)
 saved=archive/(source.name if rel.startswith('reports/') else hashlib.sha1(rel.encode()).hexdigest()[:8]+'-'+source.name)
 manifest[saved.name]=rel
 if not saved.exists() or saved.read_bytes()!=source.read_bytes():shutil.copy2(source,saved)
 doc=fitz.open(source);figures=[]
 for i,page in enumerate(doc):
  name=f'page-{i+1:02}.webp';asset=out/name
  if not asset.exists():
   from PIL import Image
   pix=page.get_pixmap(matrix=fitz.Matrix(1.65,1.65),alpha=False)
   Image.frombytes('RGB',(pix.width,pix.height),pix.samples).save(asset,quality=87,method=5)
  figures.append(f'<figure><img src="{name}" alt="Document page {i+1}" loading="lazy"><figcaption>Page {i+1} of {len(doc)}</figcaption></figure>')
 title=html.escape(titles.get(rel,source.stem.replace('-',' ').title()))
 (out/'index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>body{{margin:0;background:#eef0ef;color:#26343b;font:15px/1.6 Segoe UI,Arial,sans-serif}}header{{padding:20px 24px;background:#fafaf8;border-bottom:1px solid #dce2e2}}h1{{font-size:22px;margin:0}}header p{{margin:4px 0 0;color:#68777f}}main{{max-width:1050px;margin:auto;padding:22px 12px}}figure{{margin:0 0 28px}}img{{display:block;width:100%;height:auto;background:white;box-shadow:0 2px 12px #0001}}figcaption{{text-align:center;color:#68777f;padding:8px}}</style></head><body><header><h1>{title}</h1><p>Document preview</p></header><main>'+''.join(figures)+'</main></body></html>',encoding='utf-8')
 readers[source.resolve()]=(out/'index.html').resolve()
 doc.close()
# Rewrite every local report-PDF anchor and embedded viewer to image-page readers.
for page in D.rglob('*.html'):
 if reports/'view' in page.parents:continue
 text=page.read_text(encoding='utf-8');old=text
 def anchor(m):
  attrs,url,body=m.groups();u=urllib.parse.urlsplit(html.unescape(url))
  if u.scheme:return m[0]
  target=(page.parent/urllib.parse.unquote(u.path)).resolve()
  if target not in readers:return m[0]
  href=os.path.relpath(readers[target],page.parent).replace('\\','/')
  attrs=re.sub(r'\sdownload(?:="[^"]*")?','',attrs)
  if not re.search(r'<img\b',body):body='View document pages'
  return '<a'+attrs+' href="'+href+'">'+body+'</a>'
 text=re.sub(r'<a([^>]*?)\s+href="([^"]+\.pdf(?:[?#][^"]*)?)"[^>]*>(.*?)</a>',anchor,text,flags=re.S|re.I)
 def frame(m):
  attrs,url,tail=m.groups();u=urllib.parse.urlsplit(html.unescape(url));target=(page.parent/urllib.parse.unquote(u.path)).resolve()
  if u.scheme or target not in readers:return m[0]
  href=os.path.relpath(readers[target],page.parent).replace('\\','/')
  return '<iframe'+attrs+'src="'+href+'"'+tail+'></iframe>'
 text=re.sub(r'<iframe([^>]*?)src="([^"]+\.pdf(?:[?#][^"]*)?)"([^>]*)></iframe>',frame,text,flags=re.S|re.I)
 text=text.replace('Read the PDF here','Read document pages').replace('Read PDF on this page','Read document pages')
 if text!=old:page.write_text(text,encoding='utf-8')
# Preserve all PDF originals outside the served root.
manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf8')
for name,rel in manifest.items():
 source=(D/rel).resolve();target=(archive/name).resolve()
 assert source.is_relative_to(D.resolve()) and target.parent==archive.resolve()
 if source.exists():source.replace(target)
print(f'Converted {len(readers)} PDF files to image readers; originals remain outside docs/.')
