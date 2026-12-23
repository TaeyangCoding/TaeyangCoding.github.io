"""Render accessible, static app introductions and screenshot guides."""
from html import escape as e


def linked_heading(app):
    name = e(app['name'])
    return (f'<a class="card-detail" href="/apps/{e(app["slug"])}/" aria-label="{name} 소개와 사용법">'
            f'{name} <span aria-hidden="true">사용법 보기 →</span></a>')


def screenshot(image, featured=False):
    src, alt, caption = (e(image[key]) for key in ('src', 'alt', 'caption'))
    w, h = image['width'], image['height']
    shape = 'portrait' if h > w else 'landscape'
    loading = 'eager' if featured else 'lazy'
    return f'''<figure class="guide-shot {shape}">
  <a href="{src}" class="shot-link" aria-label="{alt} 크게 보기">
    <img src="{src}" alt="{alt}" width="{w}" height="{h}" loading="{loading}" decoding="async">
    <span aria-hidden="true">크게 보기 ↗</span>
  </a>
  <figcaption>{caption}</figcaption>
</figure>'''


def usage_video(app_name, video):
    if not video:
        return ''
    src = e(video['src'])
    width, height = video.get('width', 720), video.get('height', 1280)
    layout = ' class="wide-video"' if width > height else ''
    return f'''<section class="guide-section guide-video" id="video" aria-labelledby="video-title">
    <div><h2 id="video-title">영상으로 보는 사용법</h2>
      <p>{e(video['description'])}</p>
      <p class="video-format">{e(video['duration'])} · 소리 없이 볼 수 있어요.</p>
    </div>
    <video{layout} controls playsinline preload="none" width="{width}" height="{height}" poster="{e(video['poster'])}" aria-label="{app_name} 사용법 영상">
      <source src="{src}" type="video/mp4">
      <a href="{src}">사용법 영상 파일 열기</a>
    </video>
  </section>
  '''


from updates import info

def detail_page(app, guide, platforms, actions, resources, header, footer):
    name = e(app['name'])
    slug = e(app['slug'])
    category = e(app.get('category', 'Mac용 문서 도구'))
    intro = e(guide['intro'])
    canonical = f'https://taeyang-code.com/apps/{slug}/'
    if 'icon' in app:
        identity = f'<img class="app-icon" src="{e(app["icon"])}" width="64" height="64" alt="">'
    else:
        identity = f'<span class="tool-letter" aria-hidden="true">{e(app["letter"])}</span>'
    steps = '\n'.join(f'<li><h3>{e(step["title"])}</h3><p>{e(step["body"])}</p></li>' for step in guide['steps'])
    uses = '\n'.join(f'<div><h3>{e(item["title"])}</h3><p>{e(item["body"])}</p></div>' for item in guide['benefits'])
    featured, *gallery = guide['images']
    photos = '\n'.join(screenshot(image) for image in gallery)
    faq = ''
    if guide.get('faq'):
        answers = ''.join(f'<details><summary>{e(item["question"])}</summary><p>{e(item["answer"])}</p></details>' for item in guide['faq'])
        faq = '<section class="guide-section" aria-labelledby="faq-title"><h2 id="faq-title">자주 묻는 질문</h2><div>' + answers + '</div></section>'
    back = '/#apps' if 'stores' in app else '/#mac-tools'
    permissions = ''
    if slug in {'hangeul-plus', 'pages-plus'}:
        editor = '한글' if slug == 'hangeul-plus' else 'Pages'
        permissions = f"""<section class="guide-section" id="permissions" aria-labelledby="permissions-title">
          <h2 id="permissions-title">권한과 개인정보 안내</h2>
          <div><h3>문서 접근</h3><p>{editor}에서 선택한 본문을 읽고 결과를 문서에 넣을 때 Mac의 손쉬운 사용 권한을 사용합니다. 시스템 설정의 ‘개인정보 보호 및 보안’에서 이 권한을 변경할 수 있습니다.</p>
          <h3>선택형 AI 편집</h3><p>OpenAI로 편집을 요청하면 선택한 문장과 요청 내용이 OpenAI에 전송됩니다. 보내기 전에 개인정보나 기밀이 포함되어 있는지 확인하세요.</p>
          <p>개인 API 키는 Mac 키체인에 저장됩니다. OpenAI API 사용료가 별도로 발생할 수 있습니다.</p></div>
        </section>"""
    return f'''<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{name} 소개와 사용법 | 태양코딩</title>
  <meta name="description" content="{intro}"><link rel="canonical" href="{canonical}">
  <meta property="og:title" content="{name} 소개와 사용법 | 태양코딩"><meta property="og:description" content="{intro}">
  <meta property="og:image" content="https://taeyang-code.com{e(featured['src'])}"><meta property="og:url" content="{canonical}">
  <link rel="icon" href="/apps/sun.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/app-guides.css">
</head>
<body>{header}
<main id="content" class="wrap guide">
  <a class="guide-back" href="{back}">← 앱 목록</a>
  <section class="guide-opening" aria-labelledby="app-name">
    <div class="guide-summary">
      <div class="guide-identity">{identity}<div><p>{category}</p><h1 id="app-name">{name}</h1></div></div>
      <p class="guide-headline">{e(guide['headline'])}</p>
      <p class="guide-intro">{intro}</p>
      <p class="guide-platform">{e(platforms)}</p>
{info(app) if 'stores' not in app else ''}
      <div class="guide-actions">{actions}<a class="jump" href="#how-to">사용법 읽기 ↓</a></div>
    </div>
    {screenshot(featured, featured=True)}
  </section>
{permissions}
  <section class="guide-section" id="how-to" aria-labelledby="how-title">
    <h2 id="how-title">처음 사용하는 방법</h2>
    <div class="guide-walkthrough">
      <ol class="guide-steps">{steps}</ol>
      <div class="guide-gallery">{photos}</div>
    </div>
  </section>
  {usage_video(name, guide.get('video'))}<section class="guide-section" aria-labelledby="uses-title">
    <h2 id="uses-title">이럴 때 써 보세요</h2><div class="guide-uses">{uses}</div>
  </section>
  {faq}<div class="guide-end"><a class="guide-back" href="{back}">← 앱 목록</a><div class="guide-resources">{resources}</div></div>
</main>
{footer}</body></html>
'''
