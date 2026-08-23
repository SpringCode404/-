# -*- coding: utf-8 -*-
"""
小霸王经典黑白方块游戏机
- 复刻经典"砖块游戏机 / 小霸王掌机"外观（红/蓝/黄三色机身）
- 内置3款完整可玩经典游戏：俄罗斯方块、贪吃蛇、打砖块
- 存档写入程序同目录 save.dat（绿色便携：放U盘里数据跟着走）
- 跨平台：Windows / macOS / Linux（需 Python + pygame）
- 按键输入用 pygame.key.get_pressed() 轮询，不依赖 KEYDOWN 事件，
  中文/英文输入法、IME 全部旁路，键直达游戏
"""
import os, sys, json, math, random, array
import pygame

# ============== 基本常量 ==============
COLS, ROWS = 10, 20
CELL = 22
HUD_W = 118
LCD_PAD = 10
LCD_W = LCD_PAD*2 + COLS*CELL + HUD_W
LCD_H = LCD_PAD*2 + ROWS*CELL

WIN_W = 560
_BEZEL_W = LCD_W + 24
_BEZEL_H = LCD_H + 46
BEZEL = pygame.Rect((WIN_W - _BEZEL_W)//2, 214, _BEZEL_W, _BEZEL_H)   # 屏幕继续下移，彻底拉开与铭牌/标题的间距
LCD_RECT = pygame.Rect(BEZEL.x + 12, BEZEL.y + 34, LCD_W, LCD_H)
WIN_H = BEZEL.bottom + 260

LCD_BG   = (155, 188, 15)
LCD_DARK = (15, 56, 15)
LCD_MID  = (48, 98, 48)
LCD_LIT  = (15, 56, 15)
LCD_OFF  = (139, 172, 15)

SKINS = [
    {"name": "中国红",
     "shell_hi": (240, 74, 90), "shell": (214, 45, 62), "shell_lo": (170, 28, 44), "shell_ed": (120, 18, 30),
     "bezel": (58, 20, 28), "btn": (250, 205, 40), "btn_d": (200, 155, 20), "btn_ed": (160, 110, 10),
     "title": (255, 220, 120), "tip": (255, 205, 205)},
    {"name": "宝石蓝",
     "shell_hi": (70, 120, 235), "shell": (43, 95, 214), "shell_lo": (28, 62, 165), "shell_ed": (16, 40, 110),
     "bezel": (18, 28, 58), "btn": (250, 205, 40), "btn_d": (200, 155, 20), "btn_ed": (160, 110, 10),
     "title": (190, 225, 255), "tip": (200, 220, 255)},
    {"name": "日落黄",
     "shell_hi": (250, 190, 70), "shell": (240, 165, 45), "shell_lo": (205, 125, 25), "shell_ed": (150, 88, 12),
     "bezel": (70, 42, 12), "btn": (205, 45, 55), "btn_d": (160, 30, 40), "btn_ed": (110, 18, 26),
     "title": (255, 250, 220), "tip": (255, 240, 210)},
]

APP_NAME = "小霸王经典复古掌机"

VK_MAP = [
    (pygame.K_UP, "up"), (pygame.K_w, "up"),
    (pygame.K_DOWN, "down"), (pygame.K_s, "down"),
    (pygame.K_LEFT, "left"), (pygame.K_a, "left"),
    (pygame.K_RIGHT, "right"), (pygame.K_d, "right"),
    (pygame.K_j, "a"), (pygame.K_z, "a"),
    (pygame.K_l, "b"), (pygame.K_x, "b"),
    (pygame.K_k, "turbo"),
    (pygame.K_1, "skin"),
    (pygame.K_2, "mplay"),
    (pygame.K_3, "select"),
    (pygame.K_4, "effect"),
    (pygame.K_5, "music"),
    (pygame.K_6, "nextsong"),
    (pygame.K_RETURN, "start"), (pygame.K_SPACE, "start"),
]

# ============== 存档（程序同目录，便携） ==============
def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

SAVE_PATH = os.path.join(app_dir(), "save.dat")

def load_save():
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def write_save(data):
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

# ============== 5x7 点阵字体 ==============
_FONT = {
 'A':["01110","10001","11111","10001","10001","10001","00000"],
 'B':["11110","10001","11110","10001","10001","11110","00000"],
 'C':["01111","10000","10000","10000","10000","01111","00000"],
 'D':["11110","10001","10001","10001","10001","11110","00000"],
 'E':["11111","10000","11110","10000","10000","11111","00000"],
 'F':["11111","10000","11110","10000","10000","10000","00000"],
 'G':["01111","10000","10111","10001","10001","01111","00000"],
 'H':["10001","10001","11111","10001","10001","10001","00000"],
 'I':["11111","00100","00100","00100","00100","11111","00000"],
 'J':["00111","00010","00010","00010","10010","01100","00000"],
 'K':["10001","10010","11100","11100","10010","10001","00000"],
 'L':["10000","10000","10000","10000","10000","11111","00000"],
 'M':["10001","11011","10101","10001","10001","10001","00000"],
 'N':["10001","11001","10101","10011","10001","10001","00000"],
 'O':["01110","10001","10001","10001","10001","01110","00000"],
 'P':["11110","10001","10001","11110","10000","10000","00000"],
 'Q':["01110","10001","10001","10101","10010","01101","00000"],
 'R':["11110","10001","10001","11110","10100","10010","00000"],
 'S':["01111","10000","01110","00001","00001","11110","00000"],
 'T':["11111","00100","00100","00100","00100","00100","00000"],
 'U':["10001","10001","10001","10001","10001","01110","00000"],
 'V':["10001","10001","10001","10001","01010","00100","00000"],
 'W':["10001","10001","10101","10101","10101","01010","00000"],
 'X':["10001","01010","00100","00100","01010","10001","00000"],
 'Y':["10001","01010","00100","00100","00100","00100","00000"],
 'Z':["11111","00010","00100","01000","10000","11111","00000"],
 '0':["01110","10011","10101","11001","10001","01110","00000"],
 '1':["00100","01100","00100","00100","00100","01110","00000"],
 '2':["01110","10001","00001","00110","01000","11111","00000"],
 '3':["11110","00001","00110","00001","00001","11110","00000"],
 '4':["00010","00110","01010","11111","00010","00010","00000"],
 '5':["11111","10000","11110","00001","00001","11110","00000"],
 '6':["00110","01000","11110","10001","10001","01110","00000"],
 '7':["11111","00001","00010","00100","01000","01000","00000"],
 '8':["01110","10001","01110","10001","10001","01110","00000"],
 '9':["01110","10001","01111","00001","00010","01100","00000"],
 ' ':"00000 00000 00000 00000 00000 00000 00000".split(),
 '-':"00000 00000 11111 00000 00000 00000 00000".split(),
 '+':"00000 00100 01110 00100 00000 00000 00000".split(),
 '.':"00000 00000 00000 00000 00000 01100 01100".split(),
 ':':"00000 00100 00000 00100 00000 00000 00000".split(),
 '!':"00100 00100 00100 00100 00000 00100 00000".split(),
 '>':"00100 00010 11111 00010 00100 00000 00000".split(),
 '<':"00100 01000 11111 01000 00100 00000 00000".split(),
 '/':"00001 00010 00100 01000 10000 00000 00000".split(),
 '=':"00000 11111 00000 11111 00000 00000 00000".split(),
 '*':"00000 10101 01110 11111 01110 10101 00000".split(),
}
FONT = {}
for _k, _v in _FONT.items():
    FONT[_k] = _v

def text_width(s, scale=2):
    return len(s) * 6 * scale - scale

def draw_text(surf, s, x, y, scale=2, color=LCD_DARK):
    s = str(s).upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == '1':
                    pygame.draw.rect(surf, color, (cx + c*scale, y + r*scale, scale, scale))
        cx += 6 * scale

def draw_text_c(surf, s, cx, y, scale=2, color=LCD_DARK):
    draw_text(surf, s, cx - text_width(s, scale)//2, y, scale, color)

# ============== 音效合成 ==============
class Sound:
    def __init__(self):
        self.ok = False
        self.enabled = True
        self.cache = {}
        try:
            pygame.mixer.pre_init(44100, -16, 1, 512)
            pygame.mixer.init()
            self.rate = 44100
            self.ok = True
        except Exception:
            self.ok = False

    def _tone(self, freq, ms, vol=0.4, kind="square"):
        if not self.ok:
            return None
        key = (int(freq), int(ms), kind)
        if key in self.cache:
            return self.cache[key]
        n = int(self.rate * ms / 1000.0)
        buf = array.array('h')
        two_pi = 2.0 * math.pi
        for i in range(n):
            t = i / self.rate
            env = 1.0 - (i / n)
            if kind == "square":
                v = 1.0 if math.sin(two_pi * freq * t) >= 0 else -1.0
            elif kind == "tri":
                v = 2.0 * abs(2.0 * ((freq * t) % 1.0) - 1.0) - 1.0
            else:
                v = math.sin(two_pi * freq * t)
            buf.append(int(32767 * vol * env * v))
        try:
            snd = pygame.mixer.Sound(buffer=buf.tobytes())
        except Exception:
            snd = None
        self.cache[key] = snd
        return snd

    def play(self, name):
        if not (self.ok and self.enabled):
            return
        seq = {
            "move":   [(300, 25, "square", .25)],
            "rotate": [(480, 35, "square", .30)],
            "lock":   [(180, 45, "square", .35)],
            "clear":  [(620, 60, "square", .4), (880, 90, "square", .4)],
            "tetris": [(520, 50, "square", .4), (660, 50, "square", .4), (880, 110, "square", .45)],
            "eat":    [(700, 45, "square", .35)],
            "shoot":  [(950, 40, "square", .22)],
            "hit":    [(150, 70, "tri", .4)],
            "level":  [(523, 60, "square", .4), (784, 90, "square", .4)],
            "over":   [(392, 120, "tri", .4), (311, 140, "tri", .4), (233, 200, "tri", .4)],
            "select": [(440, 35, "square", .3)],
            "start":  [(523, 70, "square", .4), (659, 70, "square", .4), (784, 110, "square", .45)],
            "pause":  [(660, 50, "square", .3), (520, 60, "square", .3)],
            "point":  [(880, 40, "square", .3)],
            "skin":   [(660, 60, "square", .4), (990, 80, "square", .45)],
        }.get(name, [])
        for f, ms, kind, vol in seq:
            s = self._tone(f, ms, vol, kind)
            if s:
                try:
                    s.set_volume(vol)
                    s.play()
                except Exception:
                    pass

# ============== BGM：用 pygame.mixer.music 流式播放 music/ 目录的 MP3 曲目 ==============
# 不一次性把整张专辑解码到内存（33 首 4100 秒会占 350MB 内存），而是用
# SDL_mixer 自带的 mp3 decoder 边读边播。启动 0 延迟、内存几乎不增。
# 切歌也是流式 load+play，内存只占当前播放一首的缓冲。
import glob

class Music:
    """流式播放 music/ 目录的 MP3 曲目作为 BGM，顺序/随机播放，播完自动切下一首。
    使用 pygame.mixer.music（流式），不预加载整张专辑，0 启动延迟。"""
    TRACK_DIR_NAME = "music"
    TRACK_PATTERN  = "track_*.mp3"
    VOLUME = 0.55            # BGM 整体音量（0~1）

    def _find_music_dir(self):
        """找到 music/ 目录路径：exe/script 同级下。"""
        base = app_dir()
        d = os.path.join(base, self.TRACK_DIR_NAME)
        if os.path.isdir(d):
            return d
        return None

    def __init__(self, sound):
        self.sound = sound
        self.ok = sound.ok
        self.enabled = True
        self.mode = "seq"
        self.files = []        # list[str]  MP3 全路径
        self.names = []        # list[str]  文件名（basename）
        self.idx = 0
        self.current = -1     # -1 = 未在播
        # 扫描曲目（仅枚举文件名，毫秒级）
        if self.ok:
            self._scan_files()
        # 调整流式 BGM 的音量
        if self.ok:
            try:
                pygame.mixer.music.set_volume(self.VOLUME)
            except Exception:
                pass

    def _scan_files(self):
        d = self._find_music_dir()
        if d is None:
            print(f"[BGM] 未找到 {self.TRACK_DIR_NAME}/ 目录（应在 exe 同级），无背景音乐")
            return
        self.files = sorted(glob.glob(os.path.join(d, self.TRACK_PATTERN)))
        self.names = [os.path.basename(f) for f in self.files]
        print(f"[BGM] 找到 {len(self.files)} 首曲目在 {d}")

    def loaded_count(self):
        """流式模式无需预加载，'已加载'等同于曲目总数。"""
        return len(self.files)

    def total_count(self):
        return len(self.files)

    def start(self):
        """进入菜单/游戏时调用，若还没播则播第 0 首。"""
        if self.ok and self.enabled and self.files and self.current < 0:
            self._play(self.idx)

    def _play(self, i):
        """流式加载并播放第 i 首（边读边解码，不全量加载）。"""
        if not self.files or not self.ok:
            return
        i = i % len(self.files)
        self.idx = i
        try:
            pygame.mixer.music.load(self.files[i])
            pygame.mixer.music.play(loops=0)
            pygame.mixer.music.set_volume(self.VOLUME)
            self.current = i
        except Exception as e:
            print(f"[BGM] 播放失败 {self.files[i]}: {e}")
            self.current = -1

    def update(self):
        """每帧检查：当前歌播完则切下一首。"""
        if not (self.ok and self.enabled and self.files and self.current >= 0):
            return
        if not pygame.mixer.music.get_busy():
            # 当前歌已结束
            self.next()

    def next(self):
        """手动切下一首（按 6 键 / 自动播完都走这里）。"""
        if not self.files or not self.ok:
            return
        if self.mode == "random":
            self.idx = random.randrange(len(self.files))
        else:
            self.idx = (self.idx + 1) % len(self.files)
        self._play(self.idx)

    def toggle_mode(self):
        self.mode = "random" if self.mode == "seq" else "seq"
        return self.mode

    def play(self, _unused=None):
        self.start()

    def stop(self):
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self.current = -1

    def toggle(self):
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop()

# ============== 砖块单元渲染 ==============
def make_cell(lit, size):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    p = max(1, size // 11)
    if lit:
        s.fill(LCD_LIT)
        pygame.draw.rect(s, (120, 150, 60), (p, p, size-2*p, size-2*p))
        pygame.draw.rect(s, LCD_LIT, (p*2, p*2, size-4*p, size-4*p))
    else:
        s.fill(LCD_OFF)
        pygame.draw.rect(s, (146, 178, 30), (p, p, size-2*p, size-2*p))
    return s

# ============== 输入 ==============
class Input:
    def __init__(self):
        self.held = set()
        self.pressed = set()
        self.repeat = {}
        self.das = 0.16
        self.arr = 0.045

    def down(self, k):
        if k not in self.held:
            self.pressed.add(k)
        self.held.add(k)
        if k in ("left", "right"):
            self.repeat[k] = -self.das

    def up(self, k):
        self.held.discard(k)
        self.repeat.pop(k, None)

    def just(self, k):
        if k in self.pressed:
            self.pressed.discard(k)
            return True
        return False

    def update(self, dt, on_repeat):
        for k in list(self.repeat):
            self.repeat[k] += dt
            if self.repeat[k] >= self.arr:
                self.repeat[k] -= self.arr
                on_repeat(k)

    def clear(self):
        self.pressed.clear()

# ============== 游戏基类 ==============
class Game:
    name = "GAME"
    def __init__(self, ctx):
        self.ctx = ctx
        self.over = False
        self.paused = False
    def handle(self, inp, dt): ...
    def update(self, dt): ...
    def draw_grid(self, grid): ...
    def next_cells(self):
        return None

def gset(grid, x, y, v=1):
    if 0 <= x < COLS and 0 <= y < ROWS:
        grid[y][x] = v

# ============== 游戏1：俄罗斯方块 ==============
SHAPES = [
    [[1,1,1,1]],
    [[1,1],[1,1]],
    [[0,1,0],[1,1,1]],
    [[1,0,0],[1,1,1]],
    [[0,0,1],[1,1,1]],
    [[0,1,1],[1,1,0]],
    [[1,1,0],[0,1,1]],
]

class Tetris(Game):
    name = "TETRIS"
    def __init__(self, ctx):
        super().__init__(ctx)
        self.board = [[0]*COLS for _ in range(ROWS)]
        self.cur = None
        self.nxt = random.choice(SHAPES)
        self.px = self.py = 0
        self.score = 0
        self.level = 1
        self.lines = 0
        self.combo = 0              # 最近一次消除的行数（用于飘字）
        self.combo_t = 0.0          # 飘字剩余秒数
        self.last_gain = 0          # 最近一次得分（飘字内容）
        self.acc = 0.0
        self.speed = 30
        self.soft = False
        self.spawn()

    def spawn(self):
        self.cur = [r[:] for r in self.nxt]
        self.nxt = random.choice(SHAPES)
        self.px = (COLS - len(self.cur[0])) // 2
        self.py = 0
        if self.collide(self.cur, self.px, self.py):
            self.over = True

    def collide(self, shape, px, py):
        for r in range(len(shape)):
            for c in range(len(shape[r])):
                if shape[r][c]:
                    x, y = px + c, py + r
                    if x < 0 or x >= COLS or y >= ROWS:
                        return True
                    if y >= 0 and self.board[y][x]:
                        return True
        return False

    def rotate(self):
        sh = [list(row) for row in zip(*self.cur[::-1])]
        if not self.collide(sh, self.px, self.py):
            self.cur = sh; return True
        for dx in (-1, 1, -2, 2):
            if not self.collide(sh, self.px + dx, self.py):
                self.cur = sh; self.px += dx; return True
        return False

    def fall_interval(self):
        sp = self.ctx["speed"]
        lv = self.ctx["level"]
        return max(0.05, 0.85 - (sp-1)*0.08 - (lv-1)*0.03)

    def handle(self, inp, dt):
        if inp.just("left") and not self.collide(self.cur, self.px-1, self.py):
            self.px -= 1; self.ctx["sound"].play("move")
        if inp.just("right") and not self.collide(self.cur, self.px+1, self.py):
            self.px += 1; self.ctx["sound"].play("move")
        if inp.just("a") or inp.just("up"):   # A 按钮或 ↑ 键都旋转
            if self.rotate(): self.ctx["sound"].play("rotate")
        if inp.just("b"):
            while not self.collide(self.cur, self.px, self.py+1):
                self.py += 1; self.ctx["score"] += 1   # 硬降每格 +1 分
            self.ctx["sound"].play("lock")
            self.lock()
        self.soft = "down" in inp.held

    def repeat_move(self, k):
        if k == "left" and not self.collide(self.cur, self.px-1, self.py):
            self.px -= 1; self.ctx["sound"].play("move")
        if k == "right" and not self.collide(self.cur, self.px+1, self.py):
            self.px += 1; self.ctx["sound"].play("move")

    def update(self, dt):
        if self.over or self.paused:
            return
        turbo = self.ctx.get("turbo")
        mult = 3.0 if (self.soft or turbo) else 1.0
        self.acc += dt * mult
        # 连击飘字倒计时
        if self.combo_t > 0:
            self.combo_t -= dt
            if self.combo_t < 0: self.combo_t = 0
        if self.acc >= self.fall_interval():
            self.acc = 0.0
            if not self.collide(self.cur, self.px, self.py+1):
                self.py += 1
            else:
                self.lock()

    def lock(self):
        for r in range(len(self.cur)):
            for c in range(len(self.cur[r])):
                if self.cur[r][c]:
                    y = self.py + r
                    if y < 0:
                        self.over = True
                        self.ctx["sound"].play("over")
                        return
                    self.board[y][self.px + c] = 1
        cleared = 0
        new = []
        for row in self.board:
            if all(row):
                cleared += 1
            else:
                new.append(row)
        for _ in range(cleared):
            new.insert(0, [0]*COLS)
        self.board = new
        if cleared:
            # 记分表：1/2/3/4 行分别 10/30/60/100（再乘当前 LEVEL）
            table = [0, 10, 30, 60, 100]
            gain = table[cleared] * self.ctx["level"]
            self.ctx["score"] += gain
            self.lines += cleared
            self.combo = cleared
            self.last_gain = gain
            self.combo_t = 0.6      #  显示连击 + 分数飘字 0.6 秒
            nl = self.lines // 10 + 1
            if nl > self.ctx["level"]:
                self.ctx["level"] = nl
                self.ctx["sound"].play("level")
            else:
                self.ctx["sound"].play("tetris" if cleared == 4 else "clear")
        else:
            self.ctx["sound"].play("lock")
        self.spawn()
        if self.over:
            self.ctx["sound"].play("over")

    def draw_grid(self, grid):
        for y in range(ROWS):
            for x in range(COLS):
                if self.board[y][x]:
                    grid[y][x] = 1
        if not self.over:
            for r in range(len(self.cur)):
                for c in range(len(self.cur[r])):
                    if self.cur[r][c]:
                        gset(grid, self.px + c, self.py + r, 1)

    def next_cells(self):
        return self.nxt

# ============== 游戏2：贪吃蛇 ==============
class Snake(Game):
    name = "SNAKE"
    def __init__(self, ctx):
        super().__init__(ctx)
        self.snake = [(COLS//2, ROWS//2), (COLS//2-1, ROWS//2), (COLS//2-2, ROWS//2)]
        self.dir = (1, 0)
        self.pending = (1, 0)
        self.acc = 0.0
        self.score = 0
        self.place()

    def place(self):
        while True:
            p = (random.randrange(COLS), random.randrange(ROWS))
            if p not in self.snake:
                self.food = p
                return

    def interval(self):
        return max(0.06, 0.34 - (self.ctx["speed"]-1)*0.028)

    def handle(self, inp, dt):
        if inp.just("left") and self.dir != (1, 0): self.pending = (-1, 0)
        if inp.just("right") and self.dir != (-1, 0): self.pending = (1, 0)
        if inp.just("up") and self.dir != (0, 1): self.pending = (0, -1)
        if inp.just("down") and self.dir != (0, -1): self.pending = (0, 1)

    def repeat_move(self, k): pass

    def update(self, dt):
        if self.over or self.paused:
            return
        self.acc += dt * (3.0 if self.ctx.get("turbo") else 1.0)
        if self.acc >= self.interval():
            self.acc = 0.0
            self.dir = self.pending
            hx, hy = self.snake[0]
            nx, ny = hx + self.dir[0], hy + self.dir[1]
            if nx < 0 or nx >= COLS or ny < 0 or ny >= ROWS or (nx, ny) in self.snake:
                self.over = True
                self.ctx["sound"].play("over")
                return
            self.snake.insert(0, (nx, ny))
            if (nx, ny) == self.food:
                self.ctx["score"] += 10 * self.ctx["level"]
                self.ctx["sound"].play("eat")
                self.place()
            else:
                self.snake.pop()

    def draw_grid(self, grid):
        for (x, y) in self.snake:
            gset(grid, x, y, 1)
        fx, fy = self.food
        gset(grid, fx, fy, 2)

# ============== 游戏3：打砖块 ==============
class Breakout(Game):
    name = "BREAKOUT"
    def __init__(self, ctx):
        super().__init__(ctx)
        self.px = COLS//2 - 1
        self.pw = 3
        self.bx, self.by = float(COLS//2), float(ROWS-4)
        self.dx, self.dy = 0.6, -1.0
        self.acc = 0.0
        self.bricks = []
        self.lives = 3
        for r in range(4):
            for c in range(COLS):
                self.bricks.append((c, r))

    def interval(self):
        return max(0.05, 0.3 - (self.ctx["speed"]-1)*0.024)

    def handle(self, inp, dt):
        if inp.just("left") and self.px > 0: self.px -= 1
        if inp.just("right") and self.px < COLS - self.pw: self.px += 1

    def repeat_move(self, k):
        if k == "left" and self.px > 0: self.px -= 1
        if k == "right" and self.px < COLS - self.pw: self.px += 1

    def update(self, dt):
        if self.over or self.paused:
            return
        self.acc += dt * (3.0 if self.ctx.get("turbo") else 1.0)
        if self.acc >= self.interval():
            self.acc = 0.0
            self.bx += self.dx
            self.by += self.dy
            if self.bx < 0: self.bx = 0; self.dx = abs(self.dx)
            if self.bx >= COLS-1: self.bx = COLS-1; self.dx = -abs(self.dx)
            if self.by < 0: self.by = 0; self.dy = abs(self.dy)
            if int(self.by) >= ROWS-1 and self.px <= int(self.bx) < self.px + self.pw:
                self.dy = -abs(self.dy)
                off = (int(self.bx) - self.px) - 1
                self.dx = 0.3 * off if off != 0 else self.dx
                self.ctx["sound"].play("move")
            bi = (int(self.bx), int(self.by))
            if bi in self.bricks:
                self.bricks.remove(bi)
                self.dy = abs(self.dy)
                self.ctx["score"] += 10 * self.ctx["level"]
                self.ctx["sound"].play("point")
            if self.by >= ROWS:
                self.lives -= 1
                self.ctx["sound"].play("hit")
                if self.lives <= 0:
                    self.over = True
                    self.ctx["sound"].play("over")
                else:
                    self.bx, self.by = float(self.px+1), float(ROWS-4)
                    self.dy = -1.0
            if not self.bricks:
                self.ctx["score"] += 500
                self.ctx["level"] += 1
                for r in range(4):
                    for c in range(COLS):
                        self.bricks.append((c, r))
                self.ctx["sound"].play("level")

    def draw_grid(self, grid):
        for (x, y) in self.bricks:
            gset(grid, x, y, 1)
        for i in range(self.pw):
            gset(grid, self.px+i, ROWS-1, 1)
        gset(grid, int(self.bx), int(self.by), 1)

# ============== 游戏列表 ==============
GAME_LIST = [
    ("TETRIS",  Tetris,  "俄罗斯方块"),
    ("SNAKE",   Snake,   "贪吃蛇"),
    ("BREAKOUT",Breakout,"打砖块"),
]

# ============== 主程序 ==============
class Console:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(APP_NAME)
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        # 关闭系统文本输入焦点，物理按键直达游戏，不受输入法/IME 影响
        try: pygame.key.stop_text_input()
        except Exception: pass
        self.clock = pygame.time.Clock()
        self.sound = Sound()
        self.music = Music(self.sound)
        self.inp = Input()
        self.save = load_save()
        self.hi = self.save.get("hi", {})
        self.settings = self.save.get("settings", {"sound": True, "music": True, "speed": 5, "skin": "中国红"})
        self.sound.enabled = self.settings.get("sound", True)
        self.music.enabled = self.settings.get("music", True)
        self.sound.enabled = self.settings.get("sound", True)

        self.cell_on = make_cell(True, CELL)
        self.cell_off = make_cell(False, CELL)

        self.lcd = pygame.Surface((LCD_W, LCD_H))

        skin_name = self.settings.get("skin", "中国红")
        self.skin_idx = next((i for i, k in enumerate(SKINS) if k["name"] == skin_name), 0)
        self.skin = SKINS[self.skin_idx]

        self.cn_font = self.load_cn_font(20)
        self.cn_font_big = self.load_cn_font(28) or self.cn_font
        self.cn_font_sm = self.load_cn_font(15) or self.cn_font

        self.state = "loading"      # 启动第一帧就是"加载中"，避免黑屏
        self.boot_t = 0.0
        self.load_t = 0.0         # 累计在 loading 状态的时长
        self.menu_idx = 0
        self.game = None
        self.game_idx = 0
        self.blink = 0.0
        self.grid = [[0]*COLS for _ in range(ROWS)]
        self.ctx = {"score":0, "level":1, "speed":self.settings.get("speed",5),
                    "sound":self.sound, "lines":0, "turbo": False}

        self.build_buttons()

    @staticmethod
    def load_cn_font(size):
        candidates = [
            r"C:\Windows\Fonts\msyh.ttc",
            r"C:\Windows\Fonts\msyhbd.ttc",
            r"C:\Windows\Fonts\simhei.ttf",
            r"C:\Windows\Fonts\simsun.ttc",
            r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
            r"C:\Windows\Fonts\Deng.ttf",
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/Library/Fonts/Arial Unicode.ttf",
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        ]
        for path in candidates:
            if not os.path.exists(path):
                continue
            try:
                f = pygame.font.Font(path, size)
                test = f.render("复古", True, (255, 255, 255))
                if test.get_width() > 0:
                    return f
            except Exception:
                continue
        return None

    def persist(self):
        self.save["hi"] = self.hi
        self.save["settings"] = {
            "sound": self.sound.enabled,
            "music": self.music.enabled,
            "speed": self.ctx.get("speed", 5),
            "skin": self.skin["name"],
        }
        write_save(self.save)

    def build_buttons(self):
        cx = WIN_W // 2
        base_y = BEZEL.bottom + 40
        self.dpad_c = (cx - 160, base_y + 120)
        self.ab_a = (cx + 195, base_y + 90)
        self.ab_b = (cx + 105, base_y + 150)
        fnc_w, fnc_h = 110, 36
        gap = 12
        self.fnc = {
            "start":  pygame.Rect(cx + gap//2, base_y - 4, fnc_w, fnc_h),
            "select": pygame.Rect(cx - gap//2 - fnc_w, base_y - 4, fnc_w, fnc_h),
            "sound":  pygame.Rect(0, 0, 0, 0),
        }
        self.btn_regions = [
            ("up",    pygame.Rect(self.dpad_c[0]-26, self.dpad_c[1]-78, 52, 52)),
            ("down",  pygame.Rect(self.dpad_c[0]-26, self.dpad_c[1]+26, 52, 52)),
            ("left",  pygame.Rect(self.dpad_c[0]-78, self.dpad_c[1]-26, 52, 52)),
            ("right", pygame.Rect(self.dpad_c[0]+26, self.dpad_c[1]-26, 52, 52)),
            ("a",     ("circle", self.ab_a, 44)),
            ("b",     ("circle", self.ab_b, 44)),
            ("start", self.fnc["start"]),
            ("select",self.fnc["select"]),
        ]

    # ====== 键盘完全用 get_pressed 轮询（抗中文输入法） ======
    def sync_physical_keys(self):
        st = pygame.key.get_pressed()
        physical = set()
        for vk, name in VK_MAP:
            if vk < len(st) and st[vk]:
                physical.add(name)
        for name in list(self.inp.held):
            if name not in physical:
                self.inp.held.discard(name)
                self.inp.repeat.pop(name, None)
        for name in physical:
            if name not in self.inp.held:
                self.inp.down(name)
                self.press(name)

    def press(self, b):
        if b == "skin":
            self.cycle_skin()
            return
        if b == "mplay":           # 2 键：切换音乐 顺序/随机
            self.music.toggle_mode()
            self.sound.play("select")
            return
        if b == "effect":          # 4 键：独立开关音效（按键/消行/吃豆/Game Over 等）
            self.sound.enabled = not self.sound.enabled
            self.settings["sound"] = self.sound.enabled
            self.persist()
            self.sound.play("select")  # 即便关掉也尝试播一下做反馈
            return
        if b == "music":           # 5 键：独立开关 BGM
            self.music.enabled = not self.music.enabled
            self.settings["music"] = self.music.enabled
            self.persist()
            if not self.music.enabled:
                self.music.stop()
            else:
                self.music.start()
            self.sound.play("select")
            return
        if b == "nextsong":       # 6 键：手动切换到下一首 BGM
            # 用户主动换歌 = 用户想听音乐，所以即使之前关了也自动打开
            self.music.enabled = True
            self.settings["music"] = True
            self.persist()
            self.music.next()
            self.sound.play("select")
            return
        if b == "turbo":
            self.inp.down("turbo")
            return
        self.inp.down(b)
        if self.state == "boot":
            if b in ("a", "b", "start"):
                self.to_menu()
        elif self.state == "menu":
            self.menu_key(b)
        elif self.state == "over":
            if b in ("a", "b", "start"):
                self.start_game(self.game_idx)
            elif b == "select":
                self.to_menu()
        elif self.state == "game":
            if b == "start":
                self.game.paused = not self.game.paused
                self.sound.play("pause")
            elif b == "select":
                self.to_menu()

    def menu_key(self, b):
        if b == "up":
            self.menu_idx = (self.menu_idx - 1) % len(GAME_LIST); self.sound.play("select")
        elif b == "down":
            self.menu_idx = (self.menu_idx + 1) % len(GAME_LIST); self.sound.play("select")
        elif b == "left":
            self.ctx["speed"] = max(1, self.ctx["speed"]-1); self.persist(); self.sound.play("select")
        elif b == "right":
            self.ctx["speed"] = min(9, self.ctx["speed"]+1); self.persist(); self.sound.play("select")
        elif b in ("a", "b", "start"):
            self.start_game(self.menu_idx)
        # 说明：菜单里 select 不再换肤，换肤统一用数字键 1（任何状态可用）

    def cycle_skin(self):
        self.skin_idx = (self.skin_idx + 1) % len(SKINS)
        self.skin = SKINS[self.skin_idx]
        self.settings["skin"] = self.skin["name"]
        self.persist()
        self.sound.play("skin")

    def to_menu(self):
        self.state = "menu"
        self.game = None
        self.persist()
        self.sound.play("select")
        # BGM 不停止，继续播放（所有游戏共享音乐）

    def start_game(self, idx):
        self.game_idx = idx
        self.ctx = {"score":0, "level":1, "speed":self.ctx.get("speed",5),
                    "sound":self.sound, "lines":0, "turbo": False}
        name, cls, _ = GAME_LIST[idx]
        self.game = cls(self.ctx)
        self.state = "game"
        self.sound.play("start")
        # BGM 共享、不随游戏切换

    def game_over(self):
        name = GAME_LIST[self.game_idx][0]
        sc = self.ctx["score"]
        if sc > self.hi.get(name, 0):
            self.hi[name] = sc
        self.persist()
        self.state = "over"

    # ====== 主循环 ======
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            self.blink += dt
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    self.mouse(e.pos, True)
                elif e.type == pygame.MOUSEBUTTONUP:
                    self.mouse(e.pos, False)
            # 物理按键轮询（抗中文输入法）
            self.sync_physical_keys()
            self.inp.update(dt, self.on_repeat)
            # BGM：贯穿菜单与游戏，播完自动切下一首（顺序/随机）
            self.music.start()
            self.music.update()

            if self.state == "loading":
                # 加载中：等首首 BGM 加载完 + 0.3 秒让用户看清画面
                self.load_t += dt
                loaded = self.music.loaded_count()
                total = max(self.music.total_count(), 1)
                if loaded >= 1 and self.load_t > 0.3:
                    # 切到 boot 阶段（带 BGM 标志）
                    self.state = "boot"
                    self.boot_t = 0.0
                    self.sound.play("start")
            elif self.state == "boot":
                self.boot_t += dt
                if self.boot_t > 1.4:    # 开机画面短一些（从1.8降到1.4）
                    self.to_menu()
            elif self.state == "game" and self.game:
                g = self.game
                self.ctx["turbo"] = ("turbo" in self.inp.held) or ("down" in self.inp.held)
                if not g.paused:            # 暂停时不响应任何游戏操作（修复暂停还能移动的Bug）
                    g.handle(self.inp, dt)
                    g.update(dt)
                if g.over:
                    self.game_over()
                self.inp.clear()
            else:
                self.inp.clear()

            self.draw()
            pygame.display.flip()
        self.persist()
        pygame.quit()

    def on_repeat(self, k):
        if self.state == "game" and self.game and hasattr(self.game, "repeat_move"):
            if k in ("left", "right"):
                self.game.repeat_move(k)

    def mouse(self, pos, down):
        for name, region in self.btn_regions:
            hit = False
            if isinstance(region, tuple):
                _, (cx, cy), r = region
                hit = (pos[0]-cx)**2 + (pos[1]-cy)**2 <= r*r
            else:
                hit = region.collidepoint(pos)
            if hit:
                if down:
                    if name == "sound":
                        self.press("sound")
                    else:
                        self.press(name)
                else:
                    self.inp.up(name)
                return

    # ====== 绘制 ======
    def draw(self):
        self.draw_shell()
        self.draw_screen()
        self.draw_buttons()
        self.draw_brand()
        self.draw_info_panel()

    def draw_shell(self):
        s = self.screen
        sk = self.skin
        s.fill(sk["shell"])
        for y in range(0, WIN_H, 4):
            t = y / WIN_H
            c = (
                int(sk["shell_hi"][0] + (sk["shell_lo"][0]-sk["shell_hi"][0])*t),
                int(sk["shell_hi"][1] + (sk["shell_lo"][1]-sk["shell_hi"][1])*t),
                int(sk["shell_hi"][2] + (sk["shell_lo"][2]-sk["shell_hi"][2])*t),
            )
            pygame.draw.rect(s, c, (0, y, WIN_W, 4))
        for i in range(0, 5):
            x = 30 + i*18
            pygame.draw.line(s, sk["shell_ed"], (x, 18), (x+10, 40), 6)
        for i in range(0, 5):
            x = WIN_W - 30 - i*18
            pygame.draw.line(s, sk["shell_ed"], (x, 18), (x-10, 40), 6)
        # 直角机身
        pygame.draw.rect(s, sk["shell_ed"], (0, 0, WIN_W, WIN_H), 6)

    def draw_brand(self):
        sk = self.skin
        if self.cn_font_big:
            t = self.cn_font_big.render("小霸王经典复古掌机", True, sk["title"])
            self.screen.blit(t, (WIN_W//2 - t.get_width()//2, 6))
        if self.cn_font:
            sub = self.cn_font.render("BRICK GAME · 3 IN 1", True, sk["title"])
            self.screen.blit(sub, (WIN_W//2 - sub.get_width()//2, 46))
        # 底部不再重复按键说明（全部并入顶部"游戏信息"面板，避免重复）

    def draw_screen(self):
        s = self.screen
        sk = self.skin
        pygame.draw.rect(s, sk["bezel"], BEZEL)
        pygame.draw.rect(s, (20, 20, 24), BEZEL, 3)
        if self.cn_font:
            lab = self.cn_font.render("GAME ZONE", True, sk["title"])
            s.blit(lab, (BEZEL.centerx - lab.get_width()//2, BEZEL.y + 8))
        self.render_lcd()
        s.blit(self.lcd, LCD_RECT)
        gl = pygame.Surface((LCD_W, LCD_H), pygame.SRCALPHA)
        pygame.draw.polygon(gl, (255,255,255,28), [(0,0),(LCD_W*0.5,0),(0,LCD_H*0.7)])
        s.blit(gl, LCD_RECT)

    def render_lcd(self):
        lcd = self.lcd
        lcd.fill(LCD_BG)
        ox, oy = LCD_PAD, LCD_PAD
        if self.state == "loading":
            self.draw_loading(lcd)
            return
        if self.state == "boot":
            self.draw_boot(lcd)
            return
        for y in range(ROWS):
            for x in range(COLS):
                lcd.blit(self.cell_off, (ox + x*CELL, oy + y*CELL))
        pygame.draw.rect(lcd, LCD_DARK, (ox-3, oy-3, COLS*CELL+6, ROWS*CELL+6), 3)
        if self.state == "menu":
            self.draw_menu(lcd)
            return
        self.grid = [[0]*COLS for _ in range(ROWS)]
        g = self.game
        if g:
            g.draw_grid(self.grid)
        for y in range(ROWS):
            for x in range(COLS):
                v = self.grid[y][x]
                if v == 1:
                    lcd.blit(self.cell_on, (ox + x*CELL, oy + y*CELL))
                elif v == 2:
                    if int(self.blink*4) % 2 == 0:
                        lcd.blit(self.cell_on, (ox + x*CELL, oy + y*CELL))
        # 俄罗斯方块：消除行飘字（显示 "+得分" 和 "X连击"）
        if g is not None and g.__class__.__name__ == "Tetris" and getattr(g, "combo_t", 0) > 0:
            t = g.combo_t
            # 上飘偏移（剩余时间越短飘得越高）
            dy = int((0.6 - t) * 20)
            combo_n = g.combo
            # 顶部大字
            label = "TETRIS!" if combo_n >= 4 else (f"x{combo_n} 连击" if combo_n >= 2 else f"+{g.last_gain}")
            col = LCD_DARK
            draw_text_c(lcd, label, ox + COLS*CELL//2, oy + ROWS*CELL//2 - 16 - dy, 2 if combo_n >= 2 else 1, col)
        self.draw_hud(lcd)
        if self.state == "over":
            self.draw_over(lcd)
        if g and g.paused and self.state == "game":
            draw_text_c(lcd, "PAUSE", ox + COLS*CELL//2, oy + ROWS*CELL//2 - 14, 3, LCD_DARK)

    def hud_x(self):
        return LCD_PAD + COLS*CELL + 8

    def draw_hud(self, lcd):
        hx = self.hud_x()
        name = GAME_LIST[self.game_idx][0]
        sc = self.ctx["score"]
        hi = max(self.hi.get(name, 0), sc)
        draw_text(lcd, "HI", hx, 16, 2, LCD_MID)
        draw_text(lcd, str(hi), hx, 30, 2, LCD_DARK)
        draw_text(lcd, "SCORE", hx, 54, 2, LCD_MID)
        draw_text(lcd, str(sc), hx, 68, 2, LCD_DARK)
        draw_text(lcd, "SPEED", hx, 92, 2, LCD_MID)
        draw_text(lcd, str(self.ctx["speed"]), hx, 106, 2, LCD_DARK)
        draw_text(lcd, "LEVEL", hx, 130, 2, LCD_MID)
        draw_text(lcd, str(self.ctx["level"]), hx, 144, 2, LCD_DARK)
        nxt = self.game.next_cells() if self.game else None
        if nxt:
            draw_text(lcd, "NEXT", hx, 168, 2, LCD_MID)
            cs = 8
            bx, by = hx, 184
            for r in range(len(nxt)):
                for c in range(len(nxt[r])):
                    col = LCD_DARK if nxt[r][c] else LCD_MID
                    pygame.draw.rect(lcd, col, (bx + c*cs, by + r*cs, cs-1, cs-1))
        else:
            draw_text(lcd, "SOUND", hx, 168, 2, LCD_MID)
            draw_text(lcd, "ON" if self.sound.enabled else "OFF", hx, 182, 2, LCD_DARK)

    def draw_loading(self, lcd):
        """启动时的"加载中..."画面，显示 BGM 加载进度，永不黑屏。"""
        cx = LCD_W // 2
        loaded = self.music.loaded_count()
        total = max(self.music.total_count(), 0)
        # 标题"开机中..."（底部小字+顶部大字）
        draw_text_c(lcd, "BOOTING", cx, LCD_H//2 - 36, 3, LCD_DARK)
        # 三点呼吸动画
        dots = "." * (1 + int(self.load_t * 3) % 3)
        draw_text_c(lcd, "LOADING" + dots, cx, LCD_H//2 + 4, 2, LCD_MID)
        # 进度条
        if total > 0:
            ratio = min(1.0, loaded / max(1, total))
        else:
            ratio = 1.0
        bar_w = 220
        bar_x = cx - bar_w // 2
        bar_y = LCD_H//2 + 36
        pygame.draw.rect(lcd, LCD_DARK, (bar_x, bar_y, bar_w, 12), 2)
        pygame.draw.rect(lcd, LCD_DARK, (bar_x+2, bar_y+2, int((bar_w-4) * ratio), 8))
        # 进度文字
        if total > 0:
            pct = int(ratio * 100)
            draw_text_c(lcd, f"{pct}%  {loaded}/{total}", cx, bar_y + 18, 1, LCD_MID)
        else:
            draw_text_c(lcd, "NO MUSIC FOUND", cx, bar_y + 18, 1, LCD_MID)

    def draw_boot(self, lcd):
        cx = LCD_W // 2
        t = self.boot_t
        pw = int(min(1.0, t/1.6) * 220)
        pygame.draw.rect(lcd, LCD_DARK, (cx-112, LCD_H//2+40, 224, 12), 2)
        pygame.draw.rect(lcd, LCD_DARK, (cx-110, LCD_H//2+42, pw, 8))
        draw_text_c(lcd, "BRICK GAME", cx, LCD_H//2 - 30, 3, LCD_DARK)
        draw_text_c(lcd, "3 IN 1", cx, LCD_H//2 + 6, 2, LCD_MID)
        if int(t*2) % 2 == 0:
            draw_text_c(lcd, "PRESS START", cx, LCD_H//2 + 70, 2, LCD_DARK)

    def draw_menu(self, lcd):
        hx = self.hud_x()
        draw_text_c(lcd, "SELECT GAME", LCD_PAD + COLS*CELL//2, 16, 2, LCD_DARK)
        draw_text_c(lcd, "3 IN 1", LCD_PAD + COLS*CELL//2, 34, 1, LCD_MID)
        per = 3
        top = max(0, min(self.menu_idx - 1, len(GAME_LIST) - per))
        for i in range(per):
            gi = top + i
            if gi >= len(GAME_LIST):
                break
            name = GAME_LIST[gi][0]
            y = 58 + i * 28
            sel = (gi == self.menu_idx)
            if sel:
                pygame.draw.rect(lcd, LCD_DARK, (LCD_PAD+4, y-4, COLS*CELL-8, 24))
                draw_text(lcd, "> "+name, LCD_PAD+12, y, 2, LCD_BG)
            else:
                draw_text(lcd, "  "+name, LCD_PAD+12, y, 2, LCD_DARK)
        draw_text(lcd, "SPEED", hx, 58, 2, LCD_MID)
        draw_text(lcd, "<"+str(self.ctx["speed"])+">", hx, 72, 2, LCD_DARK)
        draw_text(lcd, "HI", hx, 100, 2, LCD_MID)
        nm = GAME_LIST[self.menu_idx][0]
        draw_text(lcd, str(self.hi.get(nm,0)), hx, 114, 2, LCD_DARK)
        draw_text(lcd, "A=PLAY", hx, 148, 2, LCD_MID)
        draw_text(lcd, "1=SKIN", hx, 164, 2, LCD_MID)
        draw_text(lcd, "LR=SPD", hx, 180, 2, LCD_MID)

    def draw_over(self, lcd):
        ox, oy = LCD_PAD, LCD_PAD
        w, h = COLS*CELL, ROWS*CELL
        box = pygame.Surface((w-40, 120), pygame.SRCALPHA)
        box.fill((*LCD_BG, 235))
        pygame.draw.rect(box, LCD_DARK, box.get_rect(), 3)
        lcd.blit(box, (ox+20, oy + h//2 - 70))
        cx = ox + w//2
        draw_text_c(lcd, "GAME OVER", cx, oy + h//2 - 46, 3, LCD_DARK)
        draw_text_c(lcd, "SCORE " + str(self.ctx["score"]), cx, oy + h//2 + 4, 2, LCD_DARK)
        if int(self.blink*2) % 2 == 0:
            draw_text_c(lcd, "A=RETRY", cx, oy + h//2 + 30, 2, LCD_MID)

    def draw_buttons(self):
        s = self.screen
        sk = self.skin
        cx, cy = self.dpad_c
        pygame.draw.circle(s, sk["shell_ed"], (cx, cy), 64)
        pygame.draw.circle(s, (250, 235, 235), (cx, cy), 60, 3)
        for name, region in self.btn_regions:
            if isinstance(region, pygame.Rect) and name in ("up","down","left","right"):
                pressed = name in self.inp.held
                col = sk["btn_d"] if pressed else sk["btn"]
                r = region
                pygame.draw.rect(s, col, r, border_radius=6)
                pygame.draw.rect(s, sk["btn_ed"], r, 3, border_radius=6)
                ccx, ccy = r.center
                if name == "up":    pts=[(ccx,ccy-9),(ccx-9,ccy+7),(ccx+9,ccy+7)]
                if name == "down":  pts=[(ccx,ccy+9),(ccx-9,ccy-7),(ccx+9,ccy-7)]
                if name == "left":  pts=[(ccx-9,ccy),(ccx+7,ccy-9),(ccx+7,ccy+9)]
                if name == "right": pts=[(ccx+9,ccy),(ccx-7,ccy-9),(ccx-7,ccy+9)]
                pygame.draw.polygon(s, sk["btn_ed"], pts)
        for name, region in self.btn_regions:
            if isinstance(region, tuple):
                _, (ax, ay), r = region
                pressed = name in self.inp.held
                col = sk["btn_d"] if pressed else sk["btn"]
                pygame.draw.circle(s, sk["shell_ed"], (ax, ay), r+6)
                pygame.draw.circle(s, col, (ax, ay), r)
                pygame.draw.circle(s, sk["btn_ed"], (ax, ay), r, 4)
                if self.cn_font_big:
                    t = self.cn_font_big.render(name.upper(), True, sk["btn_ed"])
                    s.blit(t, (ax - t.get_width()//2, ay - t.get_height()//2))
                # 按钮上只保留字母，不再标注键位（键位统一在顶部铭牌）
        for key, rect in (("select", self.fnc["select"]), ("start", self.fnc["start"])):
            pressed = key in self.inp.held
            col = sk["btn_d"] if pressed else sk["btn"]
            pygame.draw.rect(s, sk["shell_ed"], rect.inflate(6, 6), border_radius=8)
            pygame.draw.rect(s, col, rect, border_radius=6)
            pygame.draw.rect(s, sk["btn_ed"], rect, 3, border_radius=6)
            if self.cn_font:
                lab = "开始" if key == "start" else "选择"
                t = self.cn_font.render(lab, True, sk["btn_ed"])
                s.blit(t, (rect.centerx - t.get_width()//2, rect.centery - t.get_height()//2))
        # 换肤键 1 提示已在右下角"游戏信息"面板的图例表格中

    def draw_info_panel(self):
        """机身顶部（标题下方）的半透明横条铭牌：
           作者信息 + 表格化按键图例。横向整齐布局，不挡按键、不挡底部说明。"""
        if not (self.cn_font_sm and self.cn_font):
            return
        sk = self.skin
        # 右侧铭牌用最亮色（提亮对比度，所有皮肤下都看得清）
        light = sk["title"]
        # 面板位置（标题下方、屏幕上方之间的空隙，留出充足呼吸空间）
        panel_w = WIN_W - 16
        row_h = 22
        header_h = 24
        rows = 4            # 图例 4 行 × 2 列（8 条）
        panel_h = header_h + rows * row_h + 8
        panel_x = (WIN_W - panel_w) // 2
        panel_y = 84       # 副标题结束于 y≈66，留 18px 间距
        # 半透明背景
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((*sk["shell_ed"], 130))
        pygame.draw.rect(panel, (*sk["shell"], 180), (0, 0, panel_w, panel_h), border_radius=4)
        pygame.draw.rect(panel, sk["tip"], (0, 0, panel_w, panel_h), 1, border_radius=4)
        # 左侧：标题 + 作者信息 + 当前模式与开关状态
        title = self.cn_font.render("游戏信息", True, sk["title"])
        panel.blit(title, (10, 2))
        line1 = self.cn_font_sm.render("作者：萌萌", True, sk["tip"])
        line2 = self.cn_font_sm.render("微信：SpringCode", True, sk["tip"])
        line3 = self.cn_font_sm.render("3 IN 1 复古掌机", True, sk["tip"])
        panel.blit(line1, (10, header_h + 6))
        panel.blit(line2, (10, header_h + 6 + row_h))
        panel.blit(line3, (10, header_h + 6 + row_h * 2))
        # 当前音乐模式 + 音效/音乐开关状态
        mode_txt = "顺序" if self.music.mode == "seq" else "随机"
        efx_txt = "开" if self.sound.enabled else "关"
        mus_txt = "开" if self.music.enabled else "关"
        line4 = self.cn_font_sm.render(f"音乐:{mode_txt}  音效:{efx_txt}  BGM:{mus_txt}", True, light)
        panel.blit(line4, (10, header_h + 6 + row_h * 3))
        # 分隔线（亮色）
        div_x = 228
        pygame.draw.line(panel, light, (div_x, 6), (div_x, panel_h - 6), 1)
        # 右侧：按键图例表格（4 行 × 2 列，共 8 条，全机唯一按键说明）
        keys = [
            ("方向/WASD", "移动"),
            ("A = J / ↑", "旋转/确定"),
            ("B = L",     "硬降/特殊"),
            ("K / ↓",     "加速(按住)"),
            ("1",         "换皮肤"),
            ("2",         "音乐模式"),
            ("3",         "返回菜单"),
            ("4/5/6",     "音效/音乐/下首"),
        ]
        table_x0 = div_x + 10
        table_y0 = header_h + 4
        col_w = (panel_w - table_x0 - 10) // 2
        for i, (k, desc) in enumerate(keys):
            r, c = i // 2, i % 2
            x = table_x0 + c * col_w
            y = table_y0 + r * row_h
            # 徽章高度与行高一致，文字垂直居中，与说明文字同一中心线
            badge_w = self.cn_font_sm.size(k)[0] + 8
            badge = pygame.Surface((badge_w, row_h), pygame.SRCALPHA)
            badge.fill((*sk["shell_ed"], 220))
            pygame.draw.rect(badge, light, (0, 0, badge_w, row_h), border_radius=3, width=1)
            kt = self.cn_font_sm.render(k, True, light)
            badge.blit(kt, ((badge_w - kt.get_width())//2, (row_h - kt.get_height())//2))
            panel.blit(badge, (x, y))
            # 说明文字与徽章文字同一基线（垂直居中于 row_h 行）
            dt = self.cn_font_sm.render(desc, True, light)
            panel.blit(dt, (x + badge_w + 6, y + (row_h - dt.get_height())//2))
        self.screen.blit(panel, (panel_x, panel_y))

if __name__ == "__main__":
    Console().run()