"""Render public release information from the reviewed catalog."""
from html import escape as e

def info(app):
    link = f'/updates/#{e(app["slug"])}'
    if 'stores' in app:
        return f'<a class="updates-link" href="{link}">업데이트 내역</a>'
    return (f'<p class="release-info">{e(app["version"])} · <time datetime="{app["date"]}">{app["date"]}</time>'
            f' · <a class="updates-link" href="{link}">변경 내용</a></p>')

def page(data, header, footer):
    sections = []
    for a in data['macDownloads'] + data['apps']:
        slug, name = e(a['slug']), e(a['name'])
        rows = []
        sources = [('Mac 기본판', a)] if 'stores' not in a else [
            ('iOS', a['stores']['apple']), ('Android', a['stores'].get('google', {}))]
        for platform, entry in sources:
            if entry.get('status', 'public') != 'public':
                continue
            for item in [entry] + entry.get('history', []):
                if not item.get('version') or not item.get('date'):
                    continue
                rows.append(f'<li><strong>{platform} {e(item["version"])}</strong> <time datetime="{item["date"]}">{item["date"]}</time><p>{e(item["note"])}</p></li>')
        if a.get("stores", {}).get("google", {}).get("status") == "public":
            rows.append(f'<li><a href="{e(a["stores"]["google"]["url"])}">Android 변경 내용은 Google Play에서 확인 ↗</a></li>')
        if not rows:
            rows.append('<li>공개된 버전이 확인되면 이곳에서 안내합니다.</li>')
        sections.append(f'<section id="{slug}"><h2><a href="/apps/{slug}/">{name} ↗</a></h2><ul>{"".join(rows)}</ul></section>')
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>앱별 업데이트 내역 | 태양코딩</title>
<meta name="description" content="한글 플러스와 Pages Plus 기본판, 태양코딩 앱의 버전별 변경 사항과 배포일을 확인하세요.">
<link rel="stylesheet" href="/assets/site.css"><link rel="icon" href="/apps/sun.svg"></head>
<body>{header}<main id="content" class="wrap updates">
<a href="/apps/">← 앱 다운로드</a><h1>업데이트 내역</h1>
<p>한국 시간 기준으로 확인한 배포 내역입니다. 앱 이름을 누르면 사용법과 다운로드 링크를 볼 수 있습니다.</p>
{''.join(sections)}</main>{footer}</body></html>"""
