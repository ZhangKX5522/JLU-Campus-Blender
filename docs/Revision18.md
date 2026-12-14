# 1.8 楼下见

[游戏侧的照片与分区核查](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/review18.md)对应本工程集合 16。校图与实景照片用于检查轮廓、方位、铺装及题名，不随工程分发。

- [学生公寓](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/dorm18.md)按学校宿舍图层分为北苑四栋、南苑九栋、文苑九栋。门廊中可见立体魏碑字、门框、拉手与蓝色侧牌。共 15 个手绘字形，无需安装字体。南苑四、七、八的正门铺地接到人行道。照片没有覆盖的次入口沿用同栋样式。
- [两处教学楼入口](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/portals18.md)包含敬信楼北侧教育中心的弧形石屏、门窗和踏步，以及王湘浩楼东侧的门廊、铺装和扶手。后者方位按会议路线与校图核对，正面细部参照该楼可见的入口估算。
- [鼎新楼与湖畔](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/garden18.md)使用分层枝组、针叶簇、阔叶和低篱，清湖与晏湖采用不同轮廓的石料和真实凹刻。清湖题石由校图定位，晏湖题石按对岸建筑及岛屿方位推定。
- [唐敖庆楼实景](https://img-xhpfm.zhongguowangshi.com/News/201809/cdc20c9d2ece4fc0b05545dc4d113336.jpg)用于校正两翼外墙与中央塔楼的浅色花岗岩、窗间横梃及塔柱百叶。全校按平屋顶外缘生成泛水、压盖与接缝。四组 [CC0 贴图](References.md#天空和材质)通过[材质节点](../source/finishing.py)以米为单位投影，保留原有色差。

## 核验

[相机轨迹](camera.csv)、[视线抽查](sightlines.json)和[几何报告](validation.json)分别记录 3,744 帧轨迹、24 个地标的构图与首个命中网格、相机净距与建模输入。检查覆盖外部图像、动画关键帧、旗帜、水面、入口、题名及铺地。保留 [1.7 的道路和地形](Revision17.md)。没有逐帧渲染全片。游戏另行处理远近细节、反射、人物和碰撞，两种渲染器的材质表现会有差异。

## 重新生成主场景

1. 用 Git 完整克隆本仓库，保留 [3dbeddd](https://github.com/ZhangKX5522/JLU-Campus-Blender/commit/3dbeddd928273eebe1508e1c208535146ab0057a) 的历史。该提交中的 JLU.blend 是未施加本轮校正的基底。脚本从 Git 读取并核对 SHA-256，无需切换分支。
2. 在相邻目录准备 [JLU-Summer-Game 1.8 的源码快照](https://github.com/ZhangKX5522/JLU-Summer-Game/tree/master)。将本地路径传给 `--game`。重建历史版本时请使用与本次提交同期的游戏源码，逐项校验文件哈希。具体输入见[几何报告](validation.json)的 `game_source_sha256`。
3. 准备 Blender 5.3.1、Git、命令行工具 Zstandard（`zstd`）和带 NumPy、Shapely 2.1 或更高版本的 Python 3。下面的示例从本仓库根目录执行，可将 `blender` 换成可执行文件完整路径。

```sh
python3 tools/rebuild18.py --game ../JLU-Summer-Game --blender blender --output ../Flight18
```

[重建工具](../tools/rebuild18.py)把输入复制到独立临时目录，调用游戏的 [scene17.py](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/tools/scene17.py) 和本仓库的 [upgrade18.py](../source/upgrade18.py)，生成新场景、配套 assets 及轨迹与校验报告。输出目录必须尚不存在。脚本以无损 Zstandard 压缩主文件，再重新打开做视线和资源检查，成功后才移至指定目录。重新保存的 .blend 可能有不同的文件摘要。

`assets/trees17.raw` 保存同版游戏几何导出得到的 `qa/aligned-trees.raw`。每棵树对应八个小端 32 位浮点数，分别为游戏坐标 XYZ、三轴缩放、朝向弧度和树型编号。楼名几何使用的马善政字体随游戏源码提供，标语图像和校训花坛字模已生成。授权说明见[素材与署名](../LICENSING.md)。
