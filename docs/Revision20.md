# JLU Campus 2.0

[主场景](../JLU.blend)保留 156 秒夏日夕照航线，新增两组可编辑模型和四个 Cycles 静态季节预设。[Godot 游戏](https://github.com/ZhangKX5522/JLU-Summer-Game)在同一校园布局上提供实时漫游与摄影。两边沿用以西北门为局部原点的米制坐标，Blender 的 (X, Y, Z) 对应 Godot 的 (X, Z, −Y)。

## 实景核对

| 新增模型 | 实拍、数据及取舍 |
| --- | --- |
| 鼎新楼南北立面 | [校后勤处北面照片](https://hqc.jlu.edu.cn/info/1106/4531.htm)、[后勤服务集团南广场合影](https://hqserver.jlu.edu.cn/info/1021/11906.htm)与[南侧立面大图](https://hqserver.jlu.edu.cn/__local/3/98/DD/899322B51319A91CD55117E8773_ED93ACC1_62067.jpg)均显示中塔有七条竖向窗带。新窗墙覆盖旧版六列窗的芯体，保留原有门廊。两翼增加窄边窗扇、柱顶压石、檐下横梃和滴水。窗框宽度及压石进深依据照片比例估计。 |
| 宋治平体育馆 | [校新闻中心的建成报道](https://news.jlu.edu.cn/info/1021/48921.htm)与[面向馆名石的照片](https://news.jlu.edu.cn/__local/8/4F/4B/7B406D3C0E015F1269AEB233FD8_5E6F61FD_65E1B.jpg)可见部分窗扇向外挑出。在已有窗扇上增加上悬玻璃、撑杆及密封压条，另一端参照同栋可见立面，开合角度为固定估值。 |
| 两湖灯具 | [吉林大学的改造说明](https://www.jlu.edu.cn/info/1111/31858.htm)记载清湖环路有草坪灯、景观灯。[晏湖题石照片](https://www.jlu.edu.cn/__local/F/A8/26/2A187DAE4C9F9BA3CB7478AC015_A03812F0_1D8C1.jpg?e=.jpg)左侧有深色弯臂灯和太阳能板。沿现有草地与铺装边界布置 11 盏低灯和 7 盏庭院灯，灯位、数量、高度、色温为估计。 |
| 南苑和北门 | [2024 年义务植树报道](https://pco.jlu.edu.cn/info/1018/2378.htm)确认南苑七、八公寓西侧种有山杏、京桃和北美海棠。[董辰兴拍摄的北门小花园桃花](https://commons.wikimedia.org/wiki/File:吉林大学中心校区北门小花园桃花01.jpg)提供春季参考。依游戏 2.0 的草地净空选取 23 个树位，辅以 4.2 至 5.2 米株高。未获取逐株台账。 |

参考照片只用于比对。更早的路网、各地标与绿地范围见[参考资料](References.md)。[建模脚本](../source/facade20.py)把八个外景网格放入集合 17，共 52,278 个三角形。集合 18 以原有两种乔木网格实例化 23 株花木，与[游戏树位](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/game/nature/orchard.gd)共用平面位置。旧树位数据仍单独记录 6,590 株。游戏内的落叶、降水、荷花、水鸟、脚印与雪人等运行时效果单独实现。

## 选择季节

[季节脚本](../tools/season.py)在当前 Blender 进程内切换光线、材质和必要的几何。每次从未修改的主场景启动，不能在同一进程中叠加预设。默认的 `render.cmd` 继续使用夏季航线。下面的例子使用单独的渲染输出目录，避免与原有续渲帧混用。

```sh
JLU_SEASON=winter blender -b --factory-startup --disable-autoexec JLU.blend --python-exit-code 1 -P tools/season.py -o //tests/winter_#### -f 2855
```

在 Windows 命令提示符先运行 `set "JLU_SEASON=winter"`，再运行从 `blender` 开始的部分。用 `set "JLU_SEASON="` 清除设置。通过 `-f` 选择航线上的其它帧，预设不会写回主场景。

- `spring` 使用斜照晨光。南苑与北门花木增加五瓣花簇，保留叶片间的空隙和下部新叶。现有杨柳保留树形。
- `summer` 保留原摄影天空和动画。可用 243、267、921 帧查看旗台、鼎新与体育馆。
- `autumn` 调低太阳，树冠沿用每株独立的色差和透射，使用琥珀、金黄和铜红。可取 833、1041 帧查看湖景。
- `winter` 关闭四组喷泉和桥下飞沫，禁用三处湖面网格的动画位移，改用同一套冰面节点。落叶树保留枝干，去除一年生花卉。屋面、台阶、草坪与铺装按法线、位置和颗粒噪声落雪，保留柏油与道路标线。参考[校新闻中心的两湖初雪记录](https://news.jlu.edu.cn/info/1037/11604.htm)。此处以更冷的封冻期为情景。可取 2855 帧查看停喷广场。

季节预设服务于离线取景，光线时刻、残雪分布和树冠密度采用美术估算。部分乔木和地被仍为航拍简模。近距离视角、灯光曝光、景深和天气变化，以游戏实时渲染为准。

## 核验与重建

[校验报告](validation.json)与[地标视线](sightlines.json)覆盖 7,032 个对象、422 份网格、3,744 帧轨迹、24 处地标、主要入口与广场铺装。静态模型距摄影机最近约 4.32 米。四季均已在 Blender 5.3.1 中做小尺寸低采样 Cycles 试帧，试帧使用单独机位、关闭动态模糊和合成、裁掉 270 米外的树，未逐帧渲染全片。

若要从原工程重新生成，需保留本仓库的 [1.8 提交 e5507e0](https://github.com/ZhangKX5522/JLU-Campus-Blender/commit/e5507e062448cbb0ddc64871e6e04850bacb8645) 历史。安装 Blender 5.3.1、Git、Python 3 和 `zstd`，在本仓库根目录执行。输出目录须尚不存在。

```sh
python3 tools/rebuild20.py --blender blender --output ../Flight20
```

[重建工具](../tools/rebuild20.py)直接从 Git 读取旧场景与轨迹，核对文件摘要，执行[场景更新](../source/upgrade20.py)，重新打开校验后才输出。重新保存的 Blender 文件可能有不同的字节级摘要。重建 1.8 本身见[上版说明](Revision18.md)。

[游戏导出工具和验收方法](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/51506a7/references/architecture20.md)从已保存的模型读取集合 17、额外窗面坐标和灯罩中心。保留原有地形、碰撞和门口净宽。2.0 交付的 `game/facade/architect20.jlu` SHA-256 为 `b8ff01116840d6f2ac7985c9330be68be0d2e8ca7c11e377a625b3c83ea028c0`。
