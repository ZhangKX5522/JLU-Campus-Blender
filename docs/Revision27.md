# 2.7　花园与庭院

模型采用米制，X 向西、Y 向南。道路、建筑、铺地和树木位置与游戏共用源数据。校方的[前卫南区地图](https://map.jlu.edu.cn/)和[实景全景](https://map.jlu.edu.cn/sj/qwn/index.html)提供校对依据。砖材规格、花坛和台阶尺寸按照片及现场反馈估计，校外只复原邻近街道的空间轮廓。

- **南苑**　两组楼间的主通道净宽约 9.8 米，两端稍宽。两侧共 12 个圆角花坛，设石质压顶、种植土、灌丛和花序。4 条横向小径从花坛间接到楼前。原行道树的 71 个实例分为庭院内的 10 株小树和九公寓北侧的 61 株乔木。九公寓沿折线外墙铺灰砖，留出林中小径。
- **中心体育馆东侧**　浅色园路与南园的红砖小径分开建模，北园点缀散石、蓝灰砾带与灌丛。校图并未提供常年水位，按旱景处理。
- **鼎新楼西侧**　补建大讲堂的红砖侧翼、石材门厅、玻璃幕墙、题字、两侧台阶与广场。游戏中可以从两个方向走上高台。
- **校界**　校门两侧续接栏杆、石柱与低墙，周边增加 16 段道路和 28 个简化建筑体量。立面开窗和建筑层数为估计值。
- **衔接**　沿道路外缘修整庭院，在过街口按人行道的真实网格折点放坡。另接通 7 段楼前小路。砖面分格、压边、侧壁和树池以实体网格建模，近看的错缝与雨后反光由 Godot 着色器补充。

[分区资料、十轮游戏端对照和铺装检查](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/review27.md)

## 重建

环境和原始历史基底见 [2.4 重建说明](Revision24.md)。保留本仓完整 Git 历史，将 2.7 游戏仓放在同级目录。若重新排树，先在游戏仓烘焙，将生成的 `qa/aligned-trees.raw` 同步至本仓 `assets/trees17.raw`。从建模仓运行以下命令，输出路径应不存在。

```sh
export BLENDER_EXE=/Applications/Blender.app/Contents/MacOS/Blender
python3 tools/rebuild27.py --game ../JLU-Summer-Game --output ../JLU-27-build
"$BLENDER_EXE" --factory-startup -b ../JLU-27-build/JLU.blend --disable-autoexec --python-exit-code 1 -P tools/verify.py
```

[校验记录](validation.json)保存了游戏端输入与树位的 SHA-256。主场景保留 3,744 帧既有摄影轨迹。验证脚本检查相机通行余量、[24 处视线](sightlines.json)、新建网格、南苑两段灰砖步道及花坛的向下射线命中。
