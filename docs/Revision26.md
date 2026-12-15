# 2.6　林荫道与清湖西岸

[吉林大学校园地图](https://map.jlu.edu.cn/)用于校正楼体、路口和院落的位置。[前卫南区全景](https://map.jlu.edu.cn/sj/qwn/index.html)用于对照看台与树冠的相对高度、步道宽度、广场铺装和入口。树高、树距、石材分缝以及门在墙面内的精确位置均为视觉估计。模型采用米制，X 向西，Y 向南。

- 清湖西岸从明志路转角进入宋治平体育馆前的步行广场。两排树木对应 42 处贯通到地面的方形树池，靠湖保留步道与草地。明志路、清湖路、图强路、运动场东侧和清湖西岸共有 365 株树调整冠高，用原有实例补齐行道树间隙。
- 湖畔餐厅保留翻修后的楼体，重铺门前和周边。逸夫教学楼与萃文楼、外语楼与麦克德尔米德楼、唐敖庆楼、匡亚明楼与王湘浩楼的铺地依建筑轴线和路缘展开。匡亚明楼与王湘浩楼之间补通南北路。
- 南苑七公寓门向南，另外八栋朝北。砖路绕楼、连通门厅，庭院中保留草地。全部 15 组铺地均单独建网格，边界设石带、倒角和侧壁。

[游戏端记录与实机对照](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/sites26.md)含分区依据、道路与入口测试。两仓共用地块、路面和植株数据，Godot 另用实时材质处理砖缝、根土和雨水。

## 重建

依赖和历史基底见 [2.4 重建说明](Revision24.md)。保留本仓的完整 Git 历史，在同级目录放置含 2.6 场景脚本及烘焙资产的游戏仓。若重新调整树位，先从游戏仓同步 `qa/aligned-trees.raw` 到本仓 `assets/trees17.raw`。从建模仓根目录运行以下命令，输出路径应为空。

```sh
export BLENDER_EXE=/Applications/Blender.app/Contents/MacOS/Blender
python3 tools/rebuild26.py --game ../JLU-Summer-Game --output ../JLU-26-build
"$BLENDER_EXE" --factory-startup -b ../JLU-26-build/JLU.blend --disable-autoexec --python-exit-code 1 -P tools/verify.py
```

[校验记录](validation.json)包含 45 个游戏端输入文件的 SHA-256 和树位摘要。提交的模型已重新打开并验证南北通路、清湖西岸、九栋门厅与 15 组铺地。既有航拍路径的 3,744 帧保留。
