# GitLab 批量用户注册工具

一个通过 GitLab API 批量注册用户的 Python 脚本，支持从多种格式的文件中读取用户信息。

## 功能特性

- 📁 支持多种文件格式：JSON、CSV、TXT
- 🚀 直接调用 GitLab API 进行批量注册
- 📝 详细的日志记录和错误处理
- 🔒 支持管理员访问令牌认证
- ⚡ 可配置请求延迟，避免 API 限制
- ✅ 包含 dry-run 模式，便于测试

## 安装要求

- Python 3.6+
- requests 库

```bash
pip install requests
```

## 快速开始

### 1. 生成示例文件

```bash
# 方法一：使用脚本生成示例文件
python3 gitlab_batch_register.py --generate-samples

# 方法二：使用预制的示例文件
# example_users.json - JSON 格式示例
# example_users.csv - CSV 格式示例
# example_users.txt - 简单文本格式示例
```

### 2. 获取 GitLab 管理员令牌

1. 登录 GitLab 管理员账户
2. 进入 **User Settings** > **Access Tokens**
3. 点击 **Add personal access token**
4. 设置令牌名称和过期时间
5. 选择权限：`api`, `read_api`, `read_user`（可选：`sudo`）

**注意**: GitLab 没有 `create_user` 权限，用户创建功能包含在 `api` 权限中

6. 复制生成的令牌（格式：`glpat-xxxxxxxxxxxxxxxxxxxx`）

### 3. 设置环境变量

#### 方法一：使用 .env 文件（推荐）
```bash
# 创建 .env 文件
echo "GITLAB_URL='https://your-gitlab.com'" > .env
echo "GITLAB_ADMIN_TOKEN='your_token_here'" >> .env

# 脚本会自动从 .env 文件加载环境变量
python3 gitlab_batch_register.py --users-file users.json
```

#### 方法二：手动设置环境变量
```bash
export GITLAB_URL='https://your-gitlab.com'
export GITLAB_ADMIN_TOKEN='your_token_here'
```

#### 方法三：使用启动脚本（如果存在）
```bash
source setup_env.sh
```

### 4. 准备用户数据

#### JSON 格式 (recommended)
```json
[
  {
    "email": "user@company.com",
    "password": "35QSzW3tWn5W76B",
    "name": "用户姓名",
    "username": "username"
  }
]
```

#### CSV 格式
```csv
email,password,name,username
user@company.com,35QSzW3tWn5W76B,用户姓名,username
```

#### TXT 格式
```txt
user@company.com:35QSzW3tWn5W76B
```

### 5. 执行批量注册

```bash
# 测试连接和文件格式
python3 gitlab_batch_register.py --users-file example_users.json --dry-run

# 执行注册
python3 gitlab_batch_register.py --users-file example_users.json
```

## 命令行参数

| 参数 | 必需 | 描述 | 示例 |
|------|------|------|------|
| `--gitlab-url` | - | GitLab 实例 URL | `https://gitlab.company.com` |
| `--admin-token` | - | GitLab 管理员访问令牌 | `glpat-xxxxxxxxxxxxxxxxxxxx` |
| `--users-file` | ✓ | 用户信息文件路径 | `users.json` |
| `--delay` | - | 请求间隔时间（秒） | `1.5` |
| `--dry-run` | - | 仅测试，不实际注册 | - |
| `--generate-samples` | - | 生成示例文件 | - |

## 使用示例

### 基本用法
```bash
# 使用环境变量
python3 gitlab_batch_register.py --users-file users.json

# 使用命令行参数
python3 gitlab_batch_register.py \
  --gitlab-url "https://gitlab.company.com" \
  --admin-token "glpat-your-token" \
  --users-file users.json
```

### 高级用法
```bash
# 使用延迟避免 API 限制
python3 gitlab_batch_register.py \
  --users-file users.json \
  --delay 2.0

# 仅测试不实际注册
python3 gitlab_batch_register.py \
  --users-file users.json \
  --dry-run
```

## 支持的用户字段

| 字段 | 必需 | 描述 |
|------|------|------|
| `email` | ✓ | 用户邮箱地址 |
| `password` | ✓ | 用户密码 |
| `name` | - | 用户显示名称（默认从邮箱生成） |
| `username` | - | GitLab 用户名（默认使用邮箱前缀） |
| `skip_confirmation` | - | 是否跳过邮箱确认（默认 true） |

## 日志和输出

脚本会生成详细的日志文件 `gitlab_registration.log`，包含：
- 连接状态
- 每个用户的注册结果
- 错误信息和异常

控制台会显示：
- 注册进度
- 最终统计结果
- 成功/失败/跳过的用户数量

## 安全注意事项

- 🔐 请妥善保管管理员访问令牌
- 🔒 建议使用环境变量存储令牌，不要在命令行中直接使用
- 📝 密码文件应妥善保管，使用后删除
- 🚀 仅在测试环境或获得授权的情况下使用

## 故障排除

### 常见问题

**Q: 连接 GitLab 失败**
A: 检查 GitLab URL 和访问令牌是否正确，确保令牌具有 api 权限

**Q: 用户注册失败**
A: 检查用户邮箱格式是否正确，密码是否符合 GitLab 密码策略

**Q: 权限不足**
A: 确保令牌具有 `api` 权限，并且创建者是管理员

**Q: 环境变量未生效**
A: 使用 `source setup_env.sh` 或手动设置环境变量

## 许可证

MIT License