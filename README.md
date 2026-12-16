# Pelagia · 海底世界

借助 AI 制作的程序化深海短片。沿着连续的探测器视角，穿过悬浮颗粒、岩壁与热泉管虫群落。

这里展示本地最新交付的 **V7 Continuous**，并保存对应源码与素材。

[在线观看](https://pinacc640.github.io/pelagia-showcase/) · [下载完整成片](https://github.com/pinacc640/pelagia-showcase/releases/download/v7.0.0/Pelagia_Drift_V7_Continuous.mp4) · [下载原始源码包](https://github.com/pinacc640/pelagia-showcase/releases/download/v7.0.0/Drift_V7_source.zip)

![海底世界](assets/cover.jpg)

## 最终成片画面

### 热泉地形

![热泉地形](assets/vent.jpg)

### 管虫群落

![管虫群落](assets/riftia.jpg)

### 深海探索

![深海探索](assets/abyss.jpg)

以上图片直接截取自 V7 Continuous 成片。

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
