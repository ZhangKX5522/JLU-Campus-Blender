# JLU Campus 2.1 与 2.2

主工程为 2.2 版，保留 [2.0](Revision20.md) 的四季预设和 156 秒夕照航线。集合 19 包含 16 个近景网格，可按地点单独编辑。[几何脚本](../source/facade21.py)使用原来各建筑的局部坐标，清湖水岸和寝室窗扇的位置从已建模型读取。各对象的 `reference` 自定义属性保留主要来源。

## 实景核对

- **中心图书馆**　[学校相册里的冬夜正门](https://www.jlu.edu.cn/info/1111/33782.htm)可见石阶、护栏和人工照明。[校方修缮介绍](https://hqc.jlu.edu.cn/info/1066/5000.htm)说明门厅和台阶曾经更新。[现场检查照片](https://hqc.jlu.edu.cn/info/1066/5270.htm)可见大面积玻璃隔断、浅色方柱、条形灯和浅色地面。沿既有两跑北阶补齐石板竖缝、踏面刻线、四组对开门的金属包边与拉手支座。参考[东面实拍](https://commons.wikimedia.org/wiki/File:Jilin_University_Library.jpg)，在玻璃转角上侧增加三角支撑，在相邻的黄色石墙补足凸出窄框、阳台分格和馆名左侧的凹槽。两侧对应不同的入口。
- **鼎新楼**　[北侧入口](https://hqc.jlu.edu.cn/info/1106/4531.htm)和[南门廊](https://hqserver.jlu.edu.cn/info/1021/11906.htm)可辨六根方柱、石板层次和背后玻璃门的位置。石柱、檐下分板及三组对开门分别沿用原网格的局部变换。位置与台阶、车道及题名共用原台地。室内纵深、灯头数量和色温为美术估算。
- **敬信楼**　对照[后勤处改造后的立面实拍](https://hqc.jlu.edu.cn/info/1066/5121.htm)，在已有砖墙与侧窗增设分格、深色窄窗、外机、格栅及墙面支架。[校新闻中心秋景](https://news.jlu.edu.cn/__local/F/E6/91/72FAEDDD8D464371BC9D81F538D_1E23CFAB_218D2.jpg)可见圆厅逐层水平分线与挑檐阴影。沿原椭圆弧的逐段弦线延伸，保留原弧厅和连廊。设备的分布与数量按可见部分估算。
- **清湖与晏湖**　[学校改造记录](https://www.jlu.edu.cn/info/1111/31858.htm)记载清湖为三层叠石护岸，晏湖设浅水植物区。[两湖照片](https://news.jlu.edu.cn/info/1306/53386.htm)可见清湖的水生植物与晏湖岸石。在南清湖靠题石一带补建三层错缝叠石，晏湖南岸采用更低的散石。石间补入草丛，叶梢与近水带分别建模。按[木栈道工程记录](https://hqc.jlu.edu.cn/info/1106/4529.htm)比照横板、护栏和收边，仅在既有北清湖栈道补入深浅端纹、紧固件及轻微磨痕。磨损程度为估计。
- **南苑与北苑**　[南苑七公寓修缮前后实拍](https://hqc.jlu.edu.cn/info/1106/4506.htm)及[低位车架](https://hqc.jlu.edu.cn/__local/1/BD/4D/C0100A6FF2A700D487D42D493B0_9F814A22_420B1.png)可辨灰色门廊、蓝灰窗帘及草地上的蓝黄车架。按现有步道宽度放置 13 个轮位，补齐门廊地砖的侧面。参考[北苑三、四公寓走访](https://adm.jlu.edu.cn/info/1434/29968.htm)与[寝室窗扇近照](https://sg.jlu.edu.cn/info/1402/18016.htm)，从已有朝外窗面提取窗宽，增加横向分格和少量帘影。颜色参考[同校宿舍照片](https://zsy.jlu.edu.cn/info/1068/12848.htm)，未取得逐窗记录。[住宿条件说明](https://news.jlu.edu.cn/info/1080/34833.htm)指出学生公寓很少设置阳台。[北苑三、四公寓设有室内晾衣间](https://news.jlu.edu.cn/info/1306/54565.htm)，南苑七照片另有晾晒棚。缺少准确位置和外墙晾晒依据，保留现有建筑形制。
- **五月花广场与东门**　参照[中轴水渠](https://news.jlu.edu.cn/__local/3/61/21/06C85B29A33ECDEABE09E104B31_36084DE5_16A16.jpg)，沿既有六段水面补建分段压顶、侧面水痕和金属喷头。对照[校歌碑台阶近景](https://news.jlu.edu.cn/__local/D/5C/7B/66156B53955D04701C3E95A7601_75B0CA98_12003.jpg)，按原石碑基座宽度错缝分石。[校新闻中心的东门航拍](https://news.jlu.edu.cn/__local/3/DA/CC/386011F3B322DCCA5E0BA94424C_F6F48C4D_1C1FD.jpg)可辨两排弧形门墙。按原有门洞的 16 处跨度延续压边、收口和板缝。原碑面浮雕沿用简化表现。

参考照片只供对照。各地点缺乏同期实测、点云和施工尺寸。喷头、设备、灯具、窗扇与石块的数量、间距、比例和位置有估算，特别是照片未覆盖的侧面和背面。建筑内部关闭。校图与前几版的取舍见[原始依据](References.md)。

## 摄影取景

[取景脚本](../tools/postcard21.py)提供六个独立机位。它在内存中复制摄影机，将焦点设为取景目标，关闭动态模糊，保留主航线的曲线。摄影机 80 米内与对焦点 46 米内的原有乔木共用同树型的精细网格，并移除供远景遮光的树冠体块。冬季沿用落叶预设。每张照片从未保存过预设的主场景开始。

```sh
JLU_PHOTO=qinghu JLU_SEASON=autumn blender -b --factory-startup --disable-autoexec JLU.blend --python-exit-code 1 -P tools/season.py -P tools/postcard21.py -f 1
```

在 Windows 命令提示符可先运行 `set "JLU_PHOTO=qinghu"` 和 `set "JLU_SEASON=autumn"`，再运行从 `blender` 开始的命令。选择 `spring`、`summer`、`autumn`、`winter` 中的一个季节。输出在 tests 目录，文件名含机位、季节和帧号。默认航拍命令不执行这两段脚本。

| JLU_PHOTO | 机位 | 36 毫米画幅下的焦距 |
| --- | --- | --- |
| library | 中心馆北阶与题名 | 24 mm |
| jingxin | 敬信楼弧厅 | 26 mm |
| dingxin | 鼎新楼南广场 | 30 mm |
| qinghu | 南清湖望向白膜亭 | 41 mm |
| nanyuan | 南苑七门旁车架 | 21 mm |
| mayflower | 五月花广场中轴 | 28 mm |

## 与游戏同步

[Godot 数据与核验命令](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/references/architecture21.md)覆盖 66,180 个三角形及 3 个灯位。游戏另将天光与校园反射、玻璃门内的视差、顶灯、可骑单车和岸草摆动接入实时系统。运行时声景与音乐分层使用，航拍片则保留[原配乐与环境声混音](Score.md)。Blender 中玻璃采用 Cycles 反射材质，岸草与车架为静态几何，未复刻游戏逻辑。

## 核验与重建

[校验报告](validation.json)记录 7,048 个对象、438 份网格和 2,817,575 个多边形。重新打开压缩模型后复验 25 张外部图像、3,744 帧航线、24 处地标视线、693 条铺地射线和 28 片门玻璃。航线离静态表面最近约 4.32 米。六个摄影机位已分别用 828 × 466、4 采样、关闭合成和剔除 270 米外乔木的低成本设置做 Cycles 试帧，未逐帧渲染整条航线。近景的绿篱、花盆和远处树冠仍有简化。

[重建工具](../tools/rebuild21.py)从 [2.0 提交 05c897f](https://github.com/ZhangKX5522/JLU-Campus-Blender/commit/05c897f1b3c0f2c973b887eadbbb7d9439b6a541) 提取原场景、校验记录和摄影机曲线，检查输入哈希，调用[升级脚本](../source/upgrade21.py)后压缩、重新打开并复核。请保留该提交的历史，并安装 Blender 5.3.1、Python 3、Git 与 Zstandard。在本仓库根目录运行以下命令，输出到尚不存在的目录。

```sh
python3 tools/rebuild21.py --blender blender --output ../Flight22
```

重新保存的 Blender 文件可能具有不同的字节级摘要。按[文件校验表](../SHA256SUMS.txt)检查发布的原始文件。
