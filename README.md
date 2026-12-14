# JLU Campus　吉林大学中心校区

**场景 2.3　／　Blender 5.3.1　／　156 秒连续航拍　／　24 fps　／　3840 × 1744**

从西北门进入，在鼎新楼前掠过国旗。镜头升至运动场上空，转向清湖，沿宋治平体育馆的临水立面飞到敬信楼。经过南苑与日新楼，绕行东区教学楼群，下降到五月花广场喷泉上方，最后从东门回望林荫道与校园。

[主场景](JLU.blend) · [2.3 日新楼实拍对照与重建](docs/Revision23.md) · [2.1 与 2.2 近景、摄影与重建](docs/Revision21.md) · [2.0 四季预设](docs/Revision20.md) · [建模程序](source/) · [Windows 渲染说明](docs/Windows.md) · [参考资料](docs/References.md) · [授权与署名](LICENSING.md)

2.3 版按实拍调整日新楼。入口上方的金属折板与蓝灰幕墙向两侧展开，右侧三列窄窗旁是竖排楼名。[新增冬季定帧机位](docs/Revision23.md#航拍与定帧)可从树隙看清门厅和右侧翼墙。

2.1 与 2.2 版精修中心馆、敬信楼和鼎新楼的近景，在南苑七加入车架和铺装封边，补齐北苑窗扇、清湖与晏湖护岸、五月花水渠及东门细部。[六个摄影机位](docs/Revision21.md#摄影取景)可配合四季预设单独渲染。

2.0 版依照校方实拍将鼎新楼中塔改为七开间，补足两翼窗扇和体育馆上悬窗。清湖、晏湖增设 18 盏庭院与草坪灯，南苑和北门补植 23 株花木。主场景保留夏日航线，[四季取景脚本](docs/Revision20.md#选择季节)可用于春花、秋色和冬季冰雪的离线渲染。

[1.8 版](docs/Revision18.md)与游戏共用校园几何。鼎新南阶两侧换成层枝油松与细叶乔木，清湖、晏湖各添一块刻字景石。北苑、南苑、文苑共 22 栋公寓的 41 处门廊加上魏碑体楼名。敬信楼北侧与王湘浩楼东侧补建入口，唐敖庆楼调整墙面与格栅。

鼎新楼南门的弧形车道接到柱廊，广场向南延伸至大草坪。镜头越过北苑坡地与球场高台后进入清湖，沿途可以看到人行道路缘、桥边跌水、新的法学楼入口和逸夫教学楼前庭。

## 打开工程

克隆完整仓库，用 Blender 5.3.1 打开 [JLU.blend](JLU.blend)。主文件直接读取同级 [assets/](assets/) 中的 25 张图像，路径均为相对路径。请保留文件夹结构。无需 Git LFS、额外插件或另行下载贴图，编辑时也不需要 Godot。若只想传输一个场景文件，可在 Blender 的“文件 → 外部数据”中打包资源，再另存副本。视频配乐仍由编码脚本从外部 WAV 读取。

这是非官方校园外景重建项目。想在校园里步行或骑行，可以前往 [Godot 游戏《JLU Campus》](https://github.com/ZhangKX5522/JLU-Summer-Game) 或 [下载免安装版](https://github.com/ZhangKX5522/JLU-Summer-Game/releases/latest)。本仓库保留原始建模程序、布局、摄影机动画与 Windows 渲染工具，不含渲染帧或游戏构建产物。

## Windows 快速开始

安装 [Blender](https://www.blender.org/download/) 5.3.1。合成视频时还需要支持 libx264 的 [FFmpeg](https://ffmpeg.org/download.html)。以下示例假定本仓库位于 D 盘的 JLU 文件夹中，请在命令提示符 cmd.exe 中运行。

```bat
cd /d D:\JLU\JLU-Campus-Blender
render.cmd check
render.cmd test 921
render.cmd all
encode.cmd
```

在 PowerShell 中使用 `Set-Location 'D:\JLU\JLU-Campus-Blender'`，脚本名前加 `.\`。在命令提示符中也可以跳过试帧，检查通过后执行 `render.cmd all && encode.cmd`。

- **检查**　核对活动摄影机、图片、输出目录、帧率及设备枚举。自动选择兼容 GPU，无可用后端时退回 CPU。
- **试帧**　全质量结果单独写入 tests。第 921 帧可检查湖面和体育馆。其他关键帧见下表。
- **正片**　frames 文件夹保留 16 位 RGB PNG。重新运行 all 时校验并跳过完整帧。分段可用 `render.cmd range 1 240`。图像序列压缩前约 140.1 GiB，实际用量随内容变化，建议连同视频及临时文件预留约 180 GiB。可先设 `set "JLU_OUTPUT=E:\JLU-Sunset"` 切换输出盘。
- **视频**　默认生成 JLU.mp4。另可运行 `encode.cmd prores` 输出 JLU.mov，或 `encode.cmd --silent` 另存无声版。配乐与现场感音效在编码阶段加入，Blender 时间线上没有音轨。带声版发布时请保留[钢琴采样署名](docs/Score.md)。

详见[设备选择、分段和续渲](docs/Windows.md)。若系统无法定位程序，先设置 BLENDER_EXE 和 FFMPEG_EXE。

## 试帧与时间线

| 帧号 | 场景 | 建议在目标机检查 |
|---:|---|---|
| 12、90 | 西北门、校名石 | 校名可读性、前景树冠遮挡 |
| 243、267 | 五星红旗、鼎新楼 | 织物高光、褶皱轮廓、屋面高光 |
| 602 | 田径场 | 蓝色跑道、看台阴影、转弯运动模糊 |
| 833、921 | 清湖、宋治平体育馆 | 波峰细节、悬挑下方的层次、树影 |
| 1041、1240、1419 | 敬信楼、南苑、日新楼 | 门厅与群楼尺度、窗玻璃反光 |
| 1482、1508、1541 | 逸夫图书馆、吕振羽楼、法学楼 | 远近关系与暖灰色石材 |
| 1631、1710、1939 | 匡亚明楼、王湘浩楼、逸夫教学楼 | 院落、条窗与屋面 |
| 2157、2255、2323 | 中心图书馆、第三教学楼、东荣大厦 | 图书馆桁架、阶梯教室、弧面反射 |
| 2600、2855 | 唐敖庆楼、五月花广场 | 蓝色玻璃、喷泉水柱与水滴 |
| 3443、3721 | 东门与回望 | 校名、斜阳、天空高光层次 |

## 文件与编辑

- [JLU.blend](JLU.blend) 为可直接打开的主工程。全程一台摄影机，使用 Cycles、AgX、动态模糊、最高 144 次采样、自适应阈值 0.015 与 OIDN 高质量降噪。帧范围为 1 至 3744。城市外围仅为地面和天际过渡。
- 在大纲视图中，00 为灯光和摄影机，01 至 13 为分区模型，14 开头的集合是共享网格的树木，15 为人物，16 为道路、台地、门厅与树池，17 为实景窗墙与灯具，18 为南苑及北门花木，19 为本版门厅、水岸与宿舍近景。若视口卡顿，可暂时关闭树木集合的眼睛图标，保留相机图标。
- 外景所需图像全部随仓库提供，楼名已转为几何，鼎新楼标语使用独立图像，旗帜、树梢和水面使用内置动画，无需下载素材、安装插件或烘焙模拟。assets 保留图像源文件、布局数据、[完整配乐](assets/score.wav)与钢琴采样。
- [source](source/) 保留原始分区建模程序，镜头由 flight.py 定义，太阳、空气透视和水纹见 environment.py，旗帜见 fabric.py。1.8 的地形与镜头高度修正、路网、楼宇和水景整合见 [upgrade18.py](source/upgrade18.py)。
- 如需重新生成主场景，请按[重建说明](docs/Revision21.md#核验与重建)使用 [tools/rebuild21.py](tools/rebuild21.py)，输出到全新目录。历史版本的 source/build.py 会覆盖同名文件，且不含 1.8 的校正。

## 核验范围

[建模资料及局限](docs/References.md)列出资料依据和估算部分。[相机轨迹](docs/camera.csv)逐帧记录位置、视向、焦距与横滚角。[几何报告](docs/validation.json)记录树位调整、分区、地形高差和摄影机至静态表面的最近距离。[地标视线记录](docs/sightlines.json)列出 24 个构图取样点在感光面的位置及附近射线首先碰到的网格。

仓库可在 macOS、Linux 等系统通过下列命令进行无渲染检查。请在仓库根目录运行，将 `blender` 换成本机可执行文件的路径。

```sh
blender -b --factory-startup --disable-autoexec JLU.blend --python-exit-code 1 -P tools/verify.py
```

[文件校验表](SHA256SUMS.txt)覆盖本版主场景、贴图、音频及脚本。校验原始文件可在 macOS 使用 `shasum -a 256 -c SHA256SUMS.txt`，Linux 使用 `sha256sum -c SHA256SUMS.txt`。编辑后相应文件的摘要会变化。

几何检查不能判断曝光、材质真实感、降噪闪烁、显存余量或最终编码效果。实际 Windows 设备与驱动需以试帧为准。

## 素材说明

[环境和纹理来源](docs/References.md)列出了 Poly Haven 的 CC0 素材。[配乐署名](docs/Score.md)说明了 Alexander Holm 的钢琴采样及 CC BY 3.0 许可。校名题字（含 `assets/insc.jpg`）、标识与第三方材料的权利归相应权利人。上述许可只适用于各自材料。

## 许可证

原创代码采用 [GPL-3.0-only](LICENSE)，原创模型和美术采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。第三方素材保留原许可。详见[授权范围与署名示例](LICENSING.md)。
