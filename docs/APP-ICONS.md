# APP 图标：背包物品风格

2026-11-17，已随 v0.34.24 发布并刷入设备。14 个 APP 入口采用背包物品的暖深色描边、明亮像素高光和有体积的材质阴影，保留原有两页布局、文字与逐格入场动画。背包、商店和首页导航图片保持原样。

![背包与 APP 实际界面对照](screenshots/app-icons-bag-preview.png)

![14 个原生图标放大](screenshots/app-icons-bag-atlas.png)

## 来源与生成

- 参考：[实际背包物品](../assets/reference/app-icons-bag-style-20261117.png)，从现有 `icons/0–5.png` 提取并按整数倍放大。
- 原稿：[14 格图集](../assets/source/app-icons-bag-20261117/apps.png)，4×4 排列，末两格为空；[裁切边界](../assets/source/app-icons-bag-20261117/layout.json)由透明留白核验。
- [完整提示词](../assets/prompts/app-icons-bag-20261117/apps.txt)与[生成及资源记录](../assets/app-icons-bag-20261117.json)。
- 沿用 MobiIoT 服务；用户将地址更新为 `http://172.16.104.163:8317/v1` 后，新地址首次生成成功。按 `/models` 返回顺序使用首个图片模型 `gpt-image-2.6`。本机技能说明、客户端默认值与配置的 `base_url` 已同步，密钥保留且未进入项目。

## 原生处理与接入

`tools/app_icon_art.py` 从透明原稿按实测格线裁切，过滤孤立噪点，离线最近邻缩至最大29×29，居中到32×32。各图最多15个不透明颜色及1个透明颜色，使用 I4 无损索引编码，不做逐帧缩放或加载。

APP 只读取独立的 `app-icons/*` 资源，启动时解析14个描述符。未覆盖旧 `icons/*`、`items/*`、`hud/*` 或 `shop/*`；原有场景、物品和其他界面继续使用原资源。全量资源入口在历练元数据处理后应用 APP 图标映射，避免后续处理覆盖历练图标。

重建：

```sh
python3 tools/prepare_app_icons.py
cmake --build preview/build -j 8
python3 tools/capture_app_icons.py
python3 tools/capture_ui_transitions.py
```

## 验证与交付范围

- 已逐一查看14个图标的32px轮廓、色阶、居中、文字间距，以及实际 LVGL 两页截图与24帧入场动画。
- 资源全量校验、原生分页和动画回归、Web菜单／动画测试及语法检查通过。全部既有运行时图片逐字节保持，只新增14对 APP PNG/BIN。
- ESP-IDF5.5.3交叉编译、16097项内置资源逐字节回读及ESP资源加载分支通过，应用与资源分区预算满足限制。构建证据在 `build/app-icons-bag-20261117/`。
- 原生菜单专项先完成14个APP入口，再在场景窗口静态坐标断言失败；使用修改前、已带过渡动画的UI源码重建后同位置复现，未将完整菜单专项记为通过。
- Tabbit无可用运行时，未将自动测试与原生截图表述为真实浏览器验收。
- 已按用户授权随 v0.34.24 更新 `dist` 正式包并保留存档刷入设备；应用与 PPASSET3 同版。整片备份、写后回读、两次启动与 USB／RTC 校时检查通过；未将串口日志表述为实体屏幕目视验收。证据见 `build/app-icons-v03424-device-flash-checks.json`，备份见 `backup/2026-11-17_15-54-18_v03424-flash`。
