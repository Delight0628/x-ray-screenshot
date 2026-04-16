# X-Ray Screenshot 📸

<p align="center">
  <strong>Windows 定向窗口精准截图工具 — 支持透视模式</strong>
</p>

<p align="center">
  <a href="#功能特性">特性</a> •
  <a href="#快速开始">安装</a> •
  <a href="#使用方法">用法</a> •
  <a href="#截图方法">原理</a> •
  <a href="LICENSE">协议</a>
</p>

---

## 功能特性

- **🎯 精准定向** — 按窗口标题 / 进程名 / 类名 / HWND 四种方式指定目标
- **🔬 X-Ray 透视** — 使用 Windows PrintWindow API 截取被遮挡甚至最小化的窗口
- **📐 全屏支持** — 一键全屏截图，自动管理文件
- **🔄 三级降级链** — PrintWindow → bbox → fullscreen crop，确保始终能出图
- **🧹 自动清理** — 默认保留最新 8 张截图，超出自动删除最旧文件
- **🚀 零额外依赖** — 仅需 `Pillow`，Windows API 全部通过 ctypes 调用

## 快速开始

### 前置要求

- Python >= 3.8
- Pillow: `pip install Pillow`
- Windows 10 / Windows 11

### 安装

```bash
git clone https://github.com/Delight0628/x-ray-screenshot.git
cd x-ray-screenshot/scripts
pip install Pillow
```

## 使用方法

### 列出所有可见窗口

```bash
python screenshot.py --list
```

```
Visible Windows (24 total)

#    HWND         PID     Size          Class                     Process           Title
---  ------------ -------- ------------- ------------------------- ----------------- --------------------------------------------------
1    394228       12345    800x600        WeChatMainWndForPC        Weixin            微信
2    285634       23456   1920x1080      Chrome_WidgetWin_1        chrome            GitHub - Google Chrome
3    193722       11233   900x700        Notepad                   notepad           无标题 - 记事本
...
```

### 按窗口标题截取（模糊匹配）

```bash
python screenshot.py --title "微信"
python screenshot.py -t "Edge"
```

### 按进程名截取

```bash
python screenshot.py --process "Weixin"
python screenshot.py -p "chrome"
```

### 按 HWND 精准定位

```bash
python screenshot.py --hwnd 394228
```

### X-Ray 透视模式（截取被遮挡/最小化的窗口）

```bash
python screenshot.py --title "微信" --xray
python screenshot.py -t "记事本" -x
```

> 💡 **X-Ray 模式原理**: 对于最小化窗口，工具会临时恢复窗口(0.5秒) → 截图 → 自动还原最小化状态。用户完全无感。

### 全屏截图

```bash
python screenshot.py --full
python screenshot.py -f
```

### 自定义输出路径

```bash
python screenshot.py --full -o C:\Users\Pictures\screenshot.png
python screenshot.py -t "微信" -o D:\tmp\weixin.png
```

### 完整参数列表

| 参数 | 缩写 | 说明 | 示例 |
|------|------|------|------|
| `--list` | `-l` | 列出所有可见窗口 | `-l` |
| `--title <关键词>` | `-t` | 按窗口标题模糊匹配 | `-t "微信"` |
| `--process <名称>` | `-p` | 按进程名匹配 | `-p "Weixin"` |
| `--class <类名>` | `-c` | 按窗口类名匹配 | `-c "Chrome_WidgetWin_1"` |
| `--hwnd <句柄>` | — | 按 HWND 精准定位 | `--hwnd 394228` |
| `--full` | `-f` | 全屏截图 | `-f` |
| `--xray` | `-x` | X-Ray 透视模式 | `-x` |
| `--method <方法>` | — | 强制指定截图方式 (printwindow/bbox/auto) | `--method bbox` |
| `--workspace` | `-w` | 保存到工作目录 | `-w` |
| `--output <路径>` | `-o` | 自定义输出路径 | `-o D:\shot.png` |

## 输出示例

```
[CAPTURE-X-RAY] "微信"
  HWND=394228 PID=12345 Size=800x600

  [OK] Saved: D:/workspace/screenshot_微信_223500.png | Window=800x600 Image=800x600 | 142.3 KB
```

## 截图方法

X-Ray Screenshot 采用三级降级策略，确保在各种场景下都能成功截图：

```
┌─────────────────────────────────────────┐
│  Method 1: PrintWindow API (X-Ray)      │ ← 渲染被遮挡/部分遮挡的窗口
│  → PW_RENDERFULLCONTENT + GetDIBits     │
├─────────────────────────────────────────┤
│  Method 2: ImageGrab.bbox               │ ← 仅可见区域裁剪
│  → PIL ImageGrab.grab(bbox=...)         │
├─────────────────────────────────────────┤
│  Method 3: Fullscreen Crop              │ ← 兜底方案
│  → 全屏截图 + 区域裁剪                   │
└─────────────────────────────────────────┘
```

### 窗口匹配算法

多维度打分系统：

| 匹配维度 | 完全匹配得分 | 子串包含得分 | 单词命中得分 |
|----------|------------|-------------|-------------|
| 标题 (title) | 100 | 50 | 10×单词数 |
| 进程名 (process) | 80 | 60 | — |
| 类名 (class_name) | 70 | — | — |

自动取最高分窗口作为目标。

## 已知限制

| 场景 | 行为 |
|------|------|
| Electron GPU 加速窗口 (VS Code, WorkBuddy 等) | PrintWindow 可能返回黑屏，自动降级到 bbox 方式 |
| 完全隐藏的窗口（非最小化） | 无法截取 |
| 多显示器环境 | 全屏模式会包含所有显示器内容 |

## 项目结构

```
x-ray-screenshot/
├── SKILL.md              # AI Skill 定义文件（供 Claude Code / WorkBuddy / OpenClaw 使用）
├── README.md             # 本文档
├── LICENSE               # MIT 开源协议
├── .gitignore            # Git 忽略规则
└── scripts/
    └── screenshot.py     # 核心脚本（单文件，~500 行）
```

## 作为 AI Skill 使用

本项目原生兼容 [SKILL.md](./SKILL.md) 规范，可用于以下 AI Agent 平台：

- **WorkBuddy** — 将此文件夹放入 `~/.workbuddy/skills/`
- **Claude Code** — 将此文件夹放入 `~/.claude/skills/`
- **OpenClaw** — 支持 SKILL.md 格式的任意 Agent

## License

[MIT](LICENSE)

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/Delight0628">Delight0628</a>
</p>
