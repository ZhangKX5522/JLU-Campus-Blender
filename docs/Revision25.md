# 2.5　求实路东段、北苑和北门

[吉林大学校园地图](https://map.jlu.edu.cn/)与[前卫南区全景](https://map.jlu.edu.cn/sj/qwn/index.html)用于比对路口、出入口和铺装。结合卫星图估算宽度，砖石分缝与树位按实景近似。

- [求实路](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/garden25.md)从法学楼北侧向东接入五月花广场西南路口。原花园的南边界退到车道外，红砖园路经圆形花坛接入步行广场。
- [北苑三、四公寓](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/beiyuan25.md)西侧为两片石材前庭。三公寓南侧的横路贯通，两处前庭之间保留停车区和绿带。
- [北门](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/yifu25.md)斜路接回校内路网，消除旧路面重叠处的灯杆。逸夫图书馆楼前补齐铺地与停车带，移开遮挡圆角楼名的树木。

## 同步重建

依赖和基底沿用 [2.4](Revision24.md)。同级游戏仓需包含 2.5 生成脚本和烘焙后的资源。道路调整后先从游戏仓同步 `qa/aligned-trees.raw` 到本仓 `assets/trees17.raw`。在建模仓根目录执行，输出目录需尚未创建。

```sh
export BLENDER_EXE=/Applications/Blender.app/Contents/MacOS/Blender
python3 tools/rebuild25.py --game ../JLU-Summer-Game --output ../JLU-25-build
```

两仓从同一组场景脚本生成道路、庭院、树位与坡面。[校验记录](validation.json) 中的 `game_source_sha256` 可逐项核对生成输入。建模坐标采用米制，X 向西，Y 向南。
