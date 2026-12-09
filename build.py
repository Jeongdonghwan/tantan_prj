"""src/ → out/ 빌드.  python -I build.py [https://도메인]   (주소 생략 시 로컬 미리보기 주소)

https 주소로 빌드하면 공개용: "확인 필요" 상자와 자료가 아직 없는 구간(data-pending)을 뺀다.
하는 일: 주소·수정일 치환, FAQ 구조화 데이터 생성(본문 details 에서), sitemap·robots·rss 작성.
본문·title 을 바꾼 날은 UPDATED 를 그날로 올린다(사이트맵 lastmod·화면 날짜·dateModified 가 여기서 나온다).
"""
import html, json, re, shutil, sys
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta
from pathlib import Path

UPDATED = '2026-12-03'
SITE = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000').rstrip('/')
ROOT = Path(__file__).parent
SRC, OUT = ROOT / 'src', ROOT / 'out'

shutil.copytree(SRC, OUT, dirs_exist_ok=True)   # 미리보기 서버가 out/ 을 잡고 있어도 덮어쓴다

page = (SRC / 'index.html').read_text(encoding='utf-8')
text = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
faq = re.findall(r'<details[^>]*><summary>(.*?)</summary><p>(.*?)</p></details>', page, flags=re.S)
assert len(faq) >= 4, 'FAQ 를 찾지 못했다 — details 마크업이 바뀌었는지 확인'
ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
    {'@type': 'Question', 'name': text(q), 'acceptedAnswer': {'@type': 'Answer', 'text': text(a)}} for q, a in faq]}
page = page.replace('<!--FAQ_JSONLD-->', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
if SITE.startswith('https://'):   # 공개용
    page = re.sub(r'\s*<p class="draft">.*?</p>', '', page, flags=re.S)
    page, n = re.subn(r'<section[^>]*data-pending.*?</section>\s*', '', page, flags=re.S)
    print(f'공개용 빌드: 자료 대기 구간 {n}개 제외')
page = page.replace('__SITE_URL__', SITE).replace('__UPDATED__', UPDATED)
assert '__' not in re.sub(r'<script.*?</script>', '', page, flags=re.S), '치환 안 된 자리표시가 남았다'
(OUT / 'index.html').write_text(page, encoding='utf-8')

(OUT / 'sitemap.xml').write_text(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f'  <url><loc>{SITE}/</loc><lastmod>{UPDATED}</lastmod></url>\n</urlset>\n', encoding='utf-8')
(OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')

title = text(re.search(r'<title>(.*?)</title>', page, flags=re.S).group(1))
main = re.search(r'<main.*?</main>', page, flags=re.S).group(0)
body = re.sub(r'\s+', ' ', text(re.sub(r'<(form|svg).*?</\1>|<p class="draft">.*?</p>', '', main, flags=re.S)))
pub = format_datetime(datetime.fromisoformat(UPDATED).replace(hour=9, tzinfo=timezone(timedelta(hours=9))))
(OUT / 'rss.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
    f'<title>탄탄매트</title><link>{SITE}/</link><description>층간소음 방지 매트 전문 시공</description>'
    f'<item><title>{html.escape(title)}</title><link>{SITE}/</link><guid>{SITE}/</guid><pubDate>{pub}</pubDate>'
    f'<description><![CDATA[{body}]]></description></item></channel></rss>\n', encoding='utf-8')

(OUT / 'llms.txt').write_text(f'''# 탄탄매트 (TANTAN MAT)

> 층간소음 방지 매트 전문 시공 업체. 논슬립 시공매트 탄탄 1200·800·700.

- [{title}]({SITE}/): 제품 규격·컬러, 시공 절차, 자주 묻는 질문, 견적 신청
''', encoding='utf-8')

print(f'out/ 빌드 완료 — {SITE}  (FAQ {len(faq)}개, 수정일 {UPDATED})')
