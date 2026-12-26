# 剪辑工程与放映核对

剪辑由 [分镜表](../shotlist.csv) 和 [assemble.py](assemble.py) 组成。四段镜头在源场景内按相机标记硬切，顺序为 S01 至 S04。不插帧、不变速、无叠化、无字幕、无音轨。无外部剪辑或合成软件工程。分镜表里的首尾帧都计入本镜。时间码从画面 1 对应的 00:00:00:00 起，最后画面 432 的时间码为 00:00:17:23。

## 观看与核对

- [成片](../07_output/YellowLines.mp4) 为 1280 × 720、24 fps 的 H.264。原始 [16 位 RGB 图像](../04_render) 来自 Cycles 和 AgX 显示变换。放映文件从全范围 PNG 转为 BT.709 视频范围的 8 位 YUV 4:2:0。颜色复核以 PNG 为准。
- [四个预览](../08_preview/previews) 各自从零起算，640 × 360，保持原帧率。[联系表](../08_preview/contacts) 从左向右为每镜首、中、尾三个画面。偶数帧的镜头取中间偏前一帧。黄色数字为镜号，白色数字为全片帧号。
- [重渲对照](../08_preview/proof) 每行左边为交付帧，右边为另存到独立目录、重新打开源工程后的同帧渲染。图片是对比缩略图，CSV 比较两份全分辨率原图。绿线表示两个图像文件的 SHA-256 一致，橙线表示需要复查。不同处理器、渲染后端、降噪器或软件版本可能造成细小差异。
- [侧面核对图](../08_preview/stills) 临时切换到无景深检查机位，用 16 采样观察 123 帧推车、165 帧抓握、246 帧劝阻。检查相机只存在于内存中，不参与成片。
- [解码记录](../08_preview/reports) 的 S01 至 S04 和 YellowLines 对应各个视频。逐帧检查时间戳、分辨率和画面顺序。另将每帧与对应源图缩放到 160 × 90，记录每通道的平均绝对偏差，以 8 位色阶计。这个数值用于发现错帧或颜色转换问题，无法判断动作的艺术质量。

## 在空目录重新输出

若只想重建 [切镜对照图](../08_preview/cuts.png) 和 [切点记录](../08_preview/reports/cuts.csv)，在项目根目录运行 `python tools/cuts.py test_output/cuts`。每行左边是前镜最后一帧，右边是后镜第一帧。脚本按分镜表取图，同时对照接触表中抓握者、左右手和目标是否延续。表中三位角色、推车和摄影机各列为各自位置参考点在这两帧之间的三维直线距离，单位为毫米。相机列包含更换机位的距离。

从项目根目录运行。后期使用 Python 3.12.10、PyAV 18.0.0（含 libx264）和 Pillow 10.4.0。已交付的影片可直接播放。若仅核对影片，可只运行第一行。第二行在另一个目录重建所有预览和成片，若有同名视频会停止，避免误覆盖。可将第二行的 `all` 换成 `S01`、`S02`、`S03`、`S04` 或 `master` 单独处理。

```sh
python 05_edit/assemble.py . --shot all --verify-only
python 05_edit/assemble.py test_output/edit_again --shot all
```

重新核对 15 个关键帧需 Blender 4.5.18 LTS。使用交付的源文件，先渲染再比较。下列第三条命令单独生成三个辅助机位，最后一条从逐帧运动数据重新生成俯视图。

```sh
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 7 --python tools/render.py -- 01_project/YellowLines.blend test_output/retakes 1 42 84 85 122 138 191 192 246 255 319 320 368 376 432
python tools/proof.py test_output/retakes test_output/proof
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 7 --python tools/witness.py -- 01_project/YellowLines.blend test_output/stills
python tools/trajectories.py 08_preview/reports/tracks.csv test_output/paths.svg
```

动作和镜头的修改入口见 [源工程说明](../01_project/README.md)。试改后请在副本中替换相应帧段并重新编码，保留原始交付包以便对照。
