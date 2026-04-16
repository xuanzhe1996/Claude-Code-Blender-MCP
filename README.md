# Claude Code × Blender MCP 桥接器

让 Claude Code（命令行 AI 编程助手）通过 MCP 协议直接操控 Blender。

## 这是什么？

原版 `blender-mcp`（`uvx blender-mcp`）是 socket 客户端模式，无法与 Claude Code 的 stdio 通信方式兼容。本项目提供了一个 **Python 桥接器**，将 Claude Code 的 stdin/stdout 通信实时转换为 Blender 的 socket 通信，让两者无缝对接。

## 功能

- ✅ 自然语言操控 Blender（建模、删除、修改材质等）
- ✅ 获取当前场景信息（物体列表、材质、灯光等）
- ✅ 在 Blender 中执行任意 Python（bpy）代码
- ✅ 纯 Python 实现，无额外依赖
- ✅ 支持 MCP 标准协议（JSON-RPC over stdio）

## 快速开始

### 环境要求

- Python 3.x
- Blender（已安装 blender-mcp addon 并启动 Server）
- Claude Code CLI

### 三步配置

**1. Blender 端**：打开 Blender → 启用 blender-mcp addon → 侧边栏按 N → 点击 "Start Server"（默认监听端口 9876）

**2. 创建桥接器**：
```bash
# 下载桥接器到本地
curl -o /tmp/blender_mcp_bridge.py https://raw.githubusercontent.com/YOUR_USERNAME/Claude-Code-Blender-MCP/main/blender_mcp_bridge.py
```

或者直接克隆本仓库：
```bash
git clone https://github.com/YOUR_USERNAME/Claude-Code-Blender-MCP.git
```

**3. 注册到 Claude Code**：
```bash
claude mcp add blender python3 /tmp/blender_mcp_bridge.py
```

**4. 验证**：
```bash
claude mcp list
# 应显示: blender: python3 /tmp/blender_mcp_bridge.py - ✓ Connected
```

### 开始使用

```bash
claude
```

然后直接用自然语言跟 Blender 对话：
- "帮我查看当前场景里有哪些物体"
- "创建一个半径 1.5 米的球体，放在 (3, 0, 1)"
- "给选中的物体加一个金属材质，粗糙度 0.3"

## Blender 端支持的命令

| 命令类型 | 说明 |
|---------|------|
| `get_scene_info` | 获取场景信息 |
| `get_object_info` | 获取指定对象信息 |
| `execute_code` | 执行 Python 代码 |
| `get_polyhaven_status` | 检查 PolyHaven 集成状态 |
| `get_viewport_screenshot` | 获取视口截图 |

## 原理

```
Claude Code (stdio) ←→ 桥接器 (Python) ←→ Blender (socket:9876)
```

桥接器实现了一个标准的 MCP 服务器（JSON-RPC over stdio），将 Claude Code 发来的 `tools/list` 和 `tools/call` 请求，翻译成 Blender addon 的 socket 命令格式，实现双向通信。

## 常见问题

**Q: Claude Code 提示连不上？**
→ 确保 Blender 已打开，addon 已启用，Server 已启动（端口 9876）。用 `lsof -i :9876` 检查。

**Q: 复杂操作翻车了？**
→ AI 生成的 bpy 代码不是每次都对，尤其是骨骼绑定、节点材质编辑器等复杂操作。建议拆分成简单步骤逐步指导 AI。

**Q: 想加更多工具？**
→ 在 `blender_mcp_bridge.py` 的 `tools/list` 和 `tools/call` 中添加新的工具定义即可。

## License

MIT
