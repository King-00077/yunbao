from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

# 部门表
class Department(models.Model):
    """部门模型"""
    id = models.AutoField(primary_key=True, verbose_name='部门ID')
    name = models.CharField(max_length=50, unique=True, verbose_name='部门名称')
    
    class Meta:
        verbose_name = '部门'
        verbose_name_plural = '部门管理'
    
    def __str__(self):
        return self.name

# 用户表（继承自AbstractUser）
class User(AbstractUser):
    """用户模型"""
    ROLE_CHOICES = (
        ('admin', '管理员'),
        ('employee', '普通用户'),
        ('operator', '运维人员'),
    )
    
    id = models.AutoField(primary_key=True, verbose_name='用户ID')
    username = models.CharField(max_length=50, unique=True, verbose_name='用户名')
    password = models.CharField(max_length=128, verbose_name='密码')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='部门')
    phone = models.CharField(max_length=20, null=True, blank=True, verbose_name='联系电话')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee', verbose_name='角色')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '用户'
        verbose_name_plural = '用户管理'
    
    def __str__(self):
        return self.username

# 物资表
class Material(models.Model):
    """物资模型"""
    id = models.AutoField(primary_key=True, verbose_name='物资ID')
    name = models.CharField(max_length=100, unique=True, verbose_name='物资名称')
    stock = models.IntegerField(default=0, verbose_name='库存数量')
    unit = models.CharField(max_length=20, verbose_name='单位')
    warning_threshold = models.IntegerField(default=10, verbose_name='预警阈值')
    
    class Meta:
        verbose_name = '物资'
        verbose_name_plural = '物资管理'
    
    def __str__(self):
        return self.name
    
    @property
    def status(self):
        """获取物资状态"""
        return '异常' if self.stock < self.warning_threshold else '正常'

# 故障工单表
class FaultTicket(models.Model):
    """故障工单模型"""
    STATUS_CHOICES = (
        ('pending', '待受理'),
        ('processing', '处理中'),
        ('completed', '已完成'),
    )
    
    PRIORITY_CHOICES = (
        ('high', '高'),
        ('medium', '中'),
        ('low', '低'),
    )
    
    id = models.AutoField(primary_key=True, verbose_name='工单ID')
    submitter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_fault_tickets', verbose_name='提交人')
    description = models.TextField(verbose_name='故障描述')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='发生位置')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium', verbose_name='紧急程度')
    image_path = models.CharField(max_length=255, null=True, blank=True, verbose_name='图片路径')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    handler = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='handled_fault_tickets', verbose_name='受理人')
    processing_result = models.TextField(null=True, blank=True, verbose_name='处理结果')
    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='提交时间')
    process_time = models.DateTimeField(null=True, blank=True, verbose_name='处理时间')
    
    class Meta:
        verbose_name = '故障工单'
        verbose_name_plural = '故障工单管理'
    
    def __str__(self):
        return f'故障工单 #{self.id}'

# 申领工单表
class MaterialTicket(models.Model):
    """申领工单模型"""
    STATUS_CHOICES = (
        ('pending', '待审批'),
        ('approved', '通过'),
        ('rejected', '拒绝'),
    )
    
    id = models.AutoField(primary_key=True, verbose_name='工单ID')
    submitter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_material_tickets', verbose_name='提交人')
    material = models.ForeignKey(Material, on_delete=models.CASCADE, verbose_name='物资')
    quantity = models.IntegerField(verbose_name='申领数量')
    reason = models.TextField(verbose_name='申领理由')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_material_tickets', verbose_name='审批人')
    approval_opinion = models.TextField(null=True, blank=True, verbose_name='审批意见')
    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='提交时间')
    approval_time = models.DateTimeField(null=True, blank=True, verbose_name='审批时间')
    
    class Meta:
        verbose_name = '申领工单'
        verbose_name_plural = '申领工单管理'
    
    def __str__(self):
        return f'申领工单 #{self.id}'

# 操作日志表
class OperationLog(models.Model):
    """操作日志模型"""
    id = models.AutoField(primary_key=True, verbose_name='日志ID')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='操作用户')
    operation_type = models.CharField(max_length=50, verbose_name='操作类型')
    operation_content = models.TextField(verbose_name='操作内容')
    ip_address = models.CharField(max_length=50, null=True, blank=True, verbose_name='IP地址')
    operation_time = models.DateTimeField(auto_now_add=True, verbose_name='操作时间')
    
    class Meta:
        verbose_name = '操作日志'
        verbose_name_plural = '操作日志管理'
    
    def __str__(self):
        return f'操作日志 #{self.id}'