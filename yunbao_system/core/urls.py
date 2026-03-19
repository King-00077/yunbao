from django.urls import path
from . import views

urlpatterns = [
    # 认证相关
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='dashboard'),
    
    # 管理员相关
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/organization/', views.organization_management, name='organization_management'),
    path('admin/material/', views.material_management, name='material_management'),
    path('admin/system/', views.system_management, name='system_management'),
    path('admin/approve-material/<int:ticket_id>/', views.approve_material_ticket, name='approve_material_ticket'),
    path('admin/edit-user/', views.edit_user, name='edit_user'),
    path('admin/edit-material/', views.edit_material, name='edit_material'),
    path('admin/delete-user/', views.delete_user, name='delete_user'),
    path('admin/delete-material/', views.delete_material, name='delete_material'),
    path('admin/edit-department/', views.edit_department, name='edit_department'),
    path('admin/delete-department/', views.delete_department, name='delete_department'),
    
    # 通用功能
    path('change-password/', views.change_password, name='change_password'),
    
    # 运维人员相关
    path('operator/dashboard/', views.operator_dashboard, name='operator_dashboard'),
    path('operator/process-fault/<int:ticket_id>/', views.process_fault_ticket, name='process_fault_ticket'),
    
    # 普通用户相关
    path('employee/dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('employee/submit-fault/', views.submit_fault_ticket, name='submit_fault_ticket'),
    path('employee/submit-material/', views.submit_material_ticket, name='submit_material_ticket'),
    
    # 工单详情
    path('ticket/detail/<str:ticket_type>/<int:ticket_id>/', views.get_ticket_detail, name='get_ticket_detail'),
]