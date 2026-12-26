# 素材 BOM 与工具依据

## 嵌入与外部素材

| 项目 | 外部来源数 | 归属与依据 | 署名 |
|---|---:|---|---|
| 角色、帽子、工作服、脸与手 | 0 | 本件程序建模及蒙皮。可从源脚本重建 | 按 [本件许可](ORIGIN.md) |
| 货架、标线、托盘、推车、灯、纸箱和箱签 | 0 | 本件自行构造，所有图案来自网格 | 同上 |
| 动作、相机、光照、逐帧图和影片 | 0 | 自编动作参数和原生场景渲染 | 同上 |
| 曲面颜色、凹凸、金属和反射 | 0 | 节点参数及程序纹理，无贴图包 | 同上 |
| 实拍、他人作品、环境贴图、声音、配乐、配音和外部字体 | 0 | 未使用 | 无 |

第三方创作素材列表为空，没有待补的素材采购单、肖像授权书或外包转让文件。脚本依赖工具的接口，软件和工具许可不作为美术素材授权。没有捆绑可执行程序、编解码器或第三方代码包。

## 制作与复核工具

| 工具 | 使用点 | 许可与查证位置 |
|---|---|---|
| Blender 4.5.18 LTS，构建 4b433dc91dcc | 几何、动作、相机、Cycles 与复核 | Blender Foundation。该构建安装根目录 `copyright.txt` 声明 GNU GPL v2 或更新版本。原文件 SHA-256 为 `d9af8751bc266097a9cc3100adbafca8870d95bf8efb91ab510f916a659bb71b`。[版本存档](https://download.blender.org/release/Blender4.5/) |
| CPython 3.12.10 | 影片编码、目录和摘要复核 | [Python 3.12 授权说明](https://docs.python.org/3.12/license.html) |
| PyAV 18.0.0 | 调用 FFmpeg 解码 PNG 和写入无声 H.264 | 本地包标识 BSD-3-Clause。[18.0.0 许可](https://github.com/PyAV-Org/PyAV/blob/v18.0.0/LICENSE.txt) |
| FFmpeg，libavcodec 62.28.102 与 libx264 | 本机编码工具链 | [FFmpeg 组件许可](https://ffmpeg.org/legal.html)。所用编解码器为 libx264，未附带库或分发编解码器 |
| Pillow 10.4.0 | 检查预览、排联系表和图形 | [Pillow 10.4.0 的许可文件](https://github.com/python-pillow/Pillow/blob/10.4.0/LICENSE) |

直接打开、编辑和重新渲染工程只需要指定版本 Blender。其余列出的程序用于从已经渲染的图像制作预览和核验视频。
