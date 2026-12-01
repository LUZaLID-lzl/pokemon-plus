# Pokémon Plus

把宝可梦养在桌面上的圆屏电子宠物。

从妙蛙种子、小火龙、杰尼龟中选择第一位伙伴，看它在像素庭院里散步、吃东西、打招呼。带着它走走路，孵化新的伙伴，去旅行、钓鱼，慢慢收集图鉴，再一起挑战关都八大道馆。

这是一个基于 ESP32-S3 的个人兴趣项目，主打轻松陪伴和收集养成。日常游玩可离线进行，不需要注册账号，也不需要 SD 卡。

[固件发布页](https://github.com/LUZaLID-lzl/pokemon-plus/releases) · [获取源码](https://github.com/LUZaLID-lzl/pokemon-plus) · [反馈问题](https://github.com/LUZaLID-lzl/pokemon-plus/issues)

![Pokémon Plus 游戏界面：庭院、菜单与各项玩法](docs/screenshots/contact-sheet.png)

## 可以玩什么

- **照顾伙伴**：摸摸、喂食、洗澡、玩耍，关注它的饱腹、清洁、健康、心情和精力。伙伴也会自行探索、结伴散步，偶尔带来小礼物。
- **收集与进化**：已接入第一世代 151 种宝可梦形态。通过孵蛋、野外相遇和进化丰富图鉴，也可以选择让喜欢的伙伴保留当前形态。
- **布置日常风景**：13 个像素场景，随着图鉴收集逐步免费解锁。庭院、森林、雪地、海边各有不同的环境动效。
- **带着伙伴出门**：设备支持计步与摇晃互动，走路可以获得游戏奖励，也有机会遇见野生伙伴。
- **旅行与历练**：安排伙伴外出旅行，带回金币与藏品；或选择队伍参加历练，积累经验、提升等级。
- **道馆与神兽挑战**：选择三位伙伴接力挑战八大道馆，收集徽章；集齐后可继续挑战五只神兽。
- **休闲小游戏**：钓鱼、挖宝、每日塔罗，以及藏品、鱼类和成就收集，随时打开玩一会儿。

![像素场景与环境动效预览](docs/screenshots/scene-effects-refined.gif)

## 下载与版本

项目代码与固件会在这个仓库持续更新。打包好的固件、更新说明和刷机文件统一放在 [GitHub Releases](https://github.com/LUZaLID-lzl/pokemon-plus/releases)。

**最新固件：[v0.34.24 完整刷机包](https://github.com/LUZaLID-lzl/pokemon-plus/releases/download/v0.34.24/pokemon-plus-all-in-one.zip)** · [版本说明与对应源码](https://github.com/LUZaLID-lzl/pokemon-plus/releases/tag/v0.34.24)

想获取最新开发代码，可通过仓库页面的 **Code → Download ZIP** 下载，或使用下方的 Git 命令获取。

| 你想做什么 | 从哪里开始 |
| --- | --- |
| 在实体设备上玩 | 准备下方指定开发板，下载 `pokemon-plus-all-in-one.zip`，按包内说明刷入 |
| 先在电脑上看看 | 按下方步骤启动网页资源工坊或电脑模拟器 |
| 修改玩法或参与开发 | 获取源码，查看“开发与构建” |

当前工程版本为 **v0.34.24**。公开固件的版本、适配硬件与更新内容以对应 Release 说明为准；源码中的开发改动可能尚未打包发布。

## 需要准备什么

目前适配 **微雪 Waveshare ESP32-S3-Touch-LCD-1.85B**，使用 1.85 英寸、360 × 360 圆形触摸屏，配置为 **16MB Flash、8MB PSRAM**。

- 一块上述型号的开发板。
- 一根支持数据传输的 USB-C 线和一台电脑，用于首次刷机、校时。
- 如需脱离 USB 使用，可按开发板官方说明连接兼容电池。

固件包含游戏图片与动画，**无需额外购买或准备 SD 卡**。其他 ESP32 开发板、同尺寸屏幕或名称相近的型号不能直接套用本固件。

当前代码的电量计容量配置为 **500mAh**，接入电池时会尝试写入该容量配置。使用其他容量电池前，需要相应调整代码并重新构建。详细硬件说明见 [硬件文档](docs/HARDWARE.md)。

## 第一次使用

1. **刷入固件**：从 Releases 下载完整固件包，解压后先阅读包内 `README.txt`。首次安装可将合并文件 `pokemon-plus-all-in-one.bin` 写入地址 `0x0`。
2. **校准时间**：首次使用建议通过 USB 校时，方便每日奖励和离线进度正常结算，操作见下方说明。
3. **选择伙伴**：在妙蛙种子、小火龙和杰尼龟中选一只，开始你的像素庭院生活。
4. **照顾与探索**：轻点伙伴互动，长按查看状态；从商店购买用品，在背包中使用。打开「APP」菜单可以找到更多玩法。
5. **孵化新伙伴**：将背包里的宠物蛋放进场景，摇一摇启动孵化，通常需要 2–4 小时。

**升级保留存档：** 合并文件从 `0x0` 写入会清除原有存档和 Wi-Fi 配置。已有进度时，请先备份，并按包内说明使用分区文件和 `flash_args` 更新；应用与资源必须来自同一个版本的完整包。

<details>
<summary>使用命令行刷机</summary>

以下命令使用 esptool 4.x。在电脑终端安装工具后，进入解压后的固件目录，将 `YOUR_PORT` 替换成设备串口，例如 Windows 的 `COM3` 或 macOS 的 `/dev/cu.usbmodem...`。

```sh
python -m pip install "esptool>=4,<5"
```

首次安装或确认要清空旧进度时，刷入合并文件：

```sh
python -m esptool --chip esp32s3 --port YOUR_PORT write_flash 0x0 pokemon-plus-all-in-one.bin
```

已有进度时，按发布包说明使用分区文件更新，保留存档分区：

```sh
python -m esptool --chip esp32s3 --port YOUR_PORT write_flash "@flash_args"
```

无需另外执行整片擦除。若电脑使用 `python3` 命令，请将上面的 `python` 替换为 `python3`。已安装 esptool 5.x 时，命令中的 `write_flash` 改用 `write-flash`。

</details>

### 常用操作

| 操作 | 功能 |
| --- | --- |
| 轻点伙伴 | 摸摸互动，每只伙伴有每日奖励额度 |
| 长按伙伴约 1 秒 | 查看状态、等级与伙伴管理入口 |
| 轻点场景空地 | 呼唤附近符合条件的伙伴 |
| 点击「APP」 | 进入各项玩法与设置 |
| 短按 BOOT | 关闭或点亮屏幕背光 |
| 长按 BOOT | 场景内批量摸摸；其他页面返回庭院 |

### 如何校准时间

设备通过 USB 连接电脑，在源码目录运行：

```sh
python3 -m pip install pyserial
python3 tools/sync_time.py YOUR_PORT
```

将 `YOUR_PORT` 替换为实际串口，并先关闭占用该串口的监视器或刷机工具。设备也支持在构建时配置 Wi-Fi 后联网校时。界面时间使用北京时间；校时成功后会写入板载时钟，电池持续供电时可继续保时，完全掉电后需要重新校准。

## 没有硬件，也可以先看看

先下载并解压源码，或使用 Git：

```sh
git clone https://github.com/LUZaLID-lzl/pokemon-plus.git
cd pokemon-plus
```

### 网页资源工坊

安装 Python 3，在项目目录运行：

```sh
python3 tools/serve.py
```

然后在浏览器打开 [http://127.0.0.1:4173/web/](http://127.0.0.1:4173/web/)，可以查看伙伴动画、场景和玩法演示。这是运行在自己电脑上的预览，网页数据与实体设备存档独立。

### 电脑模拟器

模拟器与设备共用游戏核心和 LVGL 界面，适合体验操作流程。在 macOS 上需先安装 CMake、SDL2 和 Clang，然后运行：

```sh
sh tools/preview.sh --demo
```

使用鼠标点击或长按；`K` 模拟增加 100 步，`S` 模拟摇晃，空格推进一小时，`Esc` 返回庭院。也可使用窗口下方的快捷按钮。

**模拟器进度只保存在本次运行中，关闭进程后会重置。** 项目另有 Windows、Android 模拟器构建脚本，可参考 [模拟器说明](docs/SIMULATOR_APPS.md)；可下载的成品以 Releases 实际附件为准。

## 开发与构建

固件使用 **ESP-IDF 5.5.3 + LVGL 9.5.0**。安装并启用完整的 ESP-IDF 环境后，在项目根目录执行：

```sh
idf.py set-target esp32s3
sh tools/build_firmware.sh
```

构建脚本会编译固件、打包内置资源并校验镜像，输出到本地 `dist/pokemon-plus-all-in-one.zip`。`dist/` 是生成目录，不随源码提交；公开下载请使用 Releases。

| 目录 | 内容 |
| --- | --- |
| `core/` | 伙伴养成、战斗、旅行等游戏规则 |
| `main/` | 设备入口、硬件交互与共用游戏界面 |
| `preview/` | 电脑模拟器 |
| `web/` | 网页资源工坊与玩法演示 |
| `assets/`、`sdcard/` | 原始素材、动画数据与预处理资源；目录名不代表设备需要 SD 卡 |
| `tools/`、`tests/` | 构建、资源处理与验证工具 |
| `docs/` | 玩法说明、硬件资料与开发记录 |

常用检查（需具备相应的 C 编译器、Node.js 和 Python 环境）：

```sh
sh tools/test.sh
python3 tools/validate_assets.py
sh tools/preview.sh --smoke
```

更多说明：[照顾与互动](docs/HOME_INTERACTIONS.md) · [进化](docs/EVOLUTION.md) · [旅行](docs/TRAVEL.md) · [历练](docs/TRAINING.md) · [钓鱼](docs/FISHING.md) · [道馆](docs/GYMS.md) · [神兽挑战](docs/LEGENDARY_CHALLENGES.md) · [设置](docs/SETTINGS.md)

历次功能更新与验证过程保存在 [历史开发记录](docs/README-HISTORY.md)，其中的旧版数值和安装包链接仅供历史参考。

## 反馈与参与

欢迎在 [Issues](https://github.com/LUZaLID-lzl/pokemon-plus/issues) 分享使用体验、提出建议或报告问题。反馈时请尽量写明设备型号、固件版本和复现步骤，附上照片或截图会更方便定位。也欢迎通过 Pull Request 参与改进。

本项目为宝可梦爱好者个人制作的非官方作品，与任天堂、Game Freak、Creatures 无隶属关系。宝可梦相关名称与角色的权利归各自权利方所有；第三方组件和字体遵循各自许可证。
