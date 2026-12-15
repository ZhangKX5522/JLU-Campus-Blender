# 2.8　无人机航线与校界

[校界工具](../tools/boundary28.py)把游戏中的校界、导流起点、外沿及现有摄影机航线叠放在同一张俯视图里，供调整机位和检查出入口使用。打开后可在大纲视图内单独开关“2.8 · 校界与无人机航线”集合。集合只在当前会话创建，不参与渲染。主文件仍保留 2.7 的建筑、路网与摄影机动画。

在建模仓根目录运行以下命令。进入 Blender 后用小键盘 7 切到顶视图，按 Home 查看全场。三条闭合线位于 XY 平面，摄影机轨迹保留实际高度。校界处的连接线用来计算距离，校门开口仍然可通行。

```sh
blender JLU.blend --python tools/boundary28.py
```

## 读图

- **校界** 沿 [2.7 围栏](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/tools/perimeter27.py)逐段描出 61 条边。西北门沿门房连线闭合，前进大街一段接到 [原有东门围栏](../source/landscape.py)，北苑东侧保留折角。坐标单位为米，Blender 的 `(x, y, z)` 对应 Godot 的 `(x, z, -y)`。校墙和临街体量的取材见[校界放样说明](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/perimeter27.md)。
- **导流开始** 距校界外侧 32 米。在此之前游戏不干预移动速度，校门及街口可以自由取景。继续向外时，游戏逐步削弱外向速度，正对边界的路线会向右弯，玩家仍能主动侧移、转向、悬停。
- **外沿** 距校界外侧 72.5 米。用于处理碰撞滑动等意外位移。两条外扩线按平面最近距离构造，折角以弦线近似。32 米与 72.5 米均为游戏参数。
- **摄影机轨迹** 从 [camera.csv](camera.csv) 读取 3,744 帧原始机位。其中 519 帧位于导流区，最远处为东门回望的第 3,744 帧，距校界约 72.0 米。此检查验证位置范围，不模拟游戏中的操控和碰撞。

## 校验与同步

单独检查本仓的轮廓偏移量、弧线中点误差及航线范围只需 Python 3。提供游戏仓路径后，还会核对实体围墙端点、[游戏常量](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/game/world/campus_boundary.gd)和建模数据是否一致。

```sh
python3 tools/boundary28.py
python3 tools/boundary28.py --game ../JLU-Summer-Game
```

如校界有变，先核对游戏仓内的围墙与运行时轮廓，再在装有 Shapely 2.1 或以上版本的环境中执行下面的同步命令。命令只重写 [boundary28.json](../assets/boundary28.json)。外扩线只用于编辑器显示，游戏逐段计算精确距离。

```sh
python3 tools/boundary28.py --game ../JLU-Summer-Game --sync
```
