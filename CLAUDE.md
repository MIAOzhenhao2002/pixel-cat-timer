# 像素猫咪番茄钟

> 玻璃态像素风桌面番茄钟 — 计时 + AI 任务规划 + 语音输入 + 护眼提醒

## 项目目标
Windows 桌面左下角的桌面小部件。功能：
- 🍅 番茄钟倒计时（默认 45 分钟工作 / 5 分钟休息）
- 🐱 像素猫咪吉祥物，工作时跳跃动画
- 📝 AI 任务规划（DeepSeek 自动拆解 + 优先级排序）
- 🎤 语音输入（Web Speech API，中文普通话）
- 📋 每日任务清单（优先级色标 + 预计耗时）
- 👀 护眼提醒（20-20-20 法则弹窗）
- 📊 每日统计（专注分钟、完成任务、连续天数）
- 🔊 8-bit 音效（可开关）
- 💾 数据导出/导入（JSON）
- ⌨ 键盘快捷键

## 技术栈
| 层 | 技术 |
|---|---|
| 桌面窗口 | Python + pywebview（Edge WebView2） |
| 界面 | 单文件 HTML/CSS/JS，玻璃态毛玻璃风格 |
| 字体 | Press Start 2P（Google Fonts CDN） |
| 存储 | localStorage（浏览器本地） |
| AI | DeepSeek API（deepseek-chat，约 ¥0.001/次） |
| 语音 | Web Speech API（zh-CN，Edge 内置，免费） |
| 音效 | Web Audio API（8-bit 方波，零文件依赖） |

## 文件结构
```
像素番茄钟/
├── 像素番茄钟.py    ← Python 启动器 + DeepSeek API 桥接
├── app.html         ← 完整应用界面 + 全部逻辑
├── install.bat      ← 一键安装 pywebview
├── 启动项目.bat     ← 在项目目录启动 Claude Code
└── CLAUDE.md        ← 项目文档
```

## 启动方式
1. 首次：双击 `install.bat`
2. 日常：双击 `像素番茄钟.py`
3. 窗口出现在屏幕左下角，置顶显示

## 使用说明
- **开始专注**：点 ▶ 或按空格键
- **任务规划**：点 📝 今日计划 → 说话/打字 → 智能拆解 → 确认
- **语音输入**：在计划弹窗中点 🎤，说中文
- **快速添加**：底部输入框直接加单条任务
- **打勾完成**：点复选框
- **护眼提醒**：工作时间结束自动弹窗
- **设置**：点 ⚙ 调整时长、填 API Key、开关音效
- **导出**：设置面板中 📤 导出 JSON 备份

## 快捷键
| 键 | 功能 |
|---|---|
| 空格 | 开始 / 暂停 |
| R | 重置计时器 |
| ? | 显示快捷键提示 |
| Enter | 在输入框中添加任务 |

## 工作日志

### 2026-06-10（多轮迭代）
**已完成：**
- 番茄钟计时 + 状态机（idle/working/paused/break/breakPaused）
- Canvas 像素猫（零图片依赖，6种表情：idle/working/urgent/resting/happy/think/blink）
- 猫行为：待机眨眼、专注静止、最后30秒狂跳+气泡提醒、休息打盹
- 任务管理 + localStorage 持久化
- DeepSeek API 任务智能拆解（优先级+预估时间）
- 语音输入（Web Speech API zh-CN）
- 8-bit 音效（Web Audio API）
- 每日统计（专注分钟/完成任务/连续天数）
- 设置面板（工作时长/休息时长/API Key/音效开关）
- 数据导出/导入（JSON）
- 护眼提醒弹窗（20-20-20法则）
- 键盘快捷键（空格=暂停 R=重置 F=折叠）
- frameless 窗口（无 Windows 标题栏）
- 窗口 370x680 右下角
**折叠透明猫方案 ✅ 已修复：**
- 技术路线：F → pywebview 缩到 1px → subprocess 启动 Tkinter 透明猫
- 透明猫：Tkinter `-transparentcolor` 色键抠像，可拖动（200ms 延迟防误触），双击展开
- 展开恢复：`check_fold()` → `evaluate_js()` 直接去 CSS + `resize` + 恢复 `_saved_x/_saved_y` 位置
- 关闭安全：`close_window()` 先杀猫进程再 destroy 窗口
- 交互统一：双击猫 = F 键 = 切换折叠/展开

**文件状态：**
- `像素番茄钟.py`：frameless, 370x680, on_top, min_size(1,1), 右下角
- `app.html`：玻璃态像素 UI, Canvas 猫, 完整功能
- 透明猫 Tkinter 代码内嵌在 `fold_window()` 的 cat_code 字符串中
