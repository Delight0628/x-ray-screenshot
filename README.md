<div align="center">

# 🔍 X-Ray Screenshot

### Windows 定向窗口精准截图工具 — X-Ray 透视模式

**穿透遮挡、精准捕获、一键截取任何窗口**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-yellow.svg?style=for-the-badge)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows_10%2F11-0078d4.svg?style=for-the-badge)](https://www.microsoft.com/windows)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg?style=for-the-badge)](CONTRIBUTING)
[![SKILL.md Compatible](https://img.shields.io/badge/SKILL.md-Compatible-purple.svg?style=for-the-badge)](./SKILL.md)

[功能特性](#-功能特性) •
[快速开始](#-快速开始) •
[使用方法](#-使用方法) •
[截图原理](#-截图原理) •
[AI Skill](#-ai-skill-集成) •
[贡献](#-贡献) •
[License](#-license)

---

**支持 4 种窗口定位方式 · 3 级降级截图策略 · X-Ray 透视模式 · 自动文件清理**

</div>

---

## 🚀 为什么选择 X-Ray Screenshot？

> 常规截图工具只能截取屏幕上的可见内容。**X-Ray Screenshot** 突破了这一限制——
> 它能穿透窗口遮挡，甚至截取最小化的窗口，让你真正"透视"桌面。

<br>

| 场景 | 常规截图 | X-Ray Screenshot |
|------|---------|-----------------|
| 窗口被遮挡 | ❌ 只能截到遮挡层 | ✅ 穿透截取目标窗口 |
| 窗口已最小化 | ❌ 无法截取 | ✅ 自动恢复后截取（0.5 秒无感） |
| Electron 应用 | ⚠️ 常常黑屏 | ✅ 自动降级到 bbox 方式 |
| 批量截图 | ❌ 需手动操作 | ✅ 命令行一行搞定 |

---

## 🎯 功能特性

<table>
<tr>
<td width="50%">

### 🔬 X-Ray 透视模式
使用 Windows `PrintWindow` API，穿透遮挡窗口，甚至截取最小化的窗口。

### 🎯 四维精准定位
按 **窗口标题** / **进程名** / **窗口类名** / **HWND 句柄** 四种方式锁定目标窗口。

### 🔄 三级降级链
`PrintWindow` → `bbox 裁剪` → `全屏裁剪`，确保任何场景都能成功出图。

</td>
<td width="50%">

### 📐 一键全屏截图
全屏截图自动管理文件名和保存路径，无需手动指定。

### 🧹 智能自动清理
默认保留最新 8 张截图，超出自动删除最旧文件，不占磁盘空间。

### 🚀 零额外依赖
仅需 `Pillow`，Windows API 全部通过 `ctypes` 直接调用，无需编译。

</td>
</tr>
</table>

---

## ⚡ 快速开始

### 📋 前置要求

| 依赖 | 版本 | 说明 |
|------|------|------|
| Python | >= 3.8 | 推荐 3.10+ |
| Pillow | 任意 | `pip install Pillow` |
| 操作系统 | Windows 10 / 11 | 需要 Win32 API 支持 |

### 📦 安装

```bash
# 克隆仓库
git clone https://github.com/Delight0628/x-ray-screenshot.git
cd x-ray-screenshot

# 安装依赖
pip install Pillow
```

### ✅ 验证安装

```bash
cd scripts
python screenshot.py --list
```

如果看到窗口列表输出，说明安装成功！

---

## 💡 使用方法

### 列出所有可见窗口

```bash
python screenshot.py --list
```

输出示例：

```
Visible Windows (24 total)

#    HWND         PID     Size          Class                     Process           Title
---  ------------ -------- ------------- ------------------------- ----------------- ------------------
1    394228       12345    800x600        WeChatMainWndForPC        Weixin            微信
2    285634       23456   1920x1080      Chrome_WidgetWin_1        chrome            GitHub - Chrome
3    193722       11233   900x700        Notepad                   notepad           无标题 - 记事本
```

### 🔍 按窗口标题截取（模糊匹配）

```bash
python screenshot.py --title "微信"
python screenshot.py -t "Edge"
```

### 🖥️ 按进程名截取

```bash
python screenshot.py --process "Weixin"
python screenshot.py -p "chrome"
```

### 🎯 按 HWND 精准定位

```bash
python screenshot.py --hwnd 394228
```

### 🔬 X-Ray 透视模式

> 💡 对于最小化窗口，工具会临时恢复窗口 (0.5 秒) → 截图 → 自动还原最小化状态，**用户完全无感**。

```bash
python screenshot.py --title "微信" --xray
python screenshot.py -t "记事本" -x
```

### 📐 全屏截图

```bash
python screenshot.py --full
python screenshot.py -f
```

### 📁 自定义输出路径

```bash
python screenshot.py --full -o C:\Users\Pictures\screenshot.png
python screenshot.py -t "微信" -o D:\tmp\weixin.png
```

### 📋 完整参数速查表

| 参数 | 缩写 | 说明 | 示例 |
|------|------|------|------|
| `--list` | `-l` | 列出所有可见窗口 | `-l` |
| `--title <关键词>` | `-t` | 按窗口标题模糊匹配 | `-t "微信"` |
| `--process <名称>` | `-p` | 按进程名匹配 | `-p "Weixin"` |
| `--class <类名>` | `-c` | 按窗口类名匹配 | `-c "Chrome_WidgetWin_1"` |
| `--hwnd <句柄>` | — | 按 HWND 精准定位 | `--hwnd 394228` |
| `--full` | `-f` | 全屏截图 | `-f` |
| `--xray` | `-x` | X-Ray 透视模式 | `-x` |
| `--method <方法>` | — | 强制指定截图方式 | `--method bbox` |
| `--workspace` | `-w` | 保存到工作目录 | `-w` |
| `--output <路径>` | `-o` | 自定义输出路径 | `-o D:\shot.png` |

---

## 🏗️ 截图原理

X-Ray Screenshot 采用**三级降级策略**，确保在各种场景下都能成功截图：

```
┌──────────────────────────────────────────────┐
│  🥇 Method 1: PrintWindow API (X-Ray)        │
│  → PW_RENDERFULLCONTENT + GetDIBits          │
│  → 穿透遮挡，截取完整窗口内容               │
├──────────────────────────────────────────────┤
│  🥈 Method 2: ImageGrab.bbox                 │
│  → PIL ImageGrab.grab(bbox=...)              │
│  → 仅裁剪可见区域                             │
├──────────────────────────────────────────────┤
│  🥉 Method 3: Fullscreen Crop                │
│  → 全屏截图 + 区域裁剪                       │
│  → 兜底方案，确保一定能出图                   │
└──────────────────────────────────────────────┘
```

### 🧠 窗口匹配算法

多维度打分系统，自动选择最佳匹配窗口：

| 匹配维度 | 完全匹配得分 | 子串包含得分 | 单词命中得分 |
|----------|------------|-------------|-------------|
| 标题 (title) | 100 | 50 | 10 × 单词数 |
| 进程名 (process) | 80 | 60 | — |
| 类名 (class_name) | 70 | — | — |

---

## 🤖 AI Skill 集成

本项目原生兼容 [SKILL.md](./SKILL.md) 规范，可直接作为 AI Agent 的截图技能使用：

| 平台 | 安装方式 |
|------|---------|
| **WorkBuddy** | 将此文件夹放入 `~/.workbuddy/skills/` |
| **Claude Code** | 将此文件夹放入 `~/.claude/skills/` |
| **OpenClaw** | 支持 SKILL.md 格式的任意 Agent |

```bash
# 作为 Hermes Agent Skill 使用
# 将 x-ray-screenshot 文件夹复制到 Hermes skills 目录即可
```

---

## 📁 项目结构

```
x-ray-screenshot/
├── SKILL.md              # 🤖 AI Skill 定义文件
├── README.md             # 📖 本文档
├── LICENSE               # 📜 MIT 开源协议
├── .gitignore            # 🙈 Git 忽略规则
└── scripts/
    └── screenshot.py     # 🐍 核心脚本（单文件，~500 行）
```

---

## ⚠️ 已知限制

| 场景 | 行为 |
|------|------|
| Electron GPU 加速窗口 (VS Code 等) | PrintWindow 可能返回黑屏，自动降级到 bbox |
| 完全隐藏的窗口（非最小化） | 无法截取 |
| 多显示器环境 | 全屏模式会包含所有显示器内容 |

---

## 🤝 贡献

欢迎贡献！无论是报告 Bug、提出新功能建议，还是提交代码，都非常感谢。

### 如何贡献

1. **Fork** 本仓库
2. **创建** 功能分支 (`git checkout -b feature/amazing-feature`)
3. **提交** 更改 (`git commit -m 'feat: 添加某个炫酷功能'`)
4. **推送** 到分支 (`git push origin feature/amazing-feature`)
5. **打开** Pull Request

### 提交规范

本项目遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `refactor:` 代码重构

---

## 📜 License

[MIT License](LICENSE) © [Delight0628](https://github.com/Delight0628)

---

<div align="center">

**如果这个项目对你有帮助，请给个 ⭐ Star 支持一下！**

Made with ❤️ by [Delight0628](https://github.com/Delight0628)

</div>
