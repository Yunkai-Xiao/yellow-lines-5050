# 黄线两侧 · Yellow Lines

在六号装卸口，一场口角升级成扭打。蓝帽工人挪脚带开手推车，领班赶上来，一手按住一条胳膊。等两个人松开，他留在黄线之间。

**18 秒　·　24 fps　·　432 帧　·　四镜　·　1280 × 720　·　无声　·　Blender 4.5.18 LTS**

[观看正片](07_output/YellowLines.mp4)　/　[下载原生工程](01_project/YellowLines.blend)　/　[修改和重渲](01_project/README.md)　/　[分镜表](shotlist.csv)　/　[工程清单](manifest.json)

![第 138 帧，两名搬运员相互拉扯，领班从后面赶来](04_render/S02/YL_0138.png)

## 看片与逐帧查看

只看片时，打开正片链接，选择下载原文件。只改动画时，单独下载主工程即可。完整版本包含所有逐帧原图，请使用交付记录中的固定提交下载并解压，保留各子目录的位置。

双击解压后的 [08_preview/view.html](08_preview/view.html)，即可在本地浏览器切换正片和原图。点镜号跳到起点，按左右键逐帧走，选右侧动作可查看鞋、手臂和手套的另一个角度。审片页无需联网，浏览器播放不了 H.264 时可直接用本地播放器打开 MP4。精确对帧请使用逐帧模式。

| 镜头 | 帧段（首尾均计） | 动作 | 检查材料 |
|---|---:|---|---|
| S01 进场 | 1–84 | 穿过空托盘，两名工人向通道中间靠近 | [小样](08_preview/previews/S01.mp4) · [首中尾](08_preview/contacts/S01.png) · [重渲](08_preview/proof/S01.png) |
| S02 拉扯 | 85–191 | 揪住衣襟和前臂，蓝帽的脚带开推车 | [小样](08_preview/previews/S02.mp4) · [首中尾](08_preview/contacts/S02.png) · [重渲](08_preview/proof/S02.png) |
| S03 劝开 | 192–319 | 领班跑近，双臂介入，两人松手后退 | [小样](08_preview/previews/S03.mp4) · [首中尾](08_preview/contacts/S03.png) · [重渲](08_preview/proof/S03.png) |
| S04 退开 | 320–432 | 从黄线抬升拉远，领班留在两人之间 | [小样](08_preview/previews/S04.mp4) · [首中尾](08_preview/contacts/S04.png) · [重渲](08_preview/proof/S04.png) |

## 动作复核

看 [三处切镜前后对照](08_preview/cuts.png) 时，每行左侧是上一个镜头的最后一帧，右侧是下一镜的第一帧。切到第三镜时，四只手保持抓握，领班的身体参考点继续向前移动约 23.5 毫米。第三镜切到第四镜，人物站位延续，视线落到黄线和脚步上。[相邻帧的位移与接触记录](08_preview/reports/cuts.csv)

- **推车**　[第 123 帧近看鞋底](08_preview/stills/side-123.png)。第 122–125 帧鞋底到推车护杠的最近采样距离约 0.076 毫米。推车移动 0.531 米，轮轴同步滚动。[距离记录](08_preview/reports/bumper.csv)
- **互相牵制**　[第 165 帧近看抓握](08_preview/stills/side-165.png)。同一时间线上有三副可编辑骨架，共 75 根骨，六个手部 IK 控制。逐帧记录 2592 个腕端位置，其中 662 个为接触采样。腕部锚点与目标的最大接触偏差约 0.001 毫米，表面贴合另行检查。[手脚控制表](08_preview/reports/contact.csv) · [骨架报告](08_preview/reports/rig.json)
- **手掌与手指**　[前臂、掌心及指尖轨迹](08_preview/reports/arms.csv) 直接从已保存的场景读取。接触期间手掌网格顶点均值与目标的距离最大约 0.0016 毫米。两次导出的 2592 行坐标记录逐字节一致。[复核方法和列说明](01_project/README.md)
- **第三人介入**　[第 246 帧另角度](08_preview/stills/side-246.png)。在成片相机的第 244–248 帧，每帧朝两只黄手套各取 25 条视线，250 条均先命中相应手套。[视线记录](08_preview/reports/visibility.csv) · [改动左手再复位](08_preview/reports/edit.json)
- **退开**　第 249–335 帧，红帽与蓝帽的胸部参考点间距从 0.652 米增至 2.472 米，逐帧没有缩回。[三人走位图](08_preview/paths.svg) · [轨迹原表](08_preview/reports/tracks.csv)

检查了 432 个整数帧的跨角色网格及人与推车的表面相交。预定抓握时，掌指和衣料有局部重合以表现按压。记录的 3981 个网格对与帧组合均在设定的抓握部位与时间窗内。此检查不覆盖同一角色内部、两个表面完全包套或帧间时刻。表演与画面仍请结合成片审看。[部件与帧号](08_preview/reports/mesh_pairs.csv) · [检查范围与结果](08_preview/reports/surfaces.json)

## 完整性与重现

下载整个固定版本后，在根目录用 Python 3.12 运行下行命令。只读核对文件表、摘要、每镜帧号与 PNG 头、15 个同帧对照及五份视频记录。无需运行 Blender 或联网。

```sh
python tools/verify_package.py
```

[剪辑与解码说明](05_edit/README.md) 提供逐帧解码、对照影片及重做联系表的命令。[原始工程说明](01_project/README.md) 提供重建、测试和重新渲染方法。复核使用另一目录中的公开下载副本及相同版本、同一台电脑的 CPU，未以第二台物理电脑验证。独立复渲的 15 帧分别覆盖四镜首中尾及另三个动作点，原图比较见 [对照记录](08_preview/proof)。

## 制作与交付范围

按本件成片计算，18 秒 × 25 元/秒 = 450 元。客户看片后验收。模型、程序材质、绑定、动作与镜头均为本件独立制作。AI 参与设计与实现，未使用客户文件、外购素材或真人形象。

[制作链及约定授权](rights/ORIGIN.md)　/　[素材 BOM 与工具依据](rights/BOM.md)　/　[交付物合同附件](rights/ATTACHMENT.md)　/　[逐文件 SHA-256](rights/files.csv)
