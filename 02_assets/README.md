# 资产索引

动画所需模型、材质、灯光和相机均在 [YellowLines.blend](../01_project/YellowLines.blend) 内。此目录无需贴图、HDRI、外链工程或字体。

| 集合或对象 | 内容 | 重新生成入口 |
|---|---|---|
| Rowan · Outbound | 红帽、雀斑、红色夹克和工作靴 | `actors.py` |
| Bo · Inbound | 蓝色毛线帽、胡须、蓝色夹克 | `actors.py` |
| Kit · Shift lead | 安全帽、反光条、黄色手套 | `actors.py` |
| Controls · IK palms | 六个独立的腕部目标 | `actors.py` 和 `rig.py` |
| Depot · Aisle 06 | 双侧货架、卷门、箱件、地面两条黄线 | `design.py` |
| Depot · Pallets | 镜头穿过的空托盘 | `design.py` |
| Props · Transfer cart | 推车、货箱、四组独立轮轴 | `design.py` |
| Lights · Dock at dusk | 冷色卷门灯、暖侧光、轮廓光 | `design.py` |
| Camera rail · Four shots | 四台带焦距和景深关键帧的相机 | `shots.py` |

脚本位于 [01_project/source](../01_project/source)。表中间隔符仅用于排版，工程实际集合名使用竖线。门上数字、箱签和服装标记由几何体组成，不读取字库。布料、地面与木板表面细节来自材质节点。
