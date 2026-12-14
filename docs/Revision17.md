# 1.7　沿着北苑走到运动场

[主场景](../JLU.blend)保留原来的连续航拍和 Cycles 灯光。地标、道路和高差与 [Godot 游戏](https://github.com/ZhangKX5522/JLU-Summer-Game) 共用一套建模步骤。打开主场景即可编辑或渲染，仅在从旧工程重建时需要游戏源码。

## 地面关系

- **鼎新楼**　[学校公布的南面实拍](https://hqserver.jlu.edu.cn/info/1021/11906.htm)可见宽石阶、车道和浅灰色铺地。两条弧形坡道从广场两侧接到门廊平台，内侧留树池。南侧先经过铺石广场和道路，再到环形木凳所在的大草坪。北侧参照[后勤处工程记录](https://hqc.jlu.edu.cn/info/1106/4531.htm)安排校训花坛和三级旗台。南北门各设两跑共 22 级石阶，平台高约 3.3 米。两面使用手绘魏碑风格“鼎新楼”，东翼独立门廊为“鼎新圖書館”。[门廊、铺装与车道详图依据](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/ding17.md)
- **北苑与运动场**　沿[校方记录的透水步道](https://hqc.jlu.edu.cn/info/1106/4530.htm)向下，依次经过公寓区草坡、球场平台、明志路与田径场。相对田径场，模型中鼎新和北苑高约 7.8 米，李四光楼高约 7.25 米，球场高约 0.8 米。四处入口各有五级台阶。围网用菱格材质，远景随视距逐步过渡到等效透光率。[台地高差、步道和球场入口](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/grade17.md)
- **逸夫教学楼和法学楼**　按[校园改造记录](https://www.jlu.edu.cn/info/1111/32593.htm)与[校方地图](https://map.jlu.edu.cn/)修订逸夫教学楼西侧方砖广场，补南庭、配门、东侧步道及与周围道路的连接。逸夫图书馆另有南门和报告厅入口。法学楼改为石材门楣、金色题字、退进窗带，A 座西侧增加法学图书馆的矮阶与入口。[校方启用报道](https://news.jlu.edu.cn/info/1306/58608.htm)与[两栋楼的照片对照及推定部分](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/law17.md)
- **道路和水景**　人行道通常比车道高约 12 厘米，路缘随弯道转折，在过街处降低。车道、广场铺装和绿地先在平面上裁切，再分割长面以贴合坡度。北清湖有木栈道，水流经桥边跌水接向南清湖。五月花广场的四组喷泉分别改变水压，喷头保持在原位。

[校方卫星图](https://news.jlu.edu.cn/info/1306/56652.htm)和虚拟校园用于核对方位与道路关系。校图采用斜视绘制，照片拍摄时间各异，没有逐点实测高程或施工图。坡度、踏步数、车道曲率、法学楼西门的具体尺寸及局部绿化由照片比例和现场描述推定。网页上的照片和地图仅用于比对。室内和地下空间不在重建范围内。

## 摄影机与校验

摄影机沿原路线飞行，按高程变化平滑调整高度。[轨迹表](camera.csv)包含 3,744 帧的位置、方向、焦距和横滚角。[几何报告](validation.json)给出静态网格净距、乔木包络余量、树位调整和输入摘要。静态净距按首帧的网格逐帧查询摄影机位置，人物、树木、球、旗和动态水柱不计入该数值。乔木另按比例估算树冠外廓。[检查脚本](../tools/verify.py)还从离地 34 厘米处向下投射 693 条射线，抽查鼎新、逸夫和法学楼附近的广场、砖地和步道，排查草地遮挡与铺装空洞。[视线检查](sightlines.json)在 24 个构图点分别向目标及四周投射 15 条射线，记录第一处命中，便于核查景物遮挡。

Blender 版沿用航拍工程的树冠网格、旗帜动画、人物和光照。路旁树位取自游戏同版调整结果，分米尺度的细草、实时交互和角色碰撞由游戏单独处理。重建时以 Cycles 低采样试帧检查门廊、坡道、球场围网、跌水和东区楼群，未渲染完整的 156 秒成片。

## 重新生成主场景

1. 用 Git 完整克隆本仓库，保留 [3dbeddd](https://github.com/ZhangKX5522/JLU-Campus-Blender/commit/3dbeddd928273eebe1508e1c208535146ab0057a) 的历史。该提交中的 JLU.blend 是未施加本轮校正的基底。脚本从 Git 读取并核对 SHA-256，无需切换分支。
2. 在相邻目录准备 [JLU-Summer-Game 1.7 的源码快照](https://github.com/ZhangKX5522/JLU-Summer-Game/tree/86fad9f9548143511b0b7caa39b174f02893a4ff)。将本地路径传给 `--game`。具体输入见[几何报告](validation.json)的 `game_source_sha256`。
3. 准备 Blender 5.3.1、Git、命令行工具 Zstandard（`zstd`）和带 NumPy、Shapely 2.1 或更高版本的 Python 3。下面的示例从本仓库根目录执行，可将 `blender` 换成可执行文件完整路径。

```sh
python3 tools/rebuild17.py --game ../JLU-Summer-Game --blender blender --output ../Flight17
```

[重建工具](https://github.com/ZhangKX5522/JLU-Campus-Blender/blob/89408f6/tools/rebuild17.py)把输入复制到独立临时目录，调用游戏的 [scene17.py](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/86fad9f9548143511b0b7caa39b174f02893a4ff/tools/scene17.py) 和本仓库的 [upgrade17.py](https://github.com/ZhangKX5522/JLU-Campus-Blender/blob/89408f6/source/upgrade17.py)，生成新场景、配套 assets 及轨迹与校验报告。输出目录必须尚不存在。脚本以无损 Zstandard 压缩主文件，再重新打开做视线和资源检查，成功后才移至指定目录。重新保存的 .blend 可能有不同的文件摘要。

`assets/trees17.raw` 保存同版游戏几何导出得到的 `qa/aligned-trees.raw`。每棵树对应八个小端 32 位浮点数，分别为游戏坐标 XYZ、三轴缩放、朝向弧度和树型编号。楼名几何使用的马善政字体随游戏源码提供，标语图像和校训花坛字模已生成。授权说明见[素材与署名](../LICENSING.md)。
