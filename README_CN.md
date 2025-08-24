# GitLab MCP 服务器

一个模型上下文协议（MCP）服务器，提供 GitLab API 集成和每用户身份验证，使 AI 模型能够无缝地与 GitLab 仓库、合并请求、问题和项目数据进行交互。

## 背景

### 什么是模型上下文协议（MCP）？

[模型上下文协议（MCP）](https://modelcontextprotocol.io) 是由 Anthropic 开发的一个开放协议，使 AI 应用程序能够安全地访问外部数据源和工具。MCP 充当 AI 模型与各种服务之间的桥梁，允许模型：

- **访问外部数据**：读取文件、从 API 获取信息、查询数据库
- **执行工具**：执行创建工单、运行脚本或修改数据等操作
- **维护上下文**：在对话期间保持相关信息可用
- **确保安全**：提供对资源的受控、经过身份验证的访问

#### 关键 MCP 概念：
- **服务器**：提供资源和工具的应用程序（如这个 GitLab 服务器）
- **客户端**：消费 MCP 服务器的 AI 应用程序（Claude、ChatGPT 等）
- **工具**：可以调用来执行特定操作的函数
- **资源**：可以读取或订阅的数据源
- **传输**：通信方法（HTTP、WebSocket、stdio）

### 什么是 GitLab API？

[GitLab](https://gitlab.com) 是一个全面的 DevOps 平台，提供 Git 仓库管理、CI/CD 流水线、问题跟踪和项目管理。[GitLab API](https://docs.gitlab.com/ee/api/) 是一个 RESTful API，允许以编程方式访问：

#### 核心 GitLab 功能：
- **仓库**：源代码、文件、分支、提交、标签
- **合并请求**：代码审查、批准、讨论、更改
- **问题**：错误跟踪、功能请求、项目规划
- **项目**：元数据、设置、成员、权限
- **CI/CD**：流水线、作业、制品、部署
- **Wiki 和文档**：项目文档和知识库

#### GitLab API 优势：
- **全面性**：以编程方式访问所有 GitLab 功能
- **RESTful 设计**：标准 HTTP 方法和状态码
- **身份验证**：个人访问令牌、OAuth2、JWT
- **速率限制**：内置防滥用保护
- **Webhook**：事件的实时通知

### 为什么结合 MCP + GitLab？

此服务器桥接 MCP 和 GitLab API，实现强大的 AI 辅助开发工作流：

#### 对于 AI 模型：
- **代码理解**：读取和分析仓库中的源代码
- **上下文感知**：访问项目结构、提交历史和文档
- **代码审查**：分析合并请求、建议改进、检查合规性
- **问题智能**：理解项目问题、错误和功能请求
- **项目洞察**：收集指标、跟踪进度、分析开发模式

#### 对于开发者：
- **AI 驱动的代码审查**：获得合并请求的智能反馈
- **自动化文档**：从代码和项目结构生成文档
- **智能问题分类**：使用 AI 辅助对问题进行分类和优先级排序
- **代码质量分析**：AI 驱动的代码质量评估
- **项目规划**：用于冲刺规划和资源分配的 AI 洞察

#### 对于组织：
- **开发智能**：AI 分析开发模式和瓶颈
- **合规性检查**：自动验证编码标准和策略
- **知识管理**：跨项目的 AI 驱动搜索和发现
- **安全分析**：AI 辅助安全审查和漏洞检测
- **多实例支持**：无缝访问多个 GitLab 实例（公共、自托管、不同团队）

## 功能特性

### 核心能力
- **🔐 每用户身份验证**：每个用户提供自己的 GitLab 令牌
- **🌐 多实例支持**：可选的每请求 GitLab 基础 URL 参数，支持多个 GitLab 实例
- **📖 代码读取**：从 GitLab 仓库读取文件内容
- **🗂️ 仓库浏览**：列出文件和目录，支持递归
- **🔄 合并请求管理**：获取详细的 MR 信息和文件更改
- **🎯 问题跟踪**：列出和查看详细的问题信息
- **📊 项目信息**：访问全面的项目元数据
- **🌿 分支管理**：列出和搜索仓库分支
- **💾 提交分析**：获取提交信息，支持可选的差异查看
- **🔍 项目搜索**：在可访问的 GitLab 项目中搜索

### MCP 协议支持
- **✅ MCP 2024-11-05**：最新的 MCP 协议规范
- **🔌 多种传输方式**：HTTP POST 和 WebSocket 连接
- **🛠️ 丰富工具**：10 种不同的 GitLab 工具，具有全面的模式
- **📋 工具发现**：动态工具列表，包含参数模式
- **⚡ 实时性**：WebSocket 支持实时交互

### 安全性和多租户
- **🛡️ 安全身份验证**：多种身份验证方法，带令牌验证
- **👥 多用户支持**：并发用户，权限隔离
- **🔒 无令牌存储**：令牌从不存储在服务器端或记录
- **🎭 权限隔离**：每个用户在各自的 GitLab 权限内操作
- **🚀 可扩展**：安全处理多个并发请求
- **🌍 多实例**：支持每个用户/请求的多个 GitLab 实例

## 快速开始

1. **构建服务器：**
```bash
go build -o gitlab-mcp-server
```

2. **启动服务器：**
```bash
# 基本环境变量
export GITLAB_BASE_URL="https://gitlab.com"  # 默认 GitLab 实例
export PORT="8080"                           # 服务器端口
export GITLAB_TOKEN="your-optional-token"    # 可选的服务器令牌

# SSL 配置（用于自签名证书）
export VERIFY_SSL="false"                    # 禁用 SSL 验证

# 启动服务器
./gitlab-mcp-server
```

3. **使用您的 GitLab 令牌：**

**HTTP 示例：**
```bash
curl -X POST http://localhost:8080/mcp \
  -H "Authorization: Bearer your-gitlab-token" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

**WebSocket 示例：**
```bash
# 使用令牌连接到 WebSocket
ws://localhost:8080/ws?token=your-gitlab-token
```

## 身份验证

🔐 **所有 API 端点都需要身份验证** - 用户必须在每个请求中提供他们的 GitLab 个人访问令牌。

### HTTP 身份验证
- `Authorization: Bearer <your-gitlab-token>`
- `X-GitLab-Token: <your-gitlab-token>`

### WebSocket 身份验证
- 查询参数：`ws://localhost:8080/ws?token=<your-gitlab-token>`
- 子协议：`Sec-WebSocket-Protocol: gitlab-token-<your-gitlab-token>`

### GitLab 令牌要求

您的 GitLab 个人访问令牌需要以下范围：
- `read_api` - 访问经过身份验证的用户 API
- `read_repository` - 读取仓库文件和元数据
- `read_user` - 读取用户信息

## 配置

### 服务器配置
通过环境变量或 YAML 进行可选配置：

```yaml
server:
  port: "8080"
gitlab:
  base_url: "https://gitlab.com"  # 当未指定每请求时使用的默认基础 URL
  # token: "optional-server-token-for-testing"
```

### 环境变量
- `GITLAB_BASE_URL`：默认 GitLab 基础 URL（默认：https://gitlab.com）
- `PORT`：服务器端口（默认：8080）
- `GITLAB_TOKEN`：用于测试连接的可选服务器令牌

### 多实例支持
服务器通过两种方法支持多个 GitLab 实例：

1. **服务器默认值**：配置适用于所有请求的默认 GitLab 基础 URL
2. **每请求覆盖**：在单个工具调用中指定 `gitlab_base_url` 参数

#### 每请求 GitLab 基础 URL
每个工具调用可以选择性地包含 `gitlab_base_url` 参数来覆盖服务器默认值：

```json
{
  "name": "read_file",
  "arguments": {
    "project_id": "group/project",
    "file_path": "README.md",
    "gitlab_base_url": "https://gitlab.example.com"
  }
}
```

这允许用户：
- 从同一服务器访问多个 GitLab 实例
- 在 gitlab.com 和自托管实例之间切换
- 为不同项目或团队使用不同实例
- 为每个实例维护单独的身份验证令牌

## 可用工具

每个工具都遵循 MCP 协议规范，具有详细的参数模式：

### 通用参数
所有工具都支持这些通用参数：
- **`gitlab_base_url`**（可选）- GitLab 基础 URL（例如，'https://gitlab.com' 或 'https://gitlab.example.com'）。如果未提供，使用服务器默认值。

### 仓库和文件操作
- **`read_file`** - 从仓库读取文件内容，支持分支/标签
- **`list_files`** - 浏览仓库结构，支持递归列表选项

### 合并请求操作
- **`get_merge_request`** - 获取详细的 MR 信息，支持可选的文件更改
- **`list_merge_requests`** - 列出项目 MR，支持状态过滤

### 问题操作
- **`list_issues`** - 列出项目问题，支持状态和限制选项
- **`get_issue`** - 获取详细的问题信息，包含描述

### 项目操作
- **`get_project_info`** - 访问全面的项目元数据
- **`search_projects`** - 在可访问的项目中搜索
- **`list_branches`** - 列出仓库分支，支持搜索功能

### 版本控制操作
- **`get_commit`** - 获取提交详细信息，支持可选的差异包含

## MCP 协议详情

### 支持的方法
```json
{
  "initialize": "建立连接并交换能力",
  "tools/list": "发现可用的 GitLab 工具",
  "tools/call": "执行特定的 GitLab 操作",
  "ping": "健康检查和连接测试"
}
```

### 工具调用示例
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "read_file",
    "arguments": {
      "project_id": "group/project",
      "file_path": "src/main.py",
      "ref": "develop"
    }
  }
}
```

### 使用自定义 GitLab 实例的工具调用
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "read_file",
    "arguments": {
      "project_id": "group/project",
      "file_path": "src/main.py",
      "ref": "develop",
      "gitlab_base_url": "https://gitlab.example.com"
    }
  }
}
```

### 响应格式
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "文件: src/main.py (引用: develop)\n\n#!/usr/bin/env python3\n..."
      }
    ]
  }
}
```

## 服务器端点

- **WebSocket**：`ws://localhost:8080/ws?token=<your-gitlab-token>`
- **HTTP**：`http://localhost:8080/mcp`（带 Authorization 头）
- **健康检查**：`http://localhost:8080/health`（无需身份验证）
- **信息**：`http://localhost:8080/`（无需身份验证）

## 使用案例和示例

### AI 代码审查助手
```bash
# 获取合并请求和更改以进行 AI 分析
curl -X POST http://localhost:8080/mcp \
  -H "Authorization: Bearer your-gitlab-token" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"get_merge_request",
      "arguments":{
        "project_id":"mygroup/myproject",
        "merge_request_iid":42,
        "include_changes":true
      }
    }
  }'
```

### 多实例 GitLab 支持
```bash
# 访问自托管的 GitLab 实例
curl -X POST http://localhost:8080/mcp \
  -H "Authorization: Bearer your-enterprise-gitlab-token" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"read_file",
      "arguments":{
        "project_id":"enterprise/internal-project",
        "file_path":"config/production.yaml",
        "gitlab_base_url":"https://gitlab.company.com"
      }
    }
  }'
```

### 项目文档生成器
```bash
# 列出项目结构以生成文档
curl -X POST http://localhost:8080/mcp \
  -H "Authorization: Bearer your-gitlab-token" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"list_files",
      "arguments":{
        "project_id":"mygroup/myproject",
        "recursive":true,
        "ref":"main"
      }
    }
  }'
```

### 问题分析和分类
```bash
# 获取问题以进行 AI 驱动的分析
curl -X POST http://localhost:8080/mcp \
  -H "Authorization: Bearer your-gitlab-token" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "id":1,
    "method":"tools/call",
    "params":{
      "name":"list_issues",
      "arguments":{
        "project_id":"mygroup/myproject",
        "state":"opened",
        "limit":50
      }
    }
  }'
```

## 构建和开发

```bash
make build          # 构建二进制文件
make run            # 运行开发服务器
make test           # 运行测试
make config         # 生成配置文件
make help           # 显示所有命令
```

### 测试身份验证
```bash
# 测试身份验证系统
./test/test_auth.sh

# 使用真实的 GitLab 令牌进行测试
export GITLAB_TOKEN='your-real-gitlab-token'
./test/test_auth.sh real
```

## 安全功能

- ✅ **每请求身份验证** - 服务器端不存储令牌
- ✅ **令牌验证** - 每个请求都验证 GitLab 令牌
- ✅ **用户隔离** - 每个用户使用自己的 GitLab 权限
- ✅ **安全传输** - 支持 HTTPS 和 WSS
- ✅ **无令牌持久化** - 令牌不被记录或存储
- ✅ **速率限制就绪** - 可以与反向代理集成
- ✅ **审计跟踪** - 请求记录，不包含敏感数据

## 要求

- **运行时**：Go 1.21+
- **身份验证**：具有所需范围的 GitLab 个人访问令牌
- **网络**：访问您的 GitLab 实例（gitlab.com 或自托管）
- **MCP 客户端**：兼容的 AI 应用程序或 MCP 客户端

## 多用户支持

服务器同时支持多个用户，每个用户都有自己的 GitLab 令牌：
- **用户之间无共享状态**
- **权限隔离** - 每个用户只能看到他们可访问的项目
- **GitLab API 强制执行** - 用户权限由 GitLab 强制执行
- **并发请求** 通过每用户身份验证安全处理
- **可扩展架构** - 可以处理多个同时连接

## 故障排除

### 常见问题

**身份验证失败**
- 验证您的 GitLab 令牌是否有效并具有所需范围
- 检查令牌是否有权访问指定的项目
- 确保 GitLab 基础 URL 对您的实例是正确的
- 对于自定义实例，验证 `gitlab_base_url` 参数格式正确

**连接问题**
- 验证到 GitLab 实例的网络连接
- 检查出站 HTTPS 连接的防火墙设置
- 确认 GitLab 实例可以从服务器访问
- 对于自托管实例，确保 URL 可访问并使用 HTTPS
- 对于自签名证书的 SSL 证书问题，设置 `VERIFY_SSL=false`

**SSL 证书错误**
- 如果您在使用自托管 GitLab 实例时看到"证书验证失败"错误

**推荐解决方案 - 导入 CA 证书：**

**步骤 1：从 GitLab 实例提取证书：**
```bash
# 从您的 GitLab 实例提取证书
echo | openssl s_client -connect gitlab.company.com:443 -servername gitlab.company.com 2>/dev/null | openssl x509 -outform PEM > gitlab-ca.crt

# 验证证书是否正确提取
openssl x509 -in gitlab-ca.crt -text -noout | grep "Subject:"

# 检查证书详情
openssl x509 -in gitlab-ca.crt -text -noout | head -20
```

**步骤 2：安装证书（选择您的操作系统）：**

**macOS：**
```bash
# 方法 1：使用 Keychain Access GUI
# 1. 下载您的 GitLab 实例的 CA 证书（.crt 或 .pem 文件）
# 2. 双击证书文件以打开 Keychain Access
# 3. 选择"System"钥匙串并点击"Add"
# 4. 找到证书，双击它，展开"Trust"
# 5. 将"Secure Sockets Layer (SSL)"设置为"Always Trust"

# 方法 2：使用命令行
# 首先下载 CA 证书
curl -k https://gitlab.company.com/path/to/ca-cert.crt -o gitlab-ca.crt

# 导入到系统钥匙串
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain gitlab-ca.crt

# 或导入到用户钥匙串
security add-trusted-cert -d -r trustRoot -k ~/Library/Keychains/login.keychain gitlab-ca.crt
```

**Ubuntu/Linux：**
```bash
# 下载 CA 证书
curl -k https://gitlab.company.com/path/to/ca-cert.crt -o gitlab-ca.crt

# 复制到系统 CA 目录
sudo cp gitlab-ca.crt /usr/local/share/ca-certificates/gitlab-ca.crt

# 更新 CA 证书
sudo update-ca-certificates

# 验证证书是否已添加
ls /etc/ssl/certs/ | grep gitlab
```

**步骤 3：将证书与 GitLab MCP 服务器一起使用：**
```bash
# 选项 1：直接使用提取的证书
export CA_CERT_FILE="./gitlab-ca.crt"
./gitlab-mcp-server

# 选项 2：在配置文件中使用
cat > config.yaml <<EOF
gitlab:
  base_url: "https://gitlab.company.com"
  verify_ssl: true
  ca_cert_file: "./gitlab-ca.crt"
EOF
./gitlab-mcp-server -config config.yaml

# 选项 3：使用系统证书存储（安装上述内容后）
# 无需额外配置 - 将使用系统证书
./gitlab-mcp-server
```

**替代方案 - 自定义 CA 包（推荐）：**
```bash
# 设置自定义 CA 包路径
export SSL_CERT_FILE="/path/to/your/ca-bundle.pem"
export SSL_CERT_DIR="/path/to/your/ca-certificates/"
export CA_BUNDLE="/path/to/your/ca-bundle.pem"

./gitlab-mcp-server
```

**最后手段 - 禁用 SSL 验证：**
- 在环境变量或配置文件中设置 `VERIFY_SSL=false`
- 示例：`export VERIFY_SSL=false` 或在 config.yaml 中添加 `verify_ssl: false`
- ⚠️ **警告**：这会完全禁用 SSL 证书验证，应仅在开发中使用

**权限被拒绝**
- 确保您的 GitLab 令牌有权访问请求的项目
- 检查项目可见性设置（私有/内部/公共）
- 验证令牌范围包含必要的权限
- 对于多实例设置，确认令牌对指定的 GitLab 实例有效

**多实例问题**
- 验证 `gitlab_base_url` 参数使用正确的格式（例如，https://gitlab.example.com）
- 确保 GitLab 令牌有权访问指定的实例
- 检查自定义 GitLab 实例是否可以从服务器访问
- 确认与 GitLab 实例版本的 API 兼容性

### 调试模式
```bash
# 启用调试日志记录
GITLAB_DEBUG=true ./gitlab-mcp-server
```

## 贡献

我们欢迎贡献！请参阅我们的[贡献指南](CONTRIBUTING.md)了解：
- 代码风格指南
- 测试要求
- 拉取请求流程
- 问题报告

## 许可证

本项目根据 MIT 许可证授权 - 详情请参阅 [LICENSE](LICENSE) 文件。

## Python 客户端

在 `python-client/` 目录中提供了一个全面的 Python 客户端，它与 DeepSeek API 集成，用于 AI 驱动的代码审查：

- **🤖 AI 代码审查**：由 DeepSeek 的高级语言模型提供支持
- **📊 多种审查类型**：安全性、性能、最佳实践、错误检测
- **🔄 全面覆盖**：审查文件、合并请求、提交和整个项目
- **🌐 多实例支持**：与多个 GitLab 实例配合使用
- **📋 灵活输出**：Markdown、JSON 和文本格式

### 使用 Python 客户端快速开始

```bash
# 设置
cd python-client
pip install -r requirements.txt

# 使用 .env 文件配置（推荐）
cp env.example .env
# 使用您的 GitLab 令牌和 LLM API 密钥编辑 .env

# 启动 Web 应用（推荐）
python run_web_app.py
# 打开 http://localhost:3000

# 或使用示例
./run_examples.sh setup
./run_examples.sh merge-request
```

有关详细文档，请参阅 [`python-client/README.md`](python-client/README.md)。

## 相关项目

- **[模型上下文协议](https://modelcontextprotocol.io)** - 官方 MCP 规范
- **[GitLab API 文档](https://docs.gitlab.com/ee/api/)** - 完整的 GitLab API 参考
- **[go-gitlab](https://github.com/xanzy/go-gitlab)** - Go GitLab API 客户端库
- **[MCP 服务器](https://github.com/modelcontextprotocol/servers)** - 官方 MCP 服务器实现
- **[DeepSeek API](https://api.deepseek.com)** - 用于代码分析的 DeepSeek AI API

## 支持

对于支持和问题：
- 📖 **文档**：查看此 README 和内联代码文档
- 🐛 **问题**：通过 GitHub Issues 报告错误和请求功能
- 💬 **讨论**：在 GitHub Discussions 中提问
- 🔧 **测试**：使用 `./test/test_auth.sh` 验证您的设置

