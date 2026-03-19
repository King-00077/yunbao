#!/usr/bin/env python3
"""
更新用户信息脚本
- 将普通用户的用户名改为赵一至赵十
- 将运维人员的用户名改为运维
- 将所有用户密码改为111111
"""

import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yunbao_system.settings')
django.setup()

from core.models import User
from django.contrib.auth.hashers import make_password

def update_users():
    """更新用户信息"""
    try:
        # 更新运维人员
        operator_users = User.objects.filter(role='operator')
        for user in operator_users:
            user.username = '运维'
            user.password = make_password('111111')
            user.save()
        print(f"已更新 {operator_users.count()} 个运维人员")
        
        # 更新普通用户
        employee_users = User.objects.filter(role='employee')
        for i, user in enumerate(employee_users, 1):
            if i <= 10:
                user.username = f'赵{i}'
                user.password = make_password('111111')
                user.save()
        print(f"已更新 {min(10, employee_users.count())} 个普通用户")
        
        # 更新管理员密码
        admin_users = User.objects.filter(role='admin')
        for user in admin_users:
            user.password = make_password('111111')
            user.save()
        print(f"已更新 {admin_users.count()} 个管理员的密码")
        
        print("用户信息更新完成！")
        
    except Exception as e:
        print(f"更新失败：{e}")

if __name__ == "__main__":
    update_users()
