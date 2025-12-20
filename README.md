# GitLab 批量用户注册工具

这是一个用于批量创建GitLab用户的Python脚本，支持从CSV、JSON或TXT文件读取用户信息并批量注册。

## 功能特点

- 支持从CSV、JSON或TXT文件批量导入用户信息
- 自动将用户添加到指定组并设置权限级别
- 支持强制用户首次登录后修改密码
- 详细的日志记录和错误处理
- 支持组ID或组路径两种方式指定组
- 支持环境变量配置

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 命令行参数方式

```bash
python gitlab_batch_register.py --gitlab-url http://gitlab.poc.cn --admin-token glpat-xxxxxxxxxxxxxxxxxxxx --users-file new_user.csv
```

### 2. 环境变量方式

```bash
export GITLAB_URL='http://gitlab.poc.cn'
export GITLAB_ADMIN_TOKEN='glpat-xxxxxxxxxxxxxxxxxxxx'
python gitlab_batch_register.py --users-file new_user.csv
```

### 3. 使用.env文件

创建`.env`文件：
```
GITLAB_URL=http://gitlab.poc.cn
GITLAB_ADMIN_TOKEN=glpat-xxxxxxxxxxxxxxxxxxxx
```

然后运行：
```bash
python gitlab_batch_register.py --users-file new_user.csv
```

## 用户文件格式

### CSV格式

```csv
email,password,name,username,group,access_level,reset_password
test@renault.com,35QSzW3tWn5W76B,test,test,93,20,true
```

### JSON格式

```json
[
  {
    "email": "user1@company.com",
    "password": "35QSzW3tWn5W76B",
    "name": "张三",
    "username": "zhangsan",
    "group": "dev-team",
    "access_level": "20",
    "reset_password": "true"
  }
]
```

### TXT格式

```
user1@company.com:35QSzW3tWn5W76B
user2@company.com:35QSzW3tWn5W76B
```

## 字段说明

- `email`: 用户邮箱（必填）
- `password`: 用户密码（必填）
- `name`: 用户姓名（必填）
- `username`: 用户名（可选，默认使用邮箱前缀）
- `group`: 组ID或组路径（可选）
- `access_level`: 权限级别（可选，默认为20）
  - 10: Guest（访客）
  - 20: Reporter（报告者）
  - 30: Developer（开发者）
  - 40: Maintainer（维护者）
  - 50: Owner（所有者）
- `reset_password`: 是否强制用户首次登录后修改密码（可选，默认为true）
  - true: 强制修改
  - false: 不强制修改

## 强制修改密码功能

当`reset_password`字段设置为`true`时，用户首次登录后将被强制修改密码。这提高了账户安全性，确保只有用户本人知道最终密码。

## 生成示例文件

```bash
python gitlab_batch_register.py --generate-samples
```

## 测试连接

```bash
python gitlab_batch_register.py --dry-run
```

## 日志

所有操作都会记录到`gitlab_registration.log`文件中，包括成功注册的用户和失败的原因。

## 注意事项

1. 确保提供的GitLab管理员令牌有足够的权限
2. 组ID和组路径都可以使用，脚本会自动识别
3. 如果用户已存在，脚本会跳过注册但仍会尝试将用户添加到指定组
4. 建议在大量用户注册前先进行小规模测试