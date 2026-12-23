"""Search metadata for the existing static site; no service or runtime dependency."""
import json
import re
import subprocess
from pathlib import Path
from html import escape
from xml.etree.ElementTree import Element, SubElement, tostring

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://taeyang-code.com'

def enhance_site():
    data = json.loads((ROOT / 'apps/apps.json').read_text())
    apps = data['apps'] + data['macDownloads']
    descriptions = json.loads((ROOT / "apps/guides.json").read_text())
    icons = {a.get('icon'): a['name'] + ' 앱 아이콘' for a in apps if a.get('icon')}
    icons['/apps/sun.svg'] = '태양코딩 로고'
    org = {'@type': 'Organization', '@id': ORIGIN + '/#organization', 'name': '태양코딩', 'url': ORIGIN + '/', 'logo': ORIGIN + '/apps/sun.svg', 'email': 'taeyang1238@icloud.com', 'sameAs': ['https://www.threads.com/@taeyang_code', 'https://apps.apple.com/kr/developer/id6808828707']}
    website = {'@type': 'WebSite', '@id': ORIGIN + '/#website', 'url': ORIGIN + '/', 'name': '태양코딩', 'inLanguage': 'ko', 'publisher': {'@id': org['@id']}}
    tracked = subprocess.check_output(['git', 'ls-files', '*.html'], cwd=ROOT, text=True).splitlines()
    tracked = sorted(set(tracked) | {'updates/index.html'})
    policy = {}
    for app in json.loads((ROOT / 'apps/privacy-links.json').read_text())['apps']:
        for key, label in [('applePrivacy','Apple'),('androidPrivacy','Android')]:
            if app.get(key):
                policy[app[key].split(ORIGIN + '/')[1]] = (app['app'], label)
    urls = []
    guides = {f'apps/{a["slug"]}/index.html': a for a in apps}
    for relative in tracked:
        # Review packets and download archives are not public discovery pages.
        if any(part in {'review', 'downloads', 'tools', 'assets'} for part in Path(relative).parts):
            continue
        path = ROOT / relative
        if not path.exists():
            continue
        url = ORIGIN + '/' + (relative[:-10] if relative.endswith('index.html') else relative)
        urls.append(url)
        content = path.read_text()
        if relative == 'index.html':
            verification = '<meta name="naver-site-verification" content="3bd998e6f2994044fc824d022afb26b6797d7ebf" />'
            if 'name="naver-site-verification"' not in content:
                content = content.replace('</head>', verification + '</head>', 1)
        if relative in {'index.html', 'apps/index.html'} or relative in guides:
            def alt(match):
                tag = match.group(0)
                src = re.search(r'src="([^"]+)"', tag)
                if src and src[1] in icons:
                    tag = re.sub(r'alt=""', 'alt="' + escape(icons[src[1]], quote=True) + '"', tag)
                return tag
            content = re.sub(r'<img\b[^>]*>', alt, content)
        title_match = re.search(r'<title>(.*?)</title>', content, re.S | re.I)
        title = title_match[1] if title_match else '태양코딩'
        graph = [org, website, {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'inLanguage': 'ko', 'isPartOf': {'@id': website['@id']}}]
        if relative in policy:
            name, platform = policy[relative]
            summary = escape(f'{name} {platform} 앱의 개인정보 처리방침과 문의 방법을 확인하세요.', quote=True)
            meta = ''
            if 'name="description"' not in content:
                meta += f'<meta name="description" content="{summary}">'
            if 'property="og:title"' not in content:
                meta += f'<meta property="og:title" content="{escape(name)} · {platform} 개인정보 처리방침">'
            content = content.replace('</head>', meta + '</head>', 1)
        if relative in guides:
            a = guides[relative]
            app = {'@type': 'SoftwareApplication', '@id': url + '#app', 'name': a['name'], 'url': url, 'description': a.get('description', title), 'applicationCategory': 'UtilitiesApplication', 'publisher': {'@id': org['@id']}}
            platforms = a.get('platforms', [])
            app['operatingSystem'] = ', '.join({'ios': 'iOS', 'android': 'Android', 'mac': 'macOS'}[p] for p in platforms) or a.get('requirements', 'macOS')
            if a.get('icon'):
                app['image'] = ORIGIN + a['icon']
            if a.get('sha256'):
                app.update(description=descriptions[a['slug']]['intro'], softwareVersion=a['version'], downloadUrl=ORIGIN+a['url'], dateModified=a['date'])
            graph.append(app)
            graph[2]['mainEntity'] = {'@id': app['@id']}
        block = '<script id="site-structured-data" type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
        content = re.sub(r'<script id="site-structured-data".*?</script>', '', content, flags=re.S)
        if not re.search(r'rel=["\']canonical["\']', content, re.I):
            block = '<link rel="canonical" href="' + url + '">' + block
        content = re.sub(r'</head>', lambda _: block + '</head>', content, count=1, flags=re.I)
        # Relevant return paths on the two diagnosed policy pages, without padding legal text.
        if relative in {'lectionarywidget/privacy.html', 'scriptureclock/privacy.html'}:
            slug = 'lectionary' if relative.startswith('lectionarywidget') else 'scriptureclock'
            links = f'<nav aria-label="관련 페이지"><a href="/apps/{slug}/">앱 소개와 사용법</a> · <a href="/">태양코딩 앱 목록</a></nav>'
            if 'aria-label="관련 페이지"' not in content:
                content = content.replace('</body>', links + '</body>')
        path.write_text(content)
    sitemap = Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for url in sorted(set(urls)):
        SubElement(SubElement(sitemap, 'url'), 'loc').text = url
    (ROOT / 'sitemap.xml').write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n' + tostring(sitemap, encoding='utf-8') + b'\n')
    (ROOT / 'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: ' + ORIGIN + '/sitemap.xml\n')
    lines = ['# 태양코딩', '', '> 일상에 필요한 앱과 Mac 문서 도구를 만드는 개발자 브랜드입니다. 공식 다운로드, 실제 화면, 사용법과 고객지원을 제공합니다.', '', '## 앱 소개와 사용법']
    lines += [f'- [{a["name"]}]({ORIGIN}/apps/{a["slug"]}/): {a.get("description", a.get("requirements", "소개와 사용법"))}' for a in apps]
    lines += ['', '## 공식 안내', f'- [앱 목록]({ORIGIN}/)', f'- [업데이트 내역]({ORIGIN}/updates/)', f'- [사이트맵]({ORIGIN}/sitemap.xml)', '', '각 앱의 지원 기기·판매 여부·가격·이용권·개인정보 처리는 해당 앱 소개, 연결된 공식 스토어와 앱별 처리방침을 기준으로 확인하세요. 앱마다 무료·유료 범위가 다릅니다. 문의: taeyang1238@icloud.com', '']
    (ROOT / 'llms.txt').write_text('\n'.join(lines))
    print(f'Search metadata: {len(set(urls))} pages')
