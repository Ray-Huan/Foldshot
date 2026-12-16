# Foldshot · 长截图折叠

把一张长图里相隔几屏的内容放到一起。每一处删减都用省略线标明，线上写着折掉的原图高度。

[下载单文件版](https://github.com/Ray-Huan/Foldshot/releases/latest/download/foldshot.html) · [查看源码](index.html)

![时刻表折叠前后对照。保留首末两站，折掉中间 576 像素，图片从 1030 像素缩短到 499 像素。](docs/preview.png)

## 试一次

下载后用浏览器打开，点「试试时刻表」。点「撤销」恢复全部车站，再从第二站拖到倒数第二站。右侧会实时显示起点、终点和对应时间。

换成自己的截图时，可以直接粘贴、拖入或选择 PNG、JPEG、WebP 文件。按住拖到原图上下边缘可以跨屏选择，触屏滚动可用右边的刻度条。重复框选会合并相邻或重叠的区间。

- 点选区下方的标签，单独还原一段。拖动中按 Esc 可取消。
- 用 Ctrl / ⌘ + Z 撤销，加 Shift 重做。
- 点「导出 PNG」保存原宽图片。导出内容来自右侧预览，不包含左侧的橙色选区。

## 使用边界

图片仅在当前页面内处理，无外部脚本、网络请求或本地存档。刷新会丢失编辑记录。折叠作用于整行，无法仅遮盖一行中的某几个字。分享前请检查预览中仍然可见的个人信息。

单边最多 32,767 像素，总计最多 2,400 万像素。可用尺寸还受浏览器和设备内存限制。选区需要高于省略线，并至少保留一行原图。动画图片按静态图处理。

## Run offline

Open `index.html` directly in a modern browser. Paste a screenshot, drag vertically over the rows to remove, then export a full-width PNG. The divider shows how many pixels were omitted. The interface is in Simplified Chinese.

## 浏览器测试

应用本身无需安装依赖。运行回归测试需要 Python、Pillow 和 Playwright。

```sh
python -m pip install pillow playwright
python -m playwright install chromium firefox webkit
python tests/browser.py
```

测试将导出的 PNG 解码，逐像素比对保留区域，并检查跨屏拖选、撤销重做、损坏文件和窄屏布局。
