#!/usr/bin/env python3
"""
初始化系统数据脚本
"""
import os
import django

# 配置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'yunbao_system.settings')
django.setup()

from core.models import Department, User, Material
from django.contrib.auth.hashers import make_password

def init_departments():
    """初始化部门数据"""
    departments = [
        {'name': '技术部'},
        {'name': '市场部'},
        {'name': '行政部'}
    ]
    
    for dept_data in departments:
        department, created = Department.objects.get_or_create(
            name=dept_data['name']
        )
        if created:
            print(f'创建部门: {department.name}')
        else:
            print(f'部门已存在: {department.name}')

def init_users():
    """初始化用户数据"""
    # 获取部门
    tech_dept = Department.objects.get(name='技术部')
    market_dept = Department.objects.get(name='市场部')
    admin_dept = Department.objects.get(name='行政部')
    
    # 创建管理员账户
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'password': make_password('admin123'),
            'role': 'admin',
            'is_superuser': True,
            'is_staff': True
        }
    )
    if created:
        print('创建管理员账户: admin')
    else:
        print('管理员账户已存在')
    
    # 创建运维人员账户
    operator_user, created = User.objects.get_or_create(
        username='operator',
        defaults={
            'password': make_password('111111'),
            'department': tech_dept,
            'role': 'operator',
            'phone': '13800138001'
        }
    )
    if created:
        print('创建运维人员账户: operator')
    else:
        print('运维人员账户已存在')
    
    # 创建普通用户
    users = [
        # 技术部用户
        {'username': 'tech1', 'department': tech_dept, 'phone': '13800138002'},
        {'username': 'tech2', 'department': tech_dept, 'phone': '13800138003'},
        {'username': 'tech3', 'department': tech_dept, 'phone': '13800138004'},
        # 市场部用户
        {'username': 'market1', 'department': market_dept, 'phone': '13800138005'},
        {'username': 'market2', 'department': market_dept, 'phone': '13800138006'},
        {'username': 'market3', 'department': market_dept, 'phone': '13800138007'},
        # 行政部用户
        {'username': 'admin1', 'department': admin_dept, 'phone': '13800138008'},
        {'username': 'admin2', 'department': admin_dept, 'phone': '13800138009'},
        {'username': 'admin3', 'department': admin_dept, 'phone': '13800138010'},
        {'username': 'admin4', 'department': admin_dept, 'phone': '13800138011'},
    ]
    
    for user_data in users:
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults={
                'password': make_password('111111'),
                'department': user_data['department'],
                'role': 'employee',
                'phone': user_data['phone']
            }
        )
        if created:
            print(f'创建普通用户: {user.username}')
        else:
            print(f'用户已存在: {user.username}')

def init_materials():
    """初始化物资数据"""
    materials = [
        {'name': '笔记本电脑', 'stock': 50, 'unit': '台', 'warning_threshold': 10},
        {'name': '显示器', 'stock': 30, 'unit': '台', 'warning_threshold': 5},
        {'name': '键盘', 'stock': 100, 'unit': '个', 'warning_threshold': 20},
        {'name': '鼠标', 'stock': 100, 'unit': '个', 'warning_threshold': 20},
        {'name': '打印机', 'stock': 10, 'unit': '台', 'warning_threshold': 2},
        {'name': '纸张', 'stock': 500, 'unit': '包', 'warning_threshold': 50},
        {'name': '笔', 'stock': 200, 'unit': '支', 'warning_threshold': 30},
        {'name': '文件夹', 'stock': 150, 'unit': '个', 'warning_threshold': 25},
    ]
    
    for material_data in materials:
        material, created = Material.objects.get_or_create(
            name=material_data['name'],
            defaults={
                'stock': material_data['stock'],
                'unit': material_data['unit'],
                'warning_threshold': material_data['warning_threshold']
            }
        )
        if created:
            print(f'创建物资: {material.name}')
        else:
            print(f'物资已存在: {material.name}')

def main():
    """主函数"""
    print('开始初始化系统数据...')
    init_departments()
    init_users()
    init_materials()
    print('系统数据初始化完成!')

if __name__ == '__main__':
    main()