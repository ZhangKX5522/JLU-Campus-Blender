# 2.4　求实路与中心运动场

[校方校园地图](https://map.jlu.edu.cn/)与[前卫南区全景](https://map.jlu.edu.cn/sj/qwn/index.html)用于辨认路口、门向、看台和建筑落地位置。校图为斜视图，优先采用墙脚及路缘。复核时用卫星影像判断路脉、树带、广场与楼间距。改造后的湖畔餐厅保留原模型。

- [日新楼与莘子园](../source/rixin24.py)采用北侧入口和西侧邻楼关系。银行和沿街红砖楼在[独立脚本](../source/bank24.py)内，旧占位网格的文苑九公寓保留。详见[实拍与尺度](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/rixin24.md)。
- [运动场](../source/stadium24.py)沿原跑道局部坐标重建四角门、围网、东侧台阶和西侧高台。见[校方田径运动会实拍](https://news.jlu.edu.cn/info/1306/59386.htm)与[后勤处改造记录](https://hqc.jlu.edu.cn/info/1106/4509.htm)。
- [吕振羽楼](../source/lv24.py)按[学院正面照片](https://marx.jlu.edu.cn/info/1069/1580.htm)及[门前全景](https://map.jlu.edu.cn/sj/qwn/tiles/node242/cf_3/l_0/c_0/tile_0.jpg)重排楼名、窗列与附楼。前场裁到实际人行道。
- [游戏侧逐路记录](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/geo24.md)列出卫星图范围、校图图幅、旧版差异和未能测定的细节。地下、室内和遮挡立面不在实测范围内。

## 重建

同级目录放置含 2.4 脚本和游戏资源的 JLU-Summer-Game。需要 Blender 5.3.1、Python 3、NumPy、Pillow、Shapely 2.1 以上、zstd 与含原始 3dbeddd 提交的本仓历史。在本仓根目录执行，输出目录需尚未创建。

```sh
export BLENDER_EXE=/Applications/Blender.app/Contents/MacOS/Blender
python3 tools/rebuild24.py --game ../JLU-Summer-Game --output ../JLU-24-build
```

先取原始未分级场景，在临时目录重做道路、场地、门廊、屋顶细节、树位和坡度，再依次运行近景与建筑脚本。这样旧路不会残留在随坡切分的网格中。建模端与 Godot 共用布局米，坐标换算为 (X, Y, Z) → (X, Z, −Y)。

重建会生成 camera.csv、validation.json 和 sightlines.json。它会验证 3,744 帧航线、24 组取景、图像链接、宿舍门牌与铺装射线，随后从压缩文件重新载入核对。若修改游戏道路，需先重烘游戏并将 qa/aligned-trees.raw 同步至本仓 assets/trees17.raw。
