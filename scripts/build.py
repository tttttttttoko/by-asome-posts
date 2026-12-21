#!/usr/bin/env python3
"""by_asome GitHub 공용 창고 정적 사이트 빌더.

사용법:
    python3 scripts/by_asome_posts_build.py

`repos/by-asome-posts/posts/*/meta.json` 을 읽어
  - 루트 posts.json
  - 루트 index.html  (JS 없이도 최신 글이 맨 위에 보이는 정적 목록)
  - 각 posts/<id>/index.html (제목 3안·원고·해시태그·이미지 6장·복사 버튼)
을 다시 만든다. 새 회차를 추가할 때는 `posts/<YYYY-MM-DD-HH>/` 폴더에
post.txt, 01.jpg~06.jpg, meta.json 만 넣고 이 스크립트를 한 번 돌리면 된다.
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve()
# 저장소 안(scripts/build.py)에서 돌든, 워크스페이스(scripts/by_asome_posts_build.py)에서 돌든
# by-asome-posts 폴더를 찾아낸다.
if (HERE.parent.parent / "posts").is_dir():
    REPO_DIR = HERE.parent.parent
else:
    REPO_DIR = HERE.parent.parent / "repos" / "by-asome-posts"
OWNER = "tttttttttoko"
REPO = "by-asome-posts"
BASE_URL = f"https://{OWNER}.github.io/{REPO}/"
RAW_BASE = f"https://raw.githubusercontent.com/{OWNER}/{REPO}/main/"

SITE_TITLE = "by_asome 공용 창고"
SITE_SUBTITLE = "살림·육아 꿀템 연구소 · 매일 06시/12시 원고·이미지·제목 3안"

BASE_CSS = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body { margin: 0; background: #f5f6f4; color: #1d1d1f;
  font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", "Segoe UI", sans-serif;
  line-height: 1.65; -webkit-text-size-adjust: 100%; }
a { color: #05843f; }
.wrap { max-width: 760px; margin: 0 auto; padding: 18px 16px 48px; }
header.top { padding: 6px 0 14px; }
header.top h1 { font-size: 22px; margin: 0 0 4px; letter-spacing: -0.02em; }
header.top p { margin: 0; color: #555; font-size: 14px; }
.badge { display: inline-block; background: #e6f7ec; color: #067a3a; border-radius: 999px;
  padding: 2px 10px; font-size: 12.5px; font-weight: 700; }
.card { background: #fff; border: 1px solid #e3e6e1; border-radius: 14px; padding: 16px; margin: 14px 0; }
.card h2 { font-size: 17px; margin: 0 0 10px; letter-spacing: -0.01em; }
.card h3 { font-size: 15px; margin: 14px 0 6px; }
.muted { color: #666; font-size: 13.5px; }
.small { font-size: 12.5px; color: #777; }
.kv { margin: 8px 0 0; padding: 0; list-style: none; font-size: 14px; }
.kv li { padding: 2px 0; }
.kv b { display: inline-block; min-width: 82px; color: #444; font-weight: 700; }
.titles { list-style: none; margin: 0; padding: 0; }
.titles li { display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
  border: 1px solid #e6e8e4; border-radius: 10px; padding: 10px 12px; margin: 8px 0; background: #fbfcfa; }
.titles .tag { flex: none; background: #eef3ff; color: #2c4fb3; font-size: 12px; font-weight: 700;
  border-radius: 6px; padding: 1px 7px; }
.titles .t { flex: 1 1 220px; font-weight: 700; font-size: 14.5px; word-break: keep-all; }
button.copy { flex: none; border: 1px solid #cfd4cc; background: #fff; color: #222; border-radius: 8px;
  padding: 6px 10px; font-size: 12.5px; font-weight: 700; cursor: pointer; font-family: inherit; }
button.copy:active { background: #eaf7ee; }
button.copy.big { width: 100%; padding: 11px 12px; font-size: 14px; margin: 6px 0 8px; }
pre.post { white-space: pre-wrap; word-break: break-word; margin: 0; padding: 14px;
  background: #fbfbf9; border: 1px solid #e6e8e4; border-radius: 10px;
  font-family: inherit; font-size: 14.5px; line-height: 1.75; }
pre.post.plain { background: #fff; border-style: dashed; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; margin: 4px 0 10px; }
.tags span { background: #f0f4ff; color: #24408f; border-radius: 999px; padding: 3px 9px; font-size: 12.5px; }
.gallery { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
@media (max-width: 480px) { .gallery { grid-template-columns: 1fr; } }
figure { margin: 0; background: #fff; border: 1px solid #e6e8e4; border-radius: 10px; overflow: hidden; }
figure img { display: block; width: 100%; height: auto; }
figcaption { padding: 8px 10px; font-size: 12.5px; color: #555; display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; }
.links { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 0; padding: 0; list-style: none; }
.links a { display: inline-block; border: 1px solid #cfd4cc; border-radius: 8px; padding: 6px 10px;
  font-size: 13px; text-decoration: none; background: #fff; }
.links a:active { background: #eaf7ee; }
.list { list-style: none; margin: 0; padding: 0; }
.list li { border-top: 1px solid #eef0ec; padding: 10px 0; }
.list li:first-child { border-top: 0; }
.list a.title { font-weight: 700; font-size: 15px; text-decoration: none; }
.hero { border: 2px solid #9fdcb5; }
.crumb { margin: 0 0 8px; font-size: 13.5px; }
footer { margin-top: 24px; color: #888; font-size: 12.5px; text-align: center; }
details summary { cursor: pointer; font-weight: 700; font-size: 14px; padding: 4px 0; }
code { background: #f1f3ef; border-radius: 4px; padding: 1px 5px; font-size: 12.5px; }
"""

COPY_SCRIPT = """
(function () {
  function flash(btn) {
    var old = btn.getAttribute('data-label') || btn.textContent;
    btn.setAttribute('data-label', old);
    btn.textContent = '복사됨!';
    setTimeout(function () { btn.textContent = old; }, 1300);
  }
  function fallback(text, btn) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.focus(); ta.select();
    try { document.execCommand('copy'); flash(btn); } catch (e) { alert('복사가 안 되면 길게 눌러 직접 복사해 주세요.'); }
    document.body.removeChild(ta);
  }
  function copy(text, btn) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { flash(btn); }, function () { fallback(text, btn); });
    } else { fallback(text, btn); }
  }
  var targets = { 'copy-post': 'post-text', 'copy-tags': 'hashtag-text' };
  document.querySelectorAll('button[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var key = btn.getAttribute('data-copy');
      var el = document.getElementById(targets[key] || key);
      if (el) copy(el.textContent.trim(), btn);
    });
  });
  document.querySelectorAll('button[data-copy-title]').forEach(function (btn) {
    btn.addEventListener('click', function () { copy(btn.getAttribute('data-copy-title'), btn); });
  });
})();
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def load_posts() -> list[dict]:
    posts = []
    for meta_path in sorted(REPO_DIR.glob("posts/*/meta.json"), reverse=True):
        folder = meta_path.parent
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        pid = meta.get("id") or folder.name
        post_txt_path = folder / meta.get("post_txt", "post.txt")
        post_text = post_txt_path.read_text(encoding="utf-8")
        # 해시태그: 마지막 줄에서 #토큰만 추출
        hashtags = []
        for line in reversed(post_text.strip().splitlines()):
            toks = [t for t in line.split() if t.startswith("#")]
            if toks:
                hashtags = toks
                break
        titles = meta.get("titles") or []
        primary = titles[0]["text"] if titles else (meta.get("title") or pid)
        posts.append({
            "id": pid,
            "date": meta.get("date", ""),
            "slot": meta.get("slot", ""),
            "title": primary,
            "titles": titles,
            "product": meta.get("product", ""),
            "search_keyword": meta.get("search_keyword", ""),
            "status": meta.get("status", "ready"),
            "path": f"posts/{folder.name}/",
            "page": f"posts/{folder.name}/index.html",
            "post_txt": f"posts/{folder.name}/post.txt",
            "meta": f"posts/{folder.name}/meta.json",
            "images": [f"posts/{folder.name}/{name}" for name in meta.get("images", [])],
            "image_names": meta.get("images", []),
            "hashtags": hashtags,
            "hashtag_count": len(hashtags),
            "text": post_text,
        })
    posts.sort(key=lambda p: p["id"], reverse=True)
    return posts


def render_post_page(p: dict) -> str:
    pid = esc(p["id"])
    date = esc(p["date"])
    slot = esc(p["slot"])
    status = esc(p["status"])
    folder = p["path"]
    raw_folder = RAW_BASE + folder

    title_items = []
    for t in p["titles"]:
        typ, txt = esc(t.get("type", "")), esc(t.get("text", ""))
        title_items.append(
            f'    <li><span class="tag">{typ}</span><span class="t">{txt}</span>'
            f'<button type="button" class="copy" data-copy-title="{txt}">복사</button></li>'
        )
    titles_html = "\n".join(title_items)

    tags_html = "\n".join(f'      <span>{esc(h)}</span>' for h in p["hashtags"])
    hashtag_text = esc(" ".join(p["hashtags"]))

    figs = []
    for name in p["image_names"]:
        n = esc(name)
        figs.append(
            f'      <figure>\n'
            f'        <a href="{n}" target="_blank" rel="noopener"><img src="{n}" alt="{esc(p["product"])} {n}" loading="lazy"></a>\n'
            f'        <figcaption><span>{n}</span><span>'
            f'<a href="{n}" download="{n}">다운로드</a> · '
            f'<a href="{raw_folder}{n}" target="_blank" rel="noopener">raw</a>'
            f'</span></figcaption>\n'
            f'      </figure>'
        )
    gallery_html = "\n".join(figs)

    image_links = "\n".join(
        f'    <li><a href="{raw_folder}{esc(n)}" target="_blank" rel="noopener">{esc(n)}</a> '
        f'<span class="small">({BASE_URL}{folder}{esc(n)})</span></li>'
        for n in p["image_names"]
    )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{date} · {slot}회차 · {esc(p["product"])} — {SITE_TITLE}</title>
<style>{BASE_CSS}</style>
</head>
<body>
<div class="wrap">
<header class="top">
  <p class="crumb"><a href="../../index.html">← 전체 글 목록</a></p>
  <span class="badge">{date} · {slot}회차 · {status}</span>
  <h1 style="font-size:20px;margin:8px 0 4px;">{esc(p["product"])}</h1>
</header>

<section class="card" id="summary">
  <h2>이 글 정보</h2>
  <ul class="kv">
    <li><b>글 ID</b> {pid}</li>
    <li><b>날짜</b> {date} ({slot}회차)</li>
    <li><b>제품명</b> {esc(p["product"])}</li>
    <li><b>검색어</b> {esc(p["search_keyword"])}</li>
    <li><b>상태</b> {status}</li>
    <li><b>해시태그</b> {p["hashtag_count"]}개</li>
    <li><b>원본 주소</b> <a href="{BASE_URL}{folder}">{BASE_URL}{folder}</a></li>
  </ul>
</section>

<section class="card" id="titles">
  <h2>제목 후보 3안</h2>
  <p class="muted" style="margin:0 0 6px;">하나 골라 복사해서 쓰세요.</p>
  <ol class="titles">
{titles_html}
  </ol>
</section>

<section class="card" id="post">
  <h2>원고 전문 (post.txt)</h2>
  <p class="muted" style="margin:0;">맨 위 첫 줄은 제목 후보 중 하나이고, 본문 전체가 그대로 들어 있어요. <code>[사진 N]</code> 자리에 아래 이미지를 넣으면 됩니다.</p>
  <button type="button" class="copy big" data-copy="copy-post">원고 전체 복사 (post.txt)</button>
  <pre class="post" id="post-text">{esc(p["text"])}</pre>
  <ul class="links">
    <li><a href="post.txt" target="_blank" rel="noopener">post.txt 열기</a></li>
    <li><a href="{raw_folder}post.txt" target="_blank" rel="noopener">post.txt raw</a></li>
    <li><a href="meta.json" target="_blank" rel="noopener">meta.json</a></li>
    <li><a href="titles.txt" target="_blank" rel="noopener">titles.txt</a></li>
  </ul>
</section>

<section class="card" id="hashtags">
  <h2>해시태그 ({p["hashtag_count"]}개)</h2>
  <pre id="hashtag-text" style="display:none;">{hashtag_text}</pre>
  <div class="tags">
{tags_html}
  </div>
  <button type="button" class="copy big" data-copy="copy-tags">해시태그 전체 복사</button>
</section>

<section class="card" id="images">
  <h2>이미지 {len(p["image_names"])}장</h2>
  <p class="muted" style="margin:0 0 8px;">탭하면 원본 크기로 열리고, <b>다운로드</b>를 누르면 파일로 저장돼요.</p>
  <div class="gallery">
{gallery_html}
  </div>
  <h3>직접 링크 (raw.githubusercontent.com)</h3>
  <ul class="links" style="flex-direction:column;align-items:flex-start;gap:4px;">
{image_links}
  </ul>
</section>

<footer>
  {SITE_TITLE} · <a href="../../posts.json">posts.json</a> · 공개 페이지(개인정보 없음)
</footer>
</div>
<script>{COPY_SCRIPT}</script>
</body>
</html>
"""


def render_root(posts: list[dict]) -> str:
    latest = posts[0] if posts else None

    hero = ""
    if latest:
        titles_html = "\n".join(
            f'      <li><span class="tag">{esc(t.get("type", ""))}</span><span class="t">{esc(t.get("text", ""))}</span></li>'
            for t in latest["titles"]
        )
        raw_folder = RAW_BASE + latest["path"]
        base_folder = BASE_URL + latest["path"]
        img_items = "\n".join(
            f'      <li><a href="{base_folder}{esc(n)}" target="_blank" rel="noopener"><img src="{base_folder}{esc(n)}" alt="{esc(n)}" loading="lazy" style="width:100%;max-width:220px;height:auto;border-radius:8px;border:1px solid #e6e8e4;display:block;"></a>'
            f'<div class="small" style="margin-top:4px;"><b>{esc(n)}</b> · '
            f'<a href="{base_folder}{esc(n)}" download="{esc(n)}">다운로드</a> · '
            f'<a href="{raw_folder}{esc(n)}" target="_blank" rel="noopener">raw</a></div></li>'
            for n in latest["image_names"]
        )
        tags_html = "\n".join(f'      <span>{esc(h)}</span>' for h in latest["hashtags"])
        hero = f"""
<section class="card hero" id="latest">
  <p class="muted" style="margin:0 0 4px;"><b>가장 최신 글</b> · {latest["date"]} · {latest["slot"]}회차 · {esc(latest["status"])}</p>
  <h2 style="font-size:19px;margin:0 0 8px;">{esc(latest["title"])}</h2>
  <ul class="kv">
    <li><b>글 ID</b> {esc(latest["id"])}</li>
    <li><b>제품명</b> {esc(latest["product"])}</li>
    <li><b>쇼핑 커넥트 검색어</b> <strong>{esc(latest["search_keyword"])}</strong></li>
    <li><b>글 페이지</b> <a href="{base_folder}">{base_folder}</a></li>
    <li><b>원고 파일</b> <a href="{base_folder}post.txt">{base_folder}post.txt</a></li>
    <li><b>메타 파일</b> <a href="{base_folder}meta.json">{base_folder}meta.json</a></li>
    <li><b>이미지 폴더</b> <a href="{base_folder}">{base_folder}</a> (01.jpg ~ 06.jpg)</li>
  </ul>

  <h3>제목 후보 3안</h3>
  <ol class="titles">
{titles_html}
  </ol>

  <h3>이미지 {len(latest["image_names"])}장</h3>
  <ul class="gallery" style="list-style:none;margin:0;padding:0;">
{img_items}
  </ul>
  <ul class="links">
    <li><a href="{base_folder}">글 페이지에서 이미지 6장 보기</a></li>
  </ul>

  <h3>해시태그 ({latest["hashtag_count"]}개)</h3>
  <div class="tags">
{tags_html}
  </div>

  <h3>원고 전문 (post.txt)</h3>
  <pre class="post" id="latest-post-text">{esc(latest["text"])}</pre>
  <ul class="links">
    <li><a href="{base_folder}post.txt">post.txt 열기</a></li>
    <li><a href="{raw_folder}post.txt">post.txt raw</a></li>
  </ul>
</section>
"""

    list_items = []
    for p in posts:
        base_folder = BASE_URL + p["path"]
        thumbs = " ".join(
            f'<a href="{base_folder}{esc(n)}" target="_blank" rel="noopener">{esc(n)}</a>'
            for n in p["image_names"]
        )
        list_items.append(
            f'    <li><a class="title" href="{base_folder}">{esc(p["title"])}</a>'
            f'<div class="small">{esc(p["date"])} · {esc(p["slot"])}회차 · {esc(p["product"])} · {esc(p["status"])}</div>'
            f'<div class="small">{esc(p["id"])} · <a href="{base_folder}post.txt">post.txt</a> · '
            f'<a href="{base_folder}meta.json">meta.json</a> · {thumbs}</div></li>'
        )
    list_html = "\n".join(list_items) if list_items else '    <li class="muted">아직 올라온 글이 없습니다.</li>'

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SITE_TITLE} — {SITE_SUBTITLE}</title>
<style>{BASE_CSS}</style>
</head>
<body>
<div class="wrap">
<header class="top">
  <span class="badge">공개 창고 · {len(posts)}편</span>
  <h1>{SITE_TITLE}</h1>
  <p>{SITE_SUBTITLE}</p>
</header>

<section class="card">
  <h2>이 창고 쓰는 법</h2>
  <p class="muted" style="margin:0 0 6px;">토코가 매 회차 <code>posts/YYYY-MM-DD-HH/</code> 폴더에 원고(<code>post.txt</code>), 제목 후보 3안(<code>meta.json</code>·<code>titles.txt</code>), 이미지 6장(<code>01.jpg</code>~<code>06.jpg</code>), 글 페이지(<code>index.html</code>)를 올려요. <b>최신 글이 맨 위</b>에 있어요.</p>
  <ul class="links">
    <li><a href="{BASE_URL}posts.json">posts.json</a></li>
    <li><a href="{RAW_BASE}posts.json">posts.json raw</a></li>
    <li><a href="README.md">README</a></li>
  </ul>
</section>
{hero}
<section class="card" id="all">
  <h2>전체 글 목록 (최신순)</h2>
  <ul class="list">
{list_html}
  </ul>
</section>

<footer>
  {SITE_TITLE} · by_asome(살림·육아 꿀템 연구소) 원고·이미지 공용 창고 · 개인정보 없음
</footer>
</div>
</body>
</html>
"""


def main() -> None:
    posts = load_posts()

    # posts.json
    out = {
        "repo": f"{OWNER}/{REPO}",
        "base_url": BASE_URL,
        "raw_base": RAW_BASE,
        "updated_at": datetime.now(ZoneInfo("Asia/Seoul")).isoformat(timespec="seconds"),
        "count": len(posts),
        "latest": posts[0]["id"] if posts else None,
        "posts": [
            {
                "id": p["id"],
                "date": p["date"],
                "slot": p["slot"],
                "title": p["title"],
                "titles": p["titles"],
                "product": p["product"],
                "search_keyword": p["search_keyword"],
                "status": p["status"],
                "path": p["path"],
                "page": p["page"],
                "post_txt": p["post_txt"],
                "meta": p["meta"],
                "images": p["images"],
                "hashtag_count": p["hashtag_count"],
            }
            for p in posts
        ],
    }
    (REPO_DIR / "posts.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (REPO_DIR / "index.html").write_text(render_root(posts), encoding="utf-8")
    for p in posts:
        (REPO_DIR / p["path"] / "index.html").write_text(render_post_page(p), encoding="utf-8")
    print(f"built {len(posts)} post(s); latest={out['latest']}")


if __name__ == "__main__":
    main()
