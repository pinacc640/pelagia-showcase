# 渊行 · Pelagia

借助 AI 制作的程序化深海短片。沿着连续的探测器视角，穿过悬浮颗粒、岩壁与热泉管虫群落。

这里保留本地最新交付的 **V7 Continuous**、对应源码与素材，并提供实时互动版本。

[进入互动场景](https://pinacc640.github.io/pelagia-showcase/) · [观看原成片](https://pinacc640.github.io/pelagia-showcase/film.html) · [下载完整成片](https://github.com/pinacc640/pelagia-showcase/releases/download/v7.0.0/Pelagia_Drift_V7_Continuous.mp4) · [下载原始源码包](https://github.com/pinacc640/pelagia-showcase/releases/download/v7.0.0/Drift_V7_source.zip)

## 互动体验

![浏览器实时互动场景](assets/interactive.jpg)

首页将原作品的热泉地形、烟囱与管虫网格移植到 WebGL 2，支持自由环视、移动、缩放，以及热泉全景、管虫群落、烟囱顶端三个观察点。烟羽、悬浮颗粒与生物随时间变化，声音可手动开启。

为适应实时渲染，网格降低了细分，镜头、部分动画与光影也有调整，画面与原成片存在差异。

鼠标拖动调整视角，滚轮或 ＋ / − 缩放，右键拖动平移。WASD 移动、Q / E 升降，空格暂停动画，R 或“复位”返回初始位置。手机支持单指拖动、双指缩放与平移，也可通过景点菜单快速移动。

需要支持 WebGL 2 的现代浏览器，推荐开启硬件加速。深海与街道还需要浮点渲染支持。首次加载需下载网格与贴图，速度取决于网络和设备。性能不足可选择“流畅”画质，手机默认使用流畅画质。不支持实时场景时仍可观看原成片。

本地预览可在仓库根目录运行 `python -m http.server 8000`，然后打开 `http://localhost:8000`。网页无需安装前端依赖，`web/` 保存交互代码、着色器与导出资源，`source/` 保留原渲染源码。

上图为浏览器实时截图，下方图片为原成片截图。

![海底世界](assets/cover.jpg)

## 最终成片画面

### 热泉地形

![热泉地形](assets/vent.jpg)

### 管虫群落

![管虫群落](assets/riftia.jpg)

### 深海探索

![深海探索](assets/abyss.jpg)

本节截图直接截取自 V7 Continuous 成片。

## 作品信息

| 项目 | 内容 |
| --- | --- |
| 发布版本 | V7 Continuous |
| 本地交付时间 | 2026 年 12 月 14 日 19:22 |
| 分辨率与帧率 | 1920 × 1080，24 fps |
| 时长 | 60 秒 |
| 画面制作 | Python、ModernGL、GLSL、NumPy、SciPy |
| 编码 | FFmpeg，H.264 + AAC |

## 运行源码

`source/` 保存对应版本的脚本、贴图和声音文件。需要支持 OpenGL 3.3 的显卡与 FFmpeg。

```sh
cd source
python -m pip install -r requirements.txt
python drift_v7_continuous.py
```

不加参数会生成分镜预览。生成完整成片使用以下命令。

```sh
python drift_v7_continuous.py --film
```

脚本会在源码目录写入 `Pelagia_Drift_V7_Continuous.mp4`，同名视频已存在时会停止，避免覆盖。重新生成音轨可运行 `python sound7.py`。

源码包保留原交付的依赖版本。完整成片为已有交付文件的原样上传，本次没有重新编码或完整重渲染。

## 素材与声音来源

岩石贴图来自 Poly Haven，按 CC0 提供。

- [dark_rock_02](https://polyhaven.com/a/dark_rock_02)
- [rock_face_03](https://polyhaven.com/a/rock_face_03)

海洋环境声使用 **Pacific Ocean Sound Recordings，MBARI MARS，2021-04-01 00:00 UTC** 录音的前 60 秒，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 提供。制作时经过滤波、重采样，并混合合成的探测器与水流声音。这段录音并非模拟热泉或画中探测器的现场录音。

- [数据项目说明](https://registry.opendata.aws/pacific-sound/)
- [原始录音](https://pacific-sound-2khz.s3.amazonaws.com/2021/04/MARS-20210401T000000Z-2kHz.wav)
- [相关文献](https://doi.org/10.1109/OCEANS.2016.7761363)

`plume7.png` 是从制作时用户提供的参考拼图中取样的纹理，原交付说明未确认该图片的再分发授权。公开复用该素材前需自行核实来源与许可。本项目未授予覆盖所有代码、画面、声音与素材的统一开源许可。
