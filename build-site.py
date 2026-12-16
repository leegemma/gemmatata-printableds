from html import escape
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORIGIN = "https://leegemma.github.io/gemmatata-printableds/"
BRAND = "젬마타타의 서식 서랍"
MEASUREMENT_ID = "G-1B25PKP3B8"
AD_CLIENT = "ca-pub-2943765247691714"
AD_SLOT = "5923712142"

CATEGORIES = {
    "habit-trackers": ("해빗 트래커", "하루부터 1년까지, 반복하고 싶은 습관을 기록해요."),
    "workouts": ("운동 트래커", "팔·등·배·엉덩이 운동의 세트와 반복 횟수를 기록해요."),
    "intake": ("복용 기록표", "영양제나 약을 언제 복용했는지 체크해요."),
    "mandalart": ("만다라트", "큰 목표 하나를 작은 목표와 실천 항목으로 나눠요."),
    "planners": ("달력·플래너", "한 달 일정과 한 주 계획을 종이나 아이패드에 적어요."),
}

# category, page slug, asset stem, name, description, page count, preview color
FORMS = [
    ("habit-trackers", "monthly", "monthly-habit-tracker-a4", "월간 해빗 트래커",
     "습관 다섯 가지를 적고, 한 달 동안 실천한 날을 체크해요.", 1, "sage"),
    ("habit-trackers", "weekly", "weekly-habit-tracker-a4", "주간 해빗 트래커",
     "습관 다섯 가지를 월요일부터 일요일까지 넓은 칸에 체크해요.", 1, "sage"),
    ("habit-trackers", "daily", "daily-habit-tracker-a4", "데일리 해빗 트래커",
     "오늘의 습관 여섯 가지와 실천 여부, 짧은 메모를 남겨요.", 1, "sand"),
    ("habit-trackers", "yearly", "yearly-habit-tracker-a4", "연간 해빗 트래커",
     "습관 하나를 정해 1월부터 12월까지 이어온 날을 모아 봐요.", 1, "mist"),
    ("workouts", "arms", "arm-workout-tracker-a4", "팔 운동 트래커",
     "덤벨 컬, 해머 컬, 트라이셉스 푸시다운의 세트와 중량을 기록해요.", 1, "sage"),
    ("workouts", "back", "back-workout-tracker-a4", "등 운동 트래커",
     "랫 풀다운, 시티드 로우, 원암 덤벨 로우의 세트와 중량을 기록해요.", 1, "mist"),
    ("workouts", "core", "core-workout-tracker-a4", "배 운동 트래커",
     "크런치, 데드 버그, 플랭크의 반복 횟수나 시간을 기록해요.", 1, "sand"),
    ("workouts", "glutes", "glute-workout-tracker-a4", "엉덩이 운동 트래커",
     "힙 쓰러스트, 런지, 힙 어브덕션, 글루트 브리지를 기록해요.", 1, "clay"),
    ("intake", "medication", "intake-tracker-a4", "영양제·복용 기록표",
     "한 장에 한 가지를 기록하고, 날짜별로 하루 최대 세 번 체크해요.", 1, "clay"),
    ("mandalart", "template", "mandalart-a4", "만다라트 빈 양식과 작성 예시",
     "9×9 빈 양식과 ‘꾸준히 창작하는 한 해’를 주제로 채운 새해 목표 예시를 담았어요.", 2, "sand"),
    ("planners", "2027-calendar", "2027-calendar-a4", "2027년 달력",
     "1월부터 12월까지, 월요일부터 시작하는 가로형 달력이에요.", 12, "mist"),
    ("planners", "weekly-planner", "undated-weekly-planner-a4", "날짜 없는 주간 플래너",
     "시작 날짜를 직접 적고, 월요일부터 일요일까지 한 장에 일정을 정리해요.", 1, "sage"),
]


# Series number, layout name, practical difference, and preview color.
CALENDAR_DESIGNS = (
    (2, "세로 기본형", "세로로 긴 페이지에 한 달 일정을 한눈에 펼쳐요.", "mist"),
    (3, "오른쪽 메모", "달력 오른쪽에 일정과 함께 기억해 둘 메모를 적어요.", "sand"),
    (4, "주간 포커스", "달력 옆 주차별 칸에 이번 주의 우선순위를 적어요.", "sage"),
    (5, "세이지 카드", "옅은 세이지색과 카드형 날짜 칸으로 한 달을 구분해요.", "sage"),
    (6, "주말 강조", "토요일과 일요일을 색으로 구분해 주말 일정을 찾기 쉬워요.", "clay"),
    (7, "앞뒤 달 미리보기", "전달과 다음 달 작은 달력으로 이어지는 일정을 확인해요.", "mist"),
    (8, "도트 그리드", "날짜 칸에 점이 있어 글씨나 작은 표시를 정렬하기 편해요.", "sand"),
    (9, "하단 체크리스트", "달력 아래에 할 일을 적고 하나씩 체크해요.", "clay"),
    (10, "한 줄 일정표", "하루에 한 줄씩 일정이나 마감을 시간순으로 적어요.", "mist"),
    (11, "월간 대시보드", "달력과 함께 이번 달 우선순위와 메모를 한 장에 모아요.", "sage"),
    (12, "날짜 원형", "원으로 표시된 날짜를 따라 기록하고 싶은 날을 표시해요.", "clay"),
)
CALENDAR_LANGUAGES = (("ko", "한글판"), ("en", "영문판"))
CALENDAR_PREVIEW_VERSION = 2
CALENDAR_FORMS = {
    language: [
        ("planners", f"2027-{number:02}-{language}", f"calendar-2027-{number:02}-{language}",
         f"2027 달력 {number}탄 · {name} ({label})", description, 12, tone)
        for number, name, description, tone in CALENDAR_DESIGNS
    ]
    for language, label in CALENDAR_LANGUAGES
}
PORTRAIT_ASSETS = {forms[0][2] for forms in CALENDAR_FORMS.values()}
CALENDAR_SHARE_TITLES = {
    f"planners/{slug}/": f"2027 달력 {number}탄 · {label}\n{name}"
    for language, label in CALENDAR_LANGUAGES
    for (number, name, _, _), (_, slug, *_rest) in zip(CALENDAR_DESIGNS, CALENDAR_FORMS[language])
}
FORMS += [form for forms in CALENDAR_FORMS.values() for form in forms]


SHARE_CARDS = []


def write_page(path, title, description, image, active, content, *, show_ad=False, scripts=False):
    share_slug = path.strip("/").replace("/", "-") or "home"
    share_title = title.split(" | ", 1)[0]
    image_title = share_title.removesuffix(" 무료 PDF")
    if not path:
        image_title = "젬마타타의\n서식 서랍"
    elif path == "planners/weekly-planner/":
        image_title = "날짜 없는\n주간 플래너"
    SHARE_CARDS.append({"slug": share_slug, "title": CALENDAR_SHARE_TITLES.get(path, image_title), "asset": image})
    image_version = f"?v={CALENDAR_PREVIEW_VERSION}" if path in CALENDAR_SHARE_TITLES else ""
    prefix = "../" * len(Path(path).parts)
    links = {"": "홈", **{key: label for key, (label, _) in CATEGORIES.items()}}
    nav_items = []
    active_value = "location" if len(Path(path).parts) == 2 else "page"
    for route, label in links.items():
        href = prefix + (route + "/" if route else "./")
        current = f' aria-current="{active_value}"' if route == active else ""
        nav_items.append(f'        <a href="{href}"{current}>{label}</a>')
    nav = "\n".join(nav_items)
    ad_script = (
        f'  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={AD_CLIENT}" crossorigin="anonymous"></script>'
        if show_ad else ""
    )
    ad_unit = f'''
  <aside class="container footer-ad" aria-label="광고">
    <ins class="adsbygoogle" style="display:block" data-ad-client="{AD_CLIENT}"
         data-ad-slot="{AD_SLOT}" data-ad-format="auto" data-full-width-responsive="true"></ins>
    <script>(window.adsbygoogle = window.adsbygoogle || []).push({{}});</script>
  </aside>''' if show_ad else ""
    script = f'  <script defer src="{prefix}site.js"></script>' if scripts else ""
    full_title = escape(title)
    full_description = escape(description)
    markup = f'''<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <script async src="https://www.googletagmanager.com/gtag/js?id={MEASUREMENT_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag() {{ dataLayer.push(arguments); }}
    gtag('js', new Date());
    gtag('config', '{MEASUREMENT_ID}');
  </script>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{full_title}</title>
  <meta name="description" content="{full_description}">
  <meta name="theme-color" content="#f8f8f3">
  <meta property="og:title" content="{full_title}">
  <meta property="og:description" content="{full_description}">
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:image" content="{ORIGIN}assets/share/{share_slug}.jpg{image_version}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{escape(share_title)} 서식 미리보기">
  <meta property="og:url" content="{ORIGIN}{path}">
  <link rel="canonical" href="{ORIGIN}{path}">
  <link rel="stylesheet" href="{prefix}style.css">
{script}
{ad_script}
</head>
<body>
  <header class="site-header">
    <div class="container header-row">
      <a class="wordmark" href="{prefix}./" aria-label="{BRAND} 홈">{BRAND}</a>
      <nav aria-label="서식 메뉴">
{nav}
      </nav>
    </div>
  </header>
  <main class="container">
{content}
  </main>
  <footer class="site-footer container">
    <a class="wordmark" href="{prefix}./">{BRAND}</a>
    <a href="https://blog.naver.com/pinbeemo">네이버 블로그</a>
  </footer>{ad_unit}
</body>
</html>
'''
    destination = ROOT / path / "index.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(markup, encoding="utf-8")


def preview(prefix, asset, title, *, eager=False):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    width, height = (1018, 1440) if asset in PORTRAIT_ASSETS else (1440, 1018)
    image_version = f"?v={CALENDAR_PREVIEW_VERSION}" if asset.startswith("calendar-2027-") else ""
    return (f'<img class="paper" src="{prefix}assets/{asset}.png{image_version}" alt="{escape(title)}" '
            f'width="{width}" height="{height}" {loading}>')


def copy_button(url, title):
    return (f'<button type="button" class="button secondary" data-copy="{ORIGIN}{url}" '
            f'aria-label="{escape(title)} 페이지 링크 복사" hidden>링크 복사</button>')


summary_cards = "\n".join(
    f'''      <a class="summary-card card" id="{key}" href="{key}/" data-collection-link>
        <h3>{label}</h3>
        <p>{description}</p>
      </a>'''
    for key, (label, description) in CATEGORIES.items()
)
write_page("", BRAND + " | 무료 플래너와 기록표",
           "해빗 트래커, 운동과 복용 기록표, 만다라트, 달력과 주간 플래너를 고를 수 있는 무료 PDF 자료실.",
           "2027-calendar-a4", "", f'''    <section class="hero" aria-labelledby="home-title">
      <div>
        <p class="eyebrow">굿노트 · A4 인쇄용 PDF</p>
        <h1 id="home-title">무료 플래너와 기록표</h1>
        <p class="hero-description">달력, 계획표, 트래커 중 지금 필요한 서식을 골라 쓰세요.</p>
        <a class="button primary" href="#collections">서식 종류 보기</a>
      </div>
      <figure class="hero-art mist">
        {preview("", "2027-calendar-a4", "2027년 1월 달력 예시", eager=True)}
      </figure>
    </section>
    <section class="collection" id="collections" aria-labelledby="collections-title">
      <h2 id="collections-title">서식 종류</h2>
      <div class="card-grid">
{summary_cards}
      </div>
    </section>''', show_ad=True, scripts=True)

def catalog_cards(entries, *, heading="h2"):
    cards = []
    for category, slug, asset, name, description, _, tone in entries:
        url = f"{category}/{slug}/"
        portrait = " portrait-art" if asset in PORTRAIT_ASSETS else ""
        cards.append(f'''      <article class="card">
        <a class="card-art {tone}{portrait}" href="{slug}/" aria-label="{escape(name)} 서식 보기">
          {preview("../", asset, "")}
        </a>
        <div class="card-copy">
          <{heading}>{name}</{heading}>
          <p>{description}</p>
          <div class="actions">
            <a class="button primary" href="{slug}/">서식 보기</a>
            {copy_button(url, name)}
          </div>
        </div>
      </article>''')
    return chr(10).join(cards)


for category, (label, summary) in CATEGORIES.items():
    entries = [form for form in FORMS if form[0] == category]
    groups = ""
    if category == "planners":
        entries = [form for form in entries if form[1] in {"2027-calendar", "weekly-planner"}]
        for language, version in CALENDAR_LANGUAGES:
            groups += f'''
      <section class="calendar-series" aria-labelledby="series-{language}">
        <h2 id="series-{language}">2027 달력 시리즈 · {version}</h2>
        <div class="card-grid">
{catalog_cards(CALENDAR_FORMS[language], heading="h3")}
        </div>
      </section>'''
    jump_links = ""
    if groups:
        jump_links = '''
      <div class="actions">
        <a class="button secondary" href="#series-ko">한글 달력 2~12탄</a>
        <a class="button secondary" href="#series-en">영문 달력 2~12탄</a>
      </div>'''
    write_page(f"{category}/", f"{label} | {BRAND}", summary, entries[0][2], category,
               f'''    <section class="catalog" aria-labelledby="category-title">
      <h1 id="category-title">{label}</h1>
      <p class="intro">{summary}</p>{jump_links}
      <div class="card-grid">
{catalog_cards(entries)}
      </div>{groups}
      <p class="visually-hidden" role="status" data-copy-status></p>
    </section>''', scripts=True)

for category, slug, asset, name, description, pages, tone in FORMS:
    label = CATEGORIES[category][0]
    orientation = "세로" if asset in PORTRAIT_ASSETS else "가로"
    figure_class = " portrait-preview" if orientation == "세로" else ""
    url = f"{category}/{slug}/"
    pdf = f"../../assets/{asset}.pdf"
    previews = [(asset, "빈 양식" if category == "mandalart" else f"{name} 미리보기")]
    if category == "mandalart":
        previews.append(("mandalart-a4-page-2", "새해 목표 작성 예시"))
    figures = "\n".join(
        f'''        <figure class="hero-art {tone}{figure_class}">
          <a class="paper-link" href="{pdf}{f'#page={number}' if len(previews) > 1 else ''}" target="_blank" rel="noopener" aria-label="{escape(caption)} (새 탭)">
            {preview("../../", picture, "", eager=number == 1)}
          </a>
          <figcaption>{caption}</figcaption>
        </figure>'''
        for number, (picture, caption) in enumerate(previews, 1)
    )
    write_page(url, f"{name} 무료 PDF | {BRAND}", description, asset, category,
               f'''    <section class="catalog" aria-labelledby="form-title">
      <a class="back-link" href="../">{label} 목록</a>
      <h1 id="form-title">{name}</h1>
      <p class="intro">{description}</p>
      <p class="format">A4 {orientation} · {pages}페이지</p>
      <div class="actions">
        <a class="button primary" href="{pdf}" download>무료 PDF 다운로드</a>
        {copy_button(url, name)}
      </div>
      <p class="visually-hidden" role="status" data-copy-status></p>
      <div class="preview-grid">
{figures}
      </div>
      <p class="format print-guide">인쇄할 때는 A4 {orientation} · 실제 크기(100%)를 선택하세요. 아이패드에서는 PDF를 필기 앱으로 가져오세요.</p>
    </section>''', show_ad=True, scripts=True)

if "--share-cards" in sys.argv:
    print(json.dumps(SHARE_CARDS, ensure_ascii=False))
