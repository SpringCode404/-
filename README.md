# 小霸王经典黑白方块游戏机

<div align="center">

**🏆 仓库名：小霸王经典黑白方块游戏机**

一台复刻经典"砖块游戏机 / 小霸王掌机"的复古掌机模拟器 · **单文件 Python 实现**

</div>

![screenshot](screenshots/menu.png)

## ✨ 特性

- 🎮 **3 款经典游戏**：俄罗斯方块 / 贪吃蛇 / 打砖块
- 🎨 **3 套机身皮肤**：中国红 / 宝石蓝 / 日落黄
- 🎵 **33 首真实 MP3 古典音乐**（流式播放，零内存负担）
- 🀄 **抗中文输入法**（用物理按键轮询 + 5x7 自绘点阵字体）
- 💾 **便携存档**（save.dat 跟随 exe 走，U盘即插即玩）
- ⌨️ **丰富键位**：方向键/J/L/K/数字 1-6 全映射
- 🔇 **音效/BGM 独立开关**（数字键 4 和 5）
- 🪟 **零依赖单文件**：除了 `pygame`，源码就一个 `subor.py`

## 📂 目录结构

```
Game/
├── subor.py              # 所有源码（~1300 行单文件）
├── README.md             # 本文件
├── LICENSE                # MIT 许可证
├── requirements.txt       # Python 依赖
├── .gitignore
├── screenshots/           # 截图
├── dist/                  # 打包好的绿色 EXE
│   ├── 小霸王经典黑白方块游戏机.exe
│   ├── 使用说明.txt
│   ├── save.dat
│   └── music/             # 33 首 MP3 背景音乐
├── source/                # 原始素材（MP4 源视频 + 临时 MP3）
└── save.dat               # 运行生成的记忆文件
```

## 🚀 运行方式

### 方式 1：直接运行打包好的 EXE（推荐）

前往 [Releases](../../releases) 下载 `小霸王经典黑白方块游戏机.zip` 解压后双击 `小霸王经典黑白方块游戏机.exe` 即可：

- ✅ 不需要 Python 环境
- ✅ 不需要安装任何东西
- ✅ 整个文件夹拷到 U盘 就能在任何电脑上玩
- ✅ 记忆文件 `save.dat` 跟着 exe 走

### 方式 2：从源码运行

需要 Python 3.10+ 和 pygame：

```bash
pip install -r requirements.txt
python subor.py
```

## 🎮 玩法

- **方向键/WASD**：移动 / 菜单选择
- **J 键**（或 ↑ 上键）：A 按钮 - 旋转 / 确定
- **L 键**（或 X 键）：B 按钮 - 硬降 / 特殊
- **K 键**（或 ↓ / S 键任一）：加速（按住 3 倍速）
- **回车/空格**：开始 / 暂停
- **1 键**：换机身皮肤（中国红 → 宝石蓝 → 日落黄）
- **2 键**：切换音乐 顺序/随机
- **3 键**：返回主菜单
- **4 键**：开 / 关 音效
- **5 键**：开 / 关 BGM
- **6 键**：手动切换到下一首 BGM

详细游戏规则见 [`dist/使用说明.txt`](dist/使用说明.txt)。

## 🏗️ 架构亮点

### 单文件怎么组织 ~1300 行代码？

```python
# 1. 常量（分辨率、颜色、皮肤）
COLS, ROWS = 10, 20
SKINS = [...]

# 2. 工具（5x7 点阵字体、音效合成）
class Sound: ...  # 程序合成方波/三角波音效
def draw_text(surf, s, x, y, scale, color): ...

# 3. 输入（get_pressed 轮询，绕开 KEYDOWN 事件，免疫 IME）
class Input: ...

# 4. 游戏基类
class Game: ...  # draw_grid/handle/update 抽象

# 5. 三个游戏
class Tetris(Game): ...
class Snake(Game): ...
class Breakout(Game): ...

# 6. 音乐系统（流式 BGM）
class Music: ...  # 用 pygame.mixer.music 边读边播

# 7. 主机模拟（按钮排布、绘制、主循环）
class Console: ...
```

### 关键技术点

- **抗中文输入法**：用 `pygame.key.get_pressed()` 每帧轮询物理按键，绕过 KEYDOWN 事件 → IME 拦截不到
- **便携存档**：`save.dat` 写在程序目录而非系统目录，U盘带着走
- **流式 BGM**：`pygame.mixer.music.load()` 边读边解码，33 首 MP3 不占一字节内存
- **延迟加载 + 后台预加载**（已被流式替代，启动 0 延迟）
- **砖块 LCD 视觉**：`10x20` 主屏 + `118px` 信息栏，全部用 `Surface` 自绘
- **连击飘字**：消行时屏幕中央显示 "+10"/"X3 连击"/"TETRIS!" 并向上飘动 0.6s

## 🎵 BGM 曲库

33 首真实的 8-bit 古典音乐混音（来自经典游戏机风格），全部用 `ffmpeg` 从一段 1 小时 MP4 自动分割成独立 MP3，存放在 `dist/music/track_01.mp3` ~ `track_33.mp3`。**用户可以替换为自己的 MP3**（保留文件名即可），程序会按文件名顺序循环播放。

## 🛠️ 自定义

- **改皮肤**：编辑 `subor.py` 顶部的 `SKINS` 字典
- **改键位**：编辑 `VK_MAP` 列表
- **加游戏**：实现 `class YourGame(Game)`，加入 `GAME_LIST`
- **加BGM**：把 mp3 改名 `track_NN.mp3` 放进 `dist/music/`

## 📜 许可证

[MIT License](LICENSE) - 自由使用、修改、商用。

## 🙏 致谢

- **作者**：萌萌（微信：SpringCode）
- **BGM 素材**：8-Bit 古典音乐混音
- **灵感**：童年时的小霸王学习机

---

如果觉得有意思，欢迎 ⭐ Star / Fork / 提 Issue！