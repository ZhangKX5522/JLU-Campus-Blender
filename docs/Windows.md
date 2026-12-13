# 在 Windows 上渲染吉林大学中心校区

克隆或完整解压仓库。请保留 `JLU.blend`、`assets`、`source`、`tools` 和两个命令脚本的相对位置。推荐使用与建模时相同的 **Blender 5.3.1**。脚本调用 Blender 自带的 Python，执行检查和渲染都无需另装 Python。合成视频时还需安装含 `libx264` 或 `prores_ks` 编码器的 [FFmpeg](https://ffmpeg.org/download.html)。

在 **命令提示符（cmd.exe）** 中进入有 `JLU.blend` 的目录。下文路径是示例。若使用 PowerShell，请在脚本文件名前加 `.\`，环境变量采用 `$env:BLENDER_EXE = 'D:\Blender\blender.exe'` 形式。

```bat
cd /d D:\JLU\JLU-Campus-Blender
render.cmd check
```

脚本优先使用 `BLENDER_EXE`，然后查找工程内 `blender\blender.exe`、同目录的 `blender.exe`、Blender Foundation 常规安装目录及 PATH。FFmpeg 依次从 `FFMPEG_EXE`、工程内 `ffmpeg.exe`、`tools\ffmpeg.exe`、`ffmpeg\bin\ffmpeg.exe` 和 PATH 查找。若需手动指定，在当前命令窗口先执行以下设置，路径应指向程序文件。

```bat
set "BLENDER_EXE=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "FFMPEG_EXE=D:\ffmpeg\bin\ffmpeg.exe"
```

## 建议工作顺序

| 命令 | 行为 |
|---|---|
| `render.cmd check` | 加载场景并检查摄影机、可见网格、外部图像、字体、链接库、设备枚举和输出位置。显示总帧数、片长与磁盘空间。不会调用渲染器。 |
| `render.cmd test 100` | 用正片参数仅渲染第 100 帧，写入 `tests\JLU_000100.png`。同编号测试帧会更新，正片目录不受影响。 |
| `render.cmd all` | 处理第 1 帧到当前场景的结束帧，写入 `frames\JLU_000001.png` 等文件。可中止后重跑。 |
| `render.cmd range 1 240` | 仅处理第 1 至第 240 帧，包括两端。下一段从 241 开始。 |
| `encode.cmd` | 校验全部正片后输出 `JLU.mp4`，H.264、CRF 15、8 位 4:2:0、24 fps、AAC 256 kb/s 立体声。 |
| `encode.cmd prores` | 输出 `JLU.mov`，ProRes 422 HQ、10 位 4:2:2、24 fps、PCM 16 位立体声。需要更多磁盘空间。 |
| `encode.cmd --silent` | 另存无声的 `JLU-silent.mp4`。如需无声的 `JLU-silent.mov`，执行 `encode.cmd prores --silent`。 |

默认视频随附完整的钢琴配乐与环境声。音轨预先写入 `assets\score.wav`，共 156 秒，对应 3,744 帧。编码时直接使用该文件，无需运行合成脚本或安装音乐软件。带声版本的钢琴采样采用 CC BY 3.0 许可，发布时请保留[音轨说明和署名](Score.md)中的采样来源与许可链接。音轨在合成视频时加入，Blender 时间线不包含音频。

直接执行 `render.cmd` 也只做检查。输出以工程目录为根，可以先执行 `set "JLU_OUTPUT=E:\JLU_Sunset"` 改用其他磁盘。请在后续渲染和编码命令中保持相同的输出根目录。脚本默认保留已有视频，确认要替换时执行 `encode.cmd --overwrite` 或 `encode.cmd prores --overwrite`。

正式帧与试帧统一使用 Cycles、3840 × 1744、24 帧／秒、16 位 RGB PNG、每像素上限 144 个采样、自适应阈值 0.015，使用 Open Image Denoise 高质量降噪。渲染参数只在命令进程内应用，不回写工程。保留原始 PNG 供后期使用。视频输出使用 BT.709 矩阵和视频电平，播放器与 Blender 的色彩管理可能造成显示差异。

## 选择设备

默认 `AUTO` 按 OPTIX、CUDA、HIP、ONEAPI 的顺序查找能被 Cycles 枚举的 GPU，首个可用后端下的所有 GPU 一起工作。未检测到支持的设备时使用 CPU。后端与设备号可以在命令行指定，也可在新开渲染进程前设置 `JLU_DEVICE`。命令行参数优先。

```bat
render.cmd check --device OPTIX
render.cmd test 100 --device OPTIX:0
render.cmd range 1 240 --device HIP
set "JLU_DEVICE=CPU"
render.cmd all
```

设备号从 0 开始，以检查命令列出的编号为准。显式指定的设备不可用时会报告错误。检查只做适配器枚举，显存、驱动编译和实际成像需要用测试帧确认。若出现显存不足，先用 `set "JLU_PERSISTENT=0"` 关闭帧间缓存再试，或选择 `--device CPU`。使用 `set "JLU_DEVICE="` 恢复自动选择。

## 续渲与分段

- `all` 和 `range` 会逐帧读取已有文件，核对 PNG 签名、尺寸、位深、颜色类型、数据块 CRC、解压后的行长度、滤波标记与结束块。完整的正片会跳过。新帧先写入同目录的临时文件，校验通过后才替换正式文件。中断后留下的 `.part.png` 文件不参与合成。
- 正片目录中的 `JLU_settings.json` 记录工程指纹和渲染参数。请在多台电脑上使用相同版本的工程和帧设置，将不同的、不重叠的帧段汇入同一 `frames` 目录。若改动工程或替换贴图，建议另设输出目录，避免不同版本混合。指纹包含工程文件及 assets 目录内的 JPG、HDR 图像。
- `encode.cmd` 只读取正片目录，再次核验从第 1 帧到结束帧的全部 PNG。遇到缺帧或损坏帧会停止并打印帧号。执行 `render.cmd all` 补齐后再编码。检查完整 PNG 需要读取并解压文件，机械硬盘上可能耗时较长。
- 如果在另一个批处理文件中串联命令，请使用 `call render.cmd all && call encode.cmd`。脚本返回非零代码表示失败。请核对控制台首个报错，特别是 Blender 版本、资源路径、GPU 驱动和目标磁盘空间。

实现参照 [Blender 的渲染操作接口](https://docs.blender.org/api/main/bpy.ops.render.html) 和 [FFmpeg 的 image2 序列输入说明](https://ffmpeg.org/ffmpeg-formats.html#image2-1)。
