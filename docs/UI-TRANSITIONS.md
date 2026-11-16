# 界面过渡动画

本功能已随 v0.34.23 发布并按用户授权刷入设备；保留原版图标和商店物品。共用 LVGL 实现见 `main/ui_transition.c`，无需新图片、帧缓冲或动画定时器。

## 表现

- APP：64px 卡片逐个上滑18px并淡入；单格300ms，每格间隔28ms，延迟最长196ms。
- 菜单、列表、详情、设置：标题轻滑6px，内容按纵向层次入场；同页面数据更新保持稳定。
- 分页：内容沿当前左右方向轻移18px并淡入；方向按钮与底部操作保持位置，边缘卡片按圆屏168px按钮安全半径缩短位移。
- 场景：13景回到庭院时前景入场；换景选择中的全宽缩略窗口独立滑入。赠礼和野生相遇球体轻滑12px。
- 钓鱼、医院、历练的专用静态子页同步接入；选择高亮不反复重播。战斗放球、捕捉、孵化和片头继续已有动画。
- Web：APP将实际共享静图裁成独立图标卡片演示错峰，其余界面280ms短淡入；点击区域固定，减少动态直接显示终态。

![APP逐格入场](screenshots/ui-entrance.gif)

![原生时序采样](screenshots/ui-entrance-timing.png)

## 生命周期

固定128项动画池，仅在页面构造时注册对象，帧内更新整数像素位移与透明度。删除对象时清除引用；快速切页先恢复旧对象终态，熄屏立即结束视觉动画。原有透明度和位移在结束后恢复，不改变游戏状态、奖励、RNG或存档。

## 验证

通过：

- `--transition-smoke` 及 ASan／UBSan：逐格透明度／位移、左右方向、重复打开与revision刷新、40次未完成切页、13景、熄屏、非255透明度恢复、对象提前删除、零帧读图和游戏状态保持。
- `--pagination-smoke`：APP、13景、8馆、背包、仓库、宠物图鉴、收藏、历练及钓鱼子页，含边界热点、双向往返、库存缩页和圆屏安全。
- `--menu-smoke`、`--warehouse-smoke`、`--item-smoke`、`--hospital-smoke`、`--training-smoke`。
- `sh tools/test.sh`、`python3 tools/validate_assets.py`、`node tests/test_ui_transitions.mjs`、`node tests/test_menu_preview.mjs`、两份JS语法检查。
- ESP-IDF 5.5.3真实交叉编译；应用1430864字节，分区余142000字节。资源图像保持，版本仍0.34.22。没有更新正式dist包或刷设备。

已确认存在于任务前基线的原生断言：`--fishing-smoke` 在旧选宠点击(141,122)未选到预期第7项；`--settings-smoke` 在末尾累计读图断言失败，其电量动画专项通过。使用修改前的UI和preview源码重新编译，分别同位置复现。未将这两项计作通过。

Tabbit返回 `BROWSER_RUNTIME_UNAVAILABLE`，因此没有声明真实浏览器桌面／390px验收；Web动画生命周期由自动测试覆盖。电脑渲染和交叉编译不代表实体屏幕帧率、触控或功耗验收。

## 重建

先运行 `cmake --build preview/build -j 8`，再运行 `python3 tools/capture_ui_transitions.py` 可重导24帧动图与时序图。编译和运行记录在 `build/ui-transitions`。

## v0.34.23 发布与设备

- 按用户要求撤回图标／商店物品重绘后，发布并刷入原版美术＋共享过渡动画。APP逐格上滑淡入、菜单分层入场、方向翻页与场景／面板过渡保留；应用和PPASSET3同版0.34.23，16083图载荷与22逐字节一致，存档v17保持。
- ESP-IDF5.5.3真实编译及应用校验、逐资源回读／分区／NVS／SHA256／ZIP、原生动画与Web动画／菜单、ESP资源加载分支验证通过；应用1430864字节，分区余142000字节。保留已验证22原包，dist仅23／22；沿用已记录SDK依赖恢复配置，不称为干净SDK构建。
- 设备44:bd:8d:78:13:e8完整16MiB备份与设备摘要一致，目录backup/2026-11-16_15-54-47_v03423-flash。只写0x10000应用和0x190000资源；写后全片摘要、应用逐字节回读及资源版本通过，首启前NVS／PHY与原引导／分区表保持。两次启动正常：Loaded v17 warehouse: 66 pets；Save ready: v17 pets=5 coins=69 total_steps=20099。
- USB校时／RTC写后校验和无TIME重启恢复通过，重启时差约0.867秒；IMU ready，观察期I2C／LCD错误0，保留既有GPIO ISR提示。串口已释放、原USB校时守护恢复。未作实体屏幕目视／触控或实测帧率验收；证据build/ui-transitions-v03423-device-flash-checks.json。首轮额外引导镜像同一性断言在写入前停止；核实设备一直保留原引导后按原分区策略继续，并通过最终保持校验。
