# rpi 扩展在 rpi-web 内的 UI 校对

rpi 官方扩展在 rpi-web 里带有专属 UI 的清单（9 条，含宿主自身），以及逐张截图的校对意见。

**在线页面**：<https://davidhinton-xcpc.github.io/rpi-web-extension-ui-review/>

## 内容

- `index.html` — 发布用静态页：扩展表格 + 5 张截图，点击任意截图可放大查看（滚轮/双击缩放、拖拽平移、← → 切换、Esc 关闭）。
- `index.md` — 同一内容的 Markdown 版，可直接在编辑器里阅读。
- `img/1.png` ~ `img/5.png` — 截图，按拍摄时间从新到旧排列。

截图校对的是 rpi-web 0.1.117-preview，表格中的已装版本号为 0.1.114（来自当时的安装记录）。

## 重新生成

```sh
python3 build.py <final.md> .   # 需要 markdown-it-py
```

`build.py` 把「## N + ![](n.png) + 一句意见」的小节按出现顺序重新编号（编号断档也没关系），再渲染成带灯箱的 HTML。

## 发布

GitHub Pages，来源为 `main` 分支根目录（含 `.nojekyll`）。
