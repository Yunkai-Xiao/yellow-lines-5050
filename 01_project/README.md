# 打开和修改《黄线两侧》

在 Blender 4.5.18 LTS 中打开 [YellowLines.blend](YellowLines.blend)。使用随文件保存的布局时，默认进入相机视图。可按数字键盘 0 切换视角，按空格播放。影片在第 1、85、192、320 帧切机，所有镜头共用一条 1–432 的时间线。场景采用米制，单位比例为 1，24 帧每秒。

## 复核关键动作

1. 将整个工程目录复制到一个空目录，断开联网资源，打开主文件。用 File → External Data → Report Missing Files 检查缺失依赖。工作台预览主要用于看动作，最终灯光和景深请用 F12 查看。
2. 进入第 122 帧。找到蓝衣角色 Bo 的抬脚和手推车前挡板。继续至第 187 帧，轮胎轮毂上的定位点应随轮子转动，推车不再前进。
3. 跳到第 246 帧。打开视图叠加层，选择集合 `Controls | IK palms` 中的 `Touch_Kit.L`。在物体模式沿 X 轴移动约 2 厘米，左手套和前臂跟随。撤销，重新定位第 246 帧后渲染。对照 [视线表](../08_preview/reports/visibility.csv) 查看两只手套在第 244–248 帧的可见性。
4. 选择 `RIG_Kit` 进入姿态模式。前臂骨上的 `Hand contact` 约束使用两节 IK，接触时权重为 1，离手时降至 0。空闲阶段可修改上臂和前臂旋转，握持阶段则移动相应控制点。手掌下的五根 Digit 骨控制指尖。每个角色有 25 根骨。模型采用分件蒙皮，每个部件的顶点整权重绑定到对应骨，接缝体现玩具关节。
5. 第 249–335 帧看两人的退步。第 368 帧看红帽整理衣服和蓝帽抬手。要修改相机，可选择 S01 至 S04 对象调整位置、旋转和镜头数据。修改后另存副本，避免更改已交付的对照基准。

## 还原和检查

[前臂与手套坐标](../08_preview/reports/arms.csv) 直接从已保存场景读取，不调用动作生成器。以帧号、角色和左右手关联 [接触表](../08_preview/reports/contact.csv)。`elbow` 与 `wrist` 是前臂骨首尾，`palm_mesh` 是变形后手掌网格的顶点坐标均值，`hand_tip` 与 `digit_2_tip` 是掌骨与第二指骨末端。坐标为世界空间米数，末列是手掌网格中心到对应目标的距离，单位为毫米。关节定位精度和手套与衣服表面的贴合程度分开核对。每次重新运行手臂导出时请指定新目录。

主工程已经包含资产、动作和相机。播放或修改不需要执行任何脚本。下列命令从项目根目录运行，假定同版本 Blender 可通过 `blender` 调用。Windows 也可替换成安装目录内的可执行程序。输出放入单独的 `test_output` 文件夹。

```sh
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 7 --python tools/review_scene.py -- 01_project/YellowLines.blend test_output/rig
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 7 --python tools/arms.py -- 01_project/YellowLines.blend test_output/hands
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 7 --python tools/pose_test.py -- 01_project/YellowLines.blend test_output/edit
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 7 --python tools/mesh_review.py -- 01_project/YellowLines.blend test_output/surfaces
blender -b --factory-startup --disable-autoexec -t 8 --python-exit-code 7 --python tools/render.py -- 01_project/YellowLines.blend test_output/frames 122 246 368
```

若需再次生成全部帧，把最后三个帧号换为 `1-432`。脚本按相机标记自动分镜，跳过已有且结构完整的同名帧。试改后请使用新的空输出目录，避免沿用旧帧。使用 F12 或界面渲染时，默认输出路径 `//../04_render/Review/PL_` 与交付帧序列隔离。

如需用参数重新生成场景，用下列命令指定一个不存在的输出文件。它会从几何体和关键帧定义重新建场，已在界面作出的手工改动不会自动回写到脚本。重建文件的二进制内容可能随内部数据块编号而不同。

```sh
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 7 --python 01_project/source/make.py -- test_output/Rebuilt.blend
```
