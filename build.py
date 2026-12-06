#!/usr/bin/env python3
"""Build the static review page from the finalized Markdown.

Input : the Draftmux draft body (already saved to /tmp/dm-draft-done.body.md),
        whose section headings are 1, 2, 4, 5, 6 (image 3 was removed).
Output: index.md (sections renumbered 1..5) and index.html (lightbox).
"""
import re
import sys
from pathlib import Path

from markdown_it import MarkdownIt

SRC = Path(sys.argv[1])          # finalized markdown (from Draftmux)
OUT = Path(sys.argv[2])          # site directory (contains img/1.png ...)
TITLE = "rpi扩展在rpi-web内的ui校对"

text = SRC.read_text(encoding="utf-8").replace("\r\n", "\n")

# ---- 1. split into table / sections / closing, renumber in order -----------
first_h2 = re.search(r"^## ", text, flags=re.M)
if not first_h2:
    sys.exit("no '## N' sections found")
head = text[: first_h2.start()].rstrip("\n")          # title + extension table
rest = text[first_h2.start() :]

closing = ""
m = re.search(r"\n总而言之", rest)
if m:
    closing = rest[m.start() :].strip()
    rest = rest[: m.start()]

chunks = [c.strip("\n") for c in re.split(r"(?m)^## ", rest) if c.strip()]
old_numbers = [c.partition("\n")[0].strip() for c in chunks]
print("old section numbers:", old_numbers)
mapping = {old: str(new) for new, old in enumerate(old_numbers, start=1)}
print("renumber map:", mapping)

sections = []
for chunk in chunks:
    num, _, body = chunk.partition("\n")
    num = num.strip()
    body = body.strip("\n")
    img = re.search(r"!\[[^\]]*\]\((?:img/)?(\d+)\.png\)", body)
    note = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", body).strip()
    if not img:
        sys.exit(f"section {num} has no image")
    if img.group(1) != num:
        sys.exit(f"section {num} references image {img.group(1)}; refusing to guess")
    new = mapping[num]
    sections.append(f"## {new}\n![截图 {new}](img/{new}.png)\n{note}\n")

new_text = head + "\n\n" + "\n".join(sections)
if closing:
    new_text += "\n" + closing + "\n"

# ---- 3. render ----------------------------------------------------------
# markdown-it parses "![..](..)\nnote" as one paragraph with an inline image,
# so insert a blank line after each image line first: image alone in a <p>,
# the note in its own <p>.
render_src = re.sub(r"^(!\[[^\]]*\]\([^)]+\))\n(?=\S)", r"\1\n\n", new_text, flags=re.M)
md = MarkdownIt("commonmark", {"html": False}).enable("table")
body = md.render(render_src)

# Each screenshot paragraph becomes a figure; the link opens the full-size
# file (and the lightbox takes over the click).
body, n = re.subn(
    r"<p>(<img [^>]*?src=\"([^\"]+)\"[^>]*>)</p>",
    lambda m: (
        '<figure class="shot">'
        f'<a class="shot-link" href="{m.group(2)}" target="_blank" rel="noopener">'
        f"{m.group(1)}"
        "</a>"
        "<figcaption>点击查看大图</figcaption>"
        "</figure>"
    ),
    body,
)
print("figures wrapped:", n)
if n != len(sections):
    sys.exit(f"expected {len(sections)} figures, wrapped {n}")

# The paragraph right after a figure is its remark; highlight it.
body = re.sub(
    r"(</figure>)\s*(<p>.*?</p>)",
    r'\1\n<div class="remark">\2</div>',
    body,
    flags=re.S,
)

# ---- 4. assemble ---------------------------------------------------------
style = """
:root { color-scheme: light; --fg: #1f2328; --muted: #59636e; --line: #d1d9e0;
  --bg: #ffffff; --soft: #f6f8fa; --accent: #0969da; --mark: #fff8c5; }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--bg); color: var(--fg);
  font: 16px/1.65 -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
  "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif; }
main { max-width: 1120px; margin: 0 auto; padding: 40px 24px 96px; }
h1 { font-size: 1.9rem; line-height: 1.3; margin: 0 0 28px; letter-spacing: .01em; }
h2 { font-size: 1.25rem; margin: 56px 0 16px; padding-left: 12px;
  border-left: 4px solid var(--accent); line-height: 1.3; }
table { border-collapse: collapse; width: 100%; font-size: 14.5px;
  display: block; overflow-x: auto; }
th, td { border: 1px solid var(--line); padding: 8px 12px; text-align: left;
  vertical-align: top; }
th { background: var(--soft); font-weight: 600; white-space: nowrap; }
tbody tr:nth-child(2n) { background: #fbfcfd; }
code { font: 13.5px/1.5 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  background: var(--soft); border: 1px solid var(--line); border-radius: 5px;
  padding: 1px 5px; }
figure.shot { margin: 0; }
.shot-link { display: block; cursor: zoom-in; }
.shot-link img, .lb img { display: block; max-width: 100%; height: auto; }
.shot-link img { border: 1px solid var(--line); border-radius: 8px;
  box-shadow: 0 1px 2px rgba(31,35,40,.06); transition: box-shadow .15s ease; }
.shot-link:hover img, .shot-link:focus-visible img { box-shadow: 0 0 0 3px #0969da40; }
figcaption { font-size: 13px; color: var(--muted); margin: 8px 2px 0; }
.remark { background: var(--mark); border-left: 3px solid #d4a72c;
  padding: 12px 16px; margin: 14px 0 0; border-radius: 0 8px 8px 0; }
.remark p { margin: 0; }
footer p { color: var(--muted); font-size: 14px; margin: 64px 0 0;
  border-top: 1px solid var(--line); padding-top: 18px; }

/* lightbox */
.lb { position: fixed; inset: 0; z-index: 1000; display: none; align-items: center;
  justify-content: center; background: rgba(0,0,0,.86); padding: 24px;
  cursor: zoom-out; }
.lb.open { display: flex; }
.lb img { max-width: 100%; max-height: 100%; width: auto; height: auto;
  object-fit: contain; background: #fff; border-radius: 4px;
  box-shadow: 0 8px 40px rgba(0,0,0,.5); transform-origin: center center;
  transition: transform .12s ease-out; cursor: grab; touch-action: none; }
.lb img.dragging { cursor: grabbing; transition: none; }
.lb-bar { position: fixed; left: 0; right: 0; bottom: 0; display: flex; gap: 18px;
  align-items: center; justify-content: center; padding: 14px;
  color: #e6edf3; font: 14px/1.4 inherit; background: linear-gradient(transparent, rgba(0,0,0,.75)); }
.lb-bar a { color: #e6edf3; }
.lb-btn { position: fixed; top: 16px; width: 44px; height: 44px; border: 0;
  border-radius: 8px; background: rgba(255,255,255,.12); color: #fff;
  font-size: 26px; line-height: 44px; text-align: center; cursor: pointer; }
.lb-btn:hover { background: rgba(255,255,255,.22); }
.lb-close { right: 16px; }
.lb-prev { left: 16px; top: 50%; margin-top: -22px; }
.lb-next { right: 72px; top: 50%; margin-top: -22px; }
@media (max-width: 640px) {
  main { padding: 24px 14px 72px; }
  h1 { font-size: 1.45rem; }
  h2 { margin-top: 40px; }
  .lb-prev { left: 8px; } .lb-next { right: 8px; }
}
""".replace('font: 14px/1.4 inherit;', 'font-family: inherit; font-size: 14px; line-height: 1.4;')

script = """
(function () {
  var lb = document.getElementById('lb');
  var img = lb.querySelector('img');
  var cap = document.getElementById('lb-caption');
  var counter = document.getElementById('lb-counter');
  var orig = document.getElementById('lb-original');
  var links = Array.prototype.slice.call(document.querySelectorAll('.shot-link'));
  var current = 0;

  function show(i) {
    current = (i + links.length) % links.length;
    var src = links[current].getAttribute('href');
    img.classList.remove('dragging');
    img.style.transform = '';
    scale = 1; dx = 0; dy = 0;
    img.src = src;
    img.alt = links[current].querySelector('img').alt || '';
    orig.href = src;
    var n = document.querySelectorAll('figure.shot').length;
    var fig = document.querySelectorAll('figure.shot')[current];
    var h2 = fig && fig.previousElementSibling;
    var label = h2 && /^h2$/i.test(h2.tagName) ? '第 ' + h2.textContent.trim() + ' 张' : '';
    cap.textContent = label;
    counter.textContent = (current + 1) + ' / ' + links.length;
    // focus the close button so Escape / Tab stay inside the dialog
    document.getElementById('lb-close').focus();
  }
  function open(i) {
    show(i);
    lb.classList.add('open');
    document.documentElement.style.overflow = 'hidden';
    document.body.style.overflow = 'hidden';
  }
  function close() {
    lb.classList.remove('open');
    img.src = '';
    document.documentElement.style.overflow = '';
    document.body.style.overflow = '';
    if (lastTrigger) { lastTrigger.focus(); lastTrigger = null; }
  }
  var lastTrigger = null;

  links.forEach(function (a, i) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      lastTrigger = a;
      open(i);
    });
  });
  document.getElementById('lb-close').addEventListener('click', close);
  document.getElementById('lb-prev').addEventListener('click', function (e) { e.stopPropagation(); show(current - 1); });
  document.getElementById('lb-next').addEventListener('click', function (e) { e.stopPropagation(); show(current + 1); });
  lb.addEventListener('click', function (e) { if (e.target === lb || e.target === img) close(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') { close(); }
    else if (e.key === 'ArrowLeft') { show(current - 1); }
    else if (e.key === 'ArrowRight') { show(current + 1); }
  });

  // wheel zoom + drag pan on the enlarged image
  var scale = 1, dx = 0, dy = 0;
  function apply() {
    img.style.transform = 'translate(' + dx + 'px,' + dy + 'px) scale(' + scale + ')';
  }
  img.addEventListener('wheel', function (e) {
    e.preventDefault();
    var k = e.deltaY < 0 ? 1.2 : 1 / 1.2;
    scale = Math.min(8, Math.max(1, scale * k));
    if (scale === 1) { dx = 0; dy = 0; }
    apply();
  }, { passive: false });
  img.addEventListener('dblclick', function () {
    scale = scale > 1 ? 1 : 2.5; dx = 0; dy = 0; apply();
  });
  var drag = null;
  img.addEventListener('pointerdown', function (e) {
    drag = { x: e.clientX - dx, y: e.clientY - dy, moved: false };
    img.classList.add('dragging');
    img.setPointerCapture(e.pointerId);
  });
  img.addEventListener('pointermove', function (e) {
    if (!drag) return;
    if (Math.abs(e.clientX - drag.x - dx) > 3 || Math.abs(e.clientY - drag.y - dy) > 3) drag.moved = true;
    dx = e.clientX - drag.x; dy = e.clientY - drag.y; apply();
  });
  img.addEventListener('pointerup', function (e) {
    img.classList.remove('dragging');
    var wasDrag = drag && drag.moved;
    drag = null;
    if (wasDrag) { suppressClick = true; setTimeout(function () { suppressClick = false; }, 0); }
  });
  var suppressClick = false;
  img.addEventListener('click', function (e) {
    if (suppressClick) { e.stopPropagation(); e.preventDefault(); }
  });
})();
"""

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230969da'/%3E%3Crect x='7' y='9' width='18' height='14' rx='2' fill='none' stroke='white' stroke-width='2.2'/%3E%3Ccircle cx='13' cy='14.5' r='1.9' fill='white'/%3E%3Cpath d='M9 21l4.6-4.6 3 3L20 16l3.6 3.6' fill='none' stroke='white' stroke-width='2' stroke-linejoin='round'/%3E%3C/svg%3E">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="rpi 扩展在 rpi-web 内的 UI 校对记录：有专属 UI 的扩展清单与逐张截图的校对意见。">
<style>{style}</style>
</head>
<body>
<main>
{body}
<footer><p>截图按拍摄时间从新到旧排列。点击任意截图可放大查看，支持滚轮缩放与拖拽。</p></footer>
</main>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="截图大图查看">
  <img alt="">
  <button class="lb-btn lb-close" id="lb-close" type="button" aria-label="关闭（Esc）">&times;</button>
  <button class="lb-btn lb-prev" id="lb-prev" type="button" aria-label="上一张（←）">&#8249;</button>
  <button class="lb-btn lb-next" id="lb-next" type="button" aria-label="下一张（→）">&#8250;</button>
  <div class="lb-bar"><span id="lb-caption"></span><span id="lb-counter"></span><a id="lb-original" href="#" target="_blank" rel="noopener">在新标签页打开原图</a></div>
</div>

<script>{script}</script>
</body>
</html>
"""

(OUT / "index.md").write_text(new_text.lstrip("\n"), encoding="utf-8")
(OUT / "index.html").write_text(html, encoding="utf-8")
print("wrote", OUT / "index.md", "and", OUT / "index.html")
print("---- index.md ----")
print(new_text)
