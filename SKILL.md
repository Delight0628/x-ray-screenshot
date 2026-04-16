---
name: x-ray-screenshot
version: 2.4.0
description: |
  Windows 11 定向窗口精准截图工具（X-Ray 透视模式）。
  支持按进程名/窗口标题/类名/HWND 指定目标窗口截图，
  全屏截图，以及 X-Ray 透视模式截取被遮挡或最小化的窗口。
  Use when the user asks to: 截图, screenshot, 截屏, 窗口截图, 
  截取某个窗口, xray screenshot, 透视截图, 最小化窗口截图.
---

# X-Ray Screenshot Skill — AI 执行指令

## 触发条件

当用户要求**截图**、**截取某个窗口**、**截屏**、**透视截图**时，调用此 skill。

## 前置依赖

- **操作系统**: Windows 10 / Windows 11
- **Python**: >= 3.8
- **Python 包**: `pip install Pillow`

> **注意**: 无需安装任何其他依赖。Windows API 通过 `ctypes` 直接调用。

## 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/Delight0628/x-ray-screenshot.git
cd x-ray-screenshot/scripts

# 安装依赖
pip install Pillow
```

### 使用方式

```bash
python screenshot.py [选项]
```

## 命令参数

| 参数 | 缩写 | 说明 | 示例 |
|------|------|------|------|
| `--list` | `-l` | 列出所有可见窗口 | `python screenshot.py -l` |
| `--title <关键词>` | `-t` | 按窗口标题模糊匹配 | `python screenshot.py -t "微信"` |
| `--process <进程名>` | `-p` | 按进程名匹配 | `python screenshot.py -p "Weixin"` |
| `--class <类名>` | `-c` | 按窗口类名匹配 | `python screenshot.py -c "Chrome_WidgetWin_1"` |
| `--hwnd <句柄>` | — | 按 HWND 精准定位 | `python screenshot.py --hwnd 394228` |
| `--full` | `-f` | 全屏截图 | `python screenshot.py -f` |
| `--xray` | `-x` | X-Ray 透视模式 | `python screenshot.py -t "微信" -x` |
| `--method <方式>` | — | 指定截图方法 | `--method printwindow/bbox/auto` |
| `--workspace` | `-w` | 保存到工作目录 | `python screenshot.py -t "Edge" -w` |
| `--output <路径>` | `-o` | 自定义输出路径 | `python screenshot.py -f -o C:\tmp\shot.png` |

## 执行步骤

1. **判断用户意图**
   - 用户只说「截图」→ 默认全屏 (`--full`)
   - 用户提到具体窗口 → 使用 `--title` 匹配
   - 用户要求透视/被遮挡的窗口 → 加 `--xray`
   - 用户需要看有哪些窗口可截 → 先执行 `--list`

2. **构建命令并执行**

   ```bash
   # 示例：截取微信窗口
   python ~/.workbuddy/skills/screenshot/scripts/screenshot.py --title "微信"

   # 示例：X-Ray 透视模式（截取被遮挡的窗口）
   python ~/.workbuddy/skills/screenshot/scripts/screenshot.py --title "微信" --xray

   # 示例：列出所有可见窗口供用户选择
   python ~/.workbuddy/skills/screenshot/scripts/screenshot.py --list
   ```

3. **处理输出**
   - 脚本会返回保存路径、图片尺寸、文件大小
   - 将截图文件通过 deliver_attachments 发送给用户

## 核心能力说明

### 1. 多维度窗口匹配
支持 **标题子串匹配**、**进程名匹配**、**类名匹配**、**HWND 精准定位** 四种方式，
自动打分排序，选择最佳匹配结果。

### 2. X-Ray 透视模式 (`--xray`)
使用 Windows PrintWindow API 直接渲染窗口内容，即使窗口被其他窗口遮挡也能正确截取。
对于最小化窗口，自动临时恢复 → 截图 → 还原最小化状态（用户无感）。

### 3. 三级降级截图链
```
PrintWindow (X-Ray) → ImageGrab.bbox (区域) → fullscreen + crop (兜底)
```
确保在各种情况下都能成功截图。

### 4. 自动清理
默认保留最新 8 张截图，超出后自动删除最旧的文件。

## 输出示例

```
[CAPTURE-X-RAY] "微信"
  HWND=394228 PID=12345 Size=800x600

  [OK] Saved: C:/Users/xxx/workdir/screenshot_微信_223500.png | Window=800x600 Image=800x600 | 142.3 KB
```

## 已知限制

| 场景 | 行为 |
|------|------|
| Electron GPU 加速窗口 (如 VS Code) | PrintWindow 可能返回黑屏，自动降级到 bbox 方式 |
| 完全隐藏（非最小化）的窗口 | 无法截取 |
| 多显示器 | 全屏模式会包含所有显示器 |

## 故障排除

| 问题 | 解决方案 |
|------|----------|
| `Error: pip install Pillow` | 运行 `pip install Pillow` |
| `[ERROR] No matching window found` | 用 `--list` 查看可用窗口，调整搜索关键词 |
| 截图全黑 | Electron 应用需用 `--method bbox` 或去掉 `--xray` |
