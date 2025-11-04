#!/usr/bin/env python3
"""
GitLab 批量用户注册脚本
功能：从文件中读取邮箱和密码，通过 GitLab API 批量注册用户
"""

import argparse
import json
import csv
import sys
import requests
import time
import os
from typing import List, Dict, Tuple
import logging
from urllib.parse import urljoin

try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False
    print("警告: python-dotenv 未安装。可以通过 'pip install python-dotenv' 安装以支持 .env 文件自动加载。")


class GitLabUserRegistrar:
    def __init__(self, gitlab_url: str, admin_token: str):
        """
        初始化 GitLab 用户注册器

        Args:
            gitlab_url: GitLab 实例的 URL
            admin_token: GitLab 管理员访问令牌
        """
        self.gitlab_url = gitlab_url.rstrip('/')
        self.admin_token = admin_token
        self.api_base = f"{self.gitlab_url}/api/v4"

        # 设置请求头
        self.headers = {
            'Authorization': f'Bearer {admin_token}',
            'Content-Type': 'application/json'
        }

        # 设置日志
        self.setup_logging()

    def setup_logging(self):
        """设置日志记录"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('gitlab_registration.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)

    def test_connection(self) -> bool:
        """测试 GitLab 连接和认证"""
        try:
            response = requests.get(f"{self.api_base}/user", headers=self.headers)
            if response.status_code == 200:
                user_data = response.json()
                self.logger.info(f"成功连接到 GitLab，当前用户: {user_data.get('name', 'Unknown')}")
                return True
            else:
                self.logger.error(f"GitLab 连接失败，状态码: {response.status_code}")
                self.logger.error(f"响应内容: {response.text}")
                return False
        except Exception as e:
            self.logger.error(f"连接 GitLab 时发生错误: {str(e)}")
            return False

    def read_users_from_file(self, file_path: str) -> List[Dict[str, str]]:
        """
        从文件中读取用户信息

        Args:
            file_path: 文件路径

        Returns:
            用户列表，每个用户包含 email, password, name(可选)
        """
        users = []

        try:
            if file_path.endswith('.json'):
                users = self.read_json_file(file_path)
            elif file_path.endswith('.csv'):
                users = self.read_csv_file(file_path)
            elif file_path.endswith('.txt'):
                users = self.read_txt_file(file_path)
            else:
                raise ValueError(f"不支持的文件格式: {file_path}")

            self.logger.info(f"成功从 {file_path} 读取 {len(users)} 个用户")
            return users

        except Exception as e:
            self.logger.error(f"读取文件 {file_path} 时发生错误: {str(e)}")
            return []

    def read_json_file(self, file_path: str) -> List[Dict[str, str]]:
        """读取 JSON 格式的用户文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 支持两种 JSON 格式：
        # 1. [{"email": "user1@company.com", "password": "password1", "name": "User1"}, ...]
        # 2. {"users": [{"email": "user1@company.com", "password": "password1"}, ...]}

        if isinstance(data, dict) and 'users' in data:
            users = data['users']
        elif isinstance(data, list):
            users = data
        else:
            raise ValueError("JSON 文件格式不正确")

        # 验证必需字段
        validated_users = []
        for i, user in enumerate(users):
            if 'email' not in user or 'password' not in user:
                self.logger.warning(f"第 {i+1} 个用户缺少必需字段 (email 或 password)，跳过")
                continue

            # 如果没有 name，使用 email 前缀作为 name
            if 'name' not in user:
                email_prefix = user['email'].split('@')[0]
                user['name'] = email_prefix.replace('.', ' ').title()

            validated_users.append(user)

        return validated_users

    def read_csv_file(self, file_path: str) -> List[Dict[str, str]]:
        """读取 CSV 格式的用户文件"""
        users = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            required_fields = ['email', 'password']
            for i, row in enumerate(reader):
                # 检查必需字段
                missing_fields = [field for field in required_fields if field not in row or not row[field].strip()]
                if missing_fields:
                    self.logger.warning(f"第 {i+2} 行缺少字段: {', '.join(missing_fields)}，跳过")
                    continue

                user = {
                    'email': row['email'].strip(),
                    'password': row['password'].strip(),
                }

                # 如果有 name 字段则使用，否则从 email 生成
                if 'name' in row and row['name'].strip():
                    user['name'] = row['name'].strip()
                else:
                    email_prefix = user['email'].split('@')[0]
                    user['name'] = email_prefix.replace('.', ' ').title()

                # 添加其他可选字段
                for field in ['username', 'skip_confirmation']:
                    if field in row and row[field].strip():
                        user[field] = row[field].strip()

                users.append(user)

        return users

    def read_txt_file(self, file_path: str) -> List[Dict[str, str]]:
        """读取简单文本格式的用户文件"""
        users = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                # 支持格式：email:password 或者 email,password
                if ':' in line:
                    email, password = line.split(':', 1)
                elif ',' in line:
                    email, password = line.split(',', 1)
                else:
                    self.logger.warning(f"第 {i} 行格式不正确，跳过: {line}")
                    continue

                email = email.strip()
                password = password.strip()

                if not email or not password:
                    self.logger.warning(f"第 {i} 行邮箱或密码为空，跳过")
                    continue

                user = {
                    'email': email,
                    'password': password,
                    'name': email.split('@')[0].replace('.', ' ').title()
                }

                users.append(user)

        return users

    def register_user(self, user: Dict[str, str]) -> Tuple[bool, str]:
        """
        注册单个用户到 GitLab

        Args:
            user: 用户信息字典

        Returns:
            (是否成功, 消息)
        """
        try:
            # 准备注册数据
            register_data = {
                'email': user['email'],
                'password': user['password'],
                'name': user['name'],
                'username': user.get('username', user['email'].split('@')[0]),
                'skip_confirmation': user.get('skip_confirmation', 'true').lower() == 'true'
            }

            # 调用 GitLab API 创建用户
            response = requests.post(
                f"{self.api_base}/users",
                headers=self.headers,
                json=register_data
            )

            if response.status_code == 201:
                user_data = response.json()
                message = f"成功注册用户: {user['email']} (ID: {user_data.get('id')})"
                self.logger.info(message)
                return True, message
            elif response.status_code == 409:
                message = f"用户已存在: {user['email']}"
                self.logger.warning(message)
                return False, message
            else:
                error_msg = f"注册失败: {user['email']}, 状态码: {response.status_code}"
                try:
                    error_detail = response.json()
                    error_msg += f", 错误: {error_detail.get('message', '未知错误')}"
                except:
                    error_msg += f", 响应: {response.text}"

                self.logger.error(error_msg)
                return False, error_msg

        except Exception as e:
            error_msg = f"注册用户 {user['email']} 时发生异常: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg

    def batch_register(self, users: List[Dict[str, str]], delay: float = 1.0) -> Dict[str, int]:
        """
        批量注册用户

        Args:
            users: 用户列表
            delay: 每次请求之间的延迟（秒）

        Returns:
            注册结果统计
        """
        results = {
            'total': len(users),
            'success': 0,
            'failed': 0,
            'skipped': 0
        }

        self.logger.info(f"开始批量注册 {len(users)} 个用户...")

        for i, user in enumerate(users, 1):
            self.logger.info(f"进度: {i}/{len(users)} - 正在注册: {user['email']}")

            success, message = self.register_user(user)

            if success:
                results['success'] += 1
            else:
                if "已存在" in message:
                    results['skipped'] += 1
                else:
                    results['failed'] += 1

            # 添加延迟避免请求过于频繁
            if i < len(users) and delay > 0:
                time.sleep(delay)

        return results

    def generate_sample_files(self):
        """生成示例文件"""
        # JSON 示例
        json_sample = [
            {
                "email": "user1@company.com",
                "password": "35QSzW3tWn5W76B",
                "name": "张三"
            },
            {
                "email": "user2@company.com",
                "password": "35QSzW3tWn5W76B",
                "name": "李四",
                "username": "lisi"
            }
        ]

        with open('sample_users.json', 'w', encoding='utf-8') as f:
            json.dump(json_sample, f, indent=2, ensure_ascii=False)

        # CSV 示例
        with open('sample_users.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['email', 'password', 'name', 'username'])
            writer.writerow(['user3@company.com', '35QSzW3tWn5W76B', '王五', 'wangwu'])
            writer.writerow(['user4@company.com', '35QSzW3tWn5W76B', '赵六', 'zhaoliu'])

        # TXT 示例
        with open('sample_users.txt', 'w', encoding='utf-8') as f:
            f.write("# 邮箱:密码 格式\n")
            f.write("user5@company.com:35QSzW3tWn5W76B\n")
            f.write("user6@company.com:35QSzW3tWn5W76B\n")

        self.logger.info("已生成示例文件: sample_users.json, sample_users.csv, sample_users.txt")


def main():
    parser = argparse.ArgumentParser(description='GitLab 批量用户注册工具')
    parser.add_argument('--gitlab-url', help='GitLab 实例 URL')
    parser.add_argument('--admin-token', help='GitLab 管理员访问令牌')
    parser.add_argument('--users-file', help='用户信息文件路径 (.json/.csv/.txt)')
    parser.add_argument('--delay', type=float, default=1.0, help='请求间隔时间（秒，默认: 1.0）')
    parser.add_argument('--dry-run', action='store_true', help='仅验证文件和连接，不执行注册')
    parser.add_argument('--generate-samples', action='store_true', help='生成示例文件')

    args = parser.parse_args()

    # 生成示例文件
    if args.generate_samples:
        registrar = GitLabUserRegistrar("", "")
        registrar.generate_sample_files()
        print("示例文件已生成，请根据需要修改后使用。")
        return

    # 尝试从 .env 文件加载环境变量
    if DOTENV_AVAILABLE:
        # 尝试加载 .env 文件
        env_loaded = load_dotenv()
        if env_loaded:
            print("已从 .env 文件加载环境变量")
    else:
        print("提示: 安装 python-dotenv 可自动加载 .env 文件: pip install python-dotenv")

    # 从环境变量获取参数（如果未在命令行提供）
    gitlab_url = args.gitlab_url or os.environ.get('GITLAB_URL')
    admin_token = args.admin_token or os.environ.get('GITLAB_ADMIN_TOKEN')
    users_file = args.users_file

    # 检查必需参数
    if not gitlab_url or not admin_token or not users_file:
        print("错误: 需要提供 --gitlab-url, --admin-token 和 --users-file 参数")
        print("\n使用方法:")
        print("1. 命令行参数:")
        print("   python3 gitlab_batch_register.py --gitlab-url <URL> --admin-token <TOKEN> --users-file <FILE>")
        print("\n2. 环境变量:")
        print("   export GITLAB_URL='https://your-gitlab.com'")
        print("   export GITLAB_ADMIN_TOKEN='your_token_here'")
        print("   python3 gitlab_batch_register.py --users-file <FILE>")
        print("\n使用 --help 查看详细帮助")
        sys.exit(1)

    # 创建注册器
    registrar = GitLabUserRegistrar(gitlab_url, admin_token)

    # 测试连接
    if not registrar.test_connection():
        print("无法连接到 GitLab，请检查 URL 和访问令牌")
        sys.exit(1)

    # 读取用户文件
    users = registrar.read_users_from_file(args.users_file)
    if not users:
        print("未能读取到有效用户信息")
        sys.exit(1)

    # 显示将要注册的用户
    print(f"\n将要注册的用户列表 (前5个):")
    for i, user in enumerate(users[:5], 1):
        print(f"  {i}. {user['email']} - {user['name']}")
    if len(users) > 5:
        print(f"  ... 还有 {len(users) - 5} 个用户")

    if args.dry_run:
        print(f"\n[DRY RUN] 将会注册 {len(users)} 个用户，但实际不会执行")
        return

    # 确认执行
    confirm = input(f"\n确认要注册 {len(users)} 个用户吗？(y/N): ")
    if confirm.lower() != 'y':
        print("操作已取消")
        return

    # 执行批量注册
    results = registrar.batch_register(users, args.delay)

    # 显示结果
    print(f"\n注册完成！统计结果:")
    print(f"  总计: {results['total']}")
    print(f"  成功: {results['success']}")
    print(f"  失败: {results['failed']}")
    print(f"  跳过: {results['skipped']}")
    print(f"\n详细日志请查看: gitlab_registration.log")


if __name__ == "__main__":
    main()