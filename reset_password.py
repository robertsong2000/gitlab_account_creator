#!/usr/bin/env python3
"""
GitLab 用户密码重置脚本
"""

import os
import sys
from gitlab_batch_register import GitLabUserRegistrar

try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False
    print("警告: python-dotenv 未安装。")

def main():
    # 加载环境变量
    if DOTENV_AVAILABLE:
        load_dotenv()
        print("已从 .env 文件加载环境变量")

    # 获取配置
    gitlab_url = os.environ.get('GITLAB_URL')
    admin_token = os.environ.get('GITLAB_ADMIN_TOKEN')

    if not gitlab_url or not admin_token:
        print("错误: 需要在环境变量中设置 GITLAB_URL 和 GITLAB_ADMIN_TOKEN")
        sys.exit(1)

    # 创建注册器
    registrar = GitLabUserRegistrar(gitlab_url, admin_token)

    # 测试连接
    if not registrar.test_connection():
        print("无法连接到 GitLab")
        sys.exit(1)

    # 获取用户信息
    user_email = input("请输入要重置密码的用户邮箱: ").strip()
    user_id = registrar.get_user_id(user_email)

    if user_id == 0:
        print(f"找不到用户: {user_email}")
        sys.exit(1)

    print(f"找到用户: {user_email} (ID: {user_id})")

    # 获取新密码
    new_password = input("请输入新密码: ").strip()
    if not new_password:
        print("密码不能为空")
        sys.exit(1)

    confirm_password = input("请再次输入新密码确认: ").strip()
    if new_password != confirm_password:
        print("两次输入的密码不一致")
        sys.exit(1)

    # 询问是否强制修改密码
    force_change = input("是否强制用户下次登录时修改密码? (y/N): ").lower() == 'y'

    # 重置密码
    print(f"\n正在为用户 {user_email} 重置密码...")
    success, message = registrar.reset_user_password(user_id, new_password, force_change)

    if success:
        print(f"✅ {message}")
        if force_change:
            print("用户下次登录时需要修改密码")
        else:
            print(f"用户现在可以使用新密码 '{new_password}' 登录")
    else:
        print(f"❌ {message}")

if __name__ == "__main__":
    main()