# 2.3　日新楼

## 如何从照片判断立面

- [吉林大学图库，2016 年 7 月](https://pic.jlu.edu.cn/_mediafile/tuku/2016/07/07/2nn1icnhm1.jpg)拍到日新楼转角。朝入口看，竖排楼名落在右侧浅色墙上，每字相隔约一层。旁边是三道窄长的窗带、向外支起的上悬窗和错缝浅石板。
- [2019 年开学季校区攻略中的正面仰拍](https://5b0988e595225.cdn.sohucs.com/images/20190824/1a3b560de69c4a319a8b092288fb81a8.jpeg)清楚显示深色玻璃、直肋与折肋交错的凸出金属板、横屏和红门楣。主屏提取照片中的校名、楼名、暖红底和左侧色条，去掉有时效的迎新标语。
- [2023 年入口近照](https://x0.ifengimg.com/res/2023/2812A8D89C40CAF78193FF1B44AC81A40A9662BF_size62_w720_h540.jpg)显示门洞宽度接近屏幕宽度，屏幕宽高比约 3 比 1。两侧店招采用深色底、浅字、细亮边和红条。只保留食物品类，屏幕与店招均作简化。不同年份的屏幕和店面确实有变化，游戏没有复原某个特定日期的租户及广告。

地理定位、60.4 × 87.8 米的主体、屋面采光拱和四处门位均沿用原校园模型。立面造型取自上述实拍，进退尺寸、板缝间距、色值及折板数量依据照片透视估计。照片覆盖不到的侧面沿用旧模型开间并统一用材，侧屏简写楼名。建筑外部可游览，未制作室内。

## 航拍与定帧

[场景校验记录](validation.json)包含 7,048 个对象、438 份网格和 2,811,180 个独立网格多边形。日新楼由原来的 46,529 个三角面减至 37,615 个，保留原对象及摄影机航线。重开压缩工程后已检查外部贴图、航线、视线、楼名高度和折板数量，并用下方的冬景机位完成 828 × 466、4 采样的 Cycles 试帧。试帧关闭合成，隐藏 240 米外的树，未重渲整条航线。

[定帧工具](../tools/postcard21.py)新增 `rixin` 机位。相机位于 (−321.4, 974, 2.4)，指向 (−330.9, 953, 10)，21 毫米，f/5.6。冬季落叶后容易同时看到竖排楼名与门厅。下面的命令使用主场景原画幅和采样设置。

```sh
JLU_SEASON=winter JLU_PHOTO=rixin blender --factory-startup -b JLU.blend --disable-autoexec --python-exit-code 1 -P tools/season.py -P tools/postcard21.py -f 1
```

## 重建

[日新楼脚本](../source/rixin23.py)由本工程和[游戏烘焙器](https://github.com/ZhangKX5522/JLU-Summer-Game/blob/master/tools/extract.py)共同使用。直接打开成品只需要本仓库及其贴图。若要从 [2.2 工程](https://github.com/ZhangKX5522/JLU-Campus-Blender/commit/8c30c1143b05029e25488702303421d916f10579)重建，请保留对应 Git 历史、Blender 5.3.1、Python 3 和 Zstandard。重建时读取同级游戏仓库中的 `tools/typeface/MaShanZheng-Regular.ttf`，将文字转成面片，成品不依赖外部字体。游戏仓库若在其他位置，可用 `JLU_GAME` 指定路径。

```sh
python3 tools/rebuild23.py --blender blender --output ../Flight23
```

输出目录须事先不存在。[重建程序](../tools/rebuild23.py)校验 2.2 工程摘要后，调用[升级脚本](../source/upgrade23.py)替换日新楼的网格，压缩并重开模型检查。原始发布文件的摘要见[文件校验表](../SHA256SUMS.txt)。
