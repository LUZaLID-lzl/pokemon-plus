# Pokémon Plus · 雪落时，一起出发

基于当前源码 v0.34.21 的冰雪主题圆形设备宣传片。1080×1920 竖屏、24fps、46秒，H.264／AAC，包含原创冬日铃音与钢琴配乐。九段镜头共1152张三维渲染帧，以八次0.25秒交叉淡化合成1104帧成片。

| 开始时间 | 内容 |
|---|---|
| 0:00.00 | 雪林环境中的圆形设备，屏幕为雪落小镇 |
| 0:02.75 | 商店购买树果、抽奖反馈 |
| 0:08.50 | 雪落小镇内使用树果、伙伴靠近与回应 |
| 0:14.25 | 放置宠物蛋、摇动启动计时 |
| 0:20.00 | 从庭院菜单翻页，实际切换至雪落小镇 |
| 0:25.75 | 霜雪山径三宠历练、实际遭遇战 |
| 0:31.50 | 抛竿、咬钩、收杆与实际鱼获 |
| 0:37.25 | 华蓝道馆外景与实际编队对战 |
| 0:43.00 | 返回雪落小镇的伙伴日常，镜头拉远收尾 |

## 画面来源与边界

设备参照 `assets/reference/courtyard-watch-20261022.png`，使用香槟银圆框、黑色内圈、深色侧壁和侧键，没有添加表带。外观是视觉近似，非机械CAD；设备、雪林、积雪、松树、杯子、灯与镜头均为三维渲染，非实拍。每镜包含900枚独立运动的三维雪粒，利用景深表现远近层次。

屏幕为当前共享LVGL的实际360px帧序列。雪落小镇使用原生场景5及既有雪景特效，历练使用原生霜雪山径（历练4）。钓鱼和华蓝道馆保留真实游戏内场景，不将冬季环境合成到这些UI里面。

`preview/showcase_snow.h` 只由雪景捕获工具编进独立的宿主机程序。工具将当前 `preview/preview.c` 的录制头引用替换到 `build/snow-v03421/host-source` 中的临时副本，再链接当前核心、共享UI与既有LVGL库。正常预览入口和固件源码无需修改；不读写设备或用户存档。各章为独立演示数据，并非连续存档。时钟固定10:08。

购买、使用物品、场景翻页、抛竿和收杆使用现有指针事件；摇动调用既有核心入口。历练与钓鱼压缩部分等待，道馆外景与实战剪接。原始帧索引、像素哈希、交互断言和录制日志保存在 `build/snow-v03421`；场景切换片段尾部确认 scene=5，历练确认进入实际战斗，钓鱼确认实际获得鱼获。

配乐、轻风与反馈铃音均本地合成，无外部音乐采样。项目未新增生成式图片、未更改正式资源包或发布版本、未刷设备。

## 文件

- `pokemon-plus-snow-1080x1920.mp4`：成片。
- `poster.jpg`：封面；`storyboard.jpg`：九镜分镜总览。
- `cover-winter-3x4.{png,jpg}`：1440×1920独立主封面；`cover-winter-9x16.{png,jpg}`：1080×1920视频封面。标题“把伙伴，带进冬天。”；使用64采样重新渲染的近景、实际雪落小镇画面及独立排版，播放器采用9:16版。
- `cover-verification.json`：独立封面的规格与校验记录。
- `encoded-contact.jpg`：实际编码视频解码抽帧，供验收。
- `verification.json`：规格、章节、摘要、源文件摘要与QA结果。
- `index.html`：支持章节跳转的本地播放器。

## 重建

1. 准备项目正常宿主机预览构建及LVGL库：`cmake -S preview -B preview/build`，`cmake --build preview/build -j8`。
2. `python3 tools/capture_snow_showcase.py` 编译隔离录制程序并录入实际游戏片段。已有素材可直接复用。
3. Blender4.5运行 `tools/render_snow_showcase.py -- --shot N --preview` 先预览；N为0–8。
4. `python3 tools/render_snow_film.py --blender /absolute/path/to/Blender` 渲染全部镜头；中断后使用 `--resume`。帧输出在 `build/snow-v03421/render-*`。
5. `python3 tools/finish_snow_showcase.py` 生成字幕、原创配乐和成片；仅调整文案／音乐可复用全部三维帧。
6. `python3 tools/check_snow_showcase.py` 完整解码、抽帧、音频与源文件保持检查，再目视抽帧总览。
7. 独立封面：在上述capture／care镜头渲染完成后，用Blender后台运行`tools/render_snow_cover.py`，再运行`python3 tools/compose_snow_cover.py`导出两种比例的PNG／JPG。
