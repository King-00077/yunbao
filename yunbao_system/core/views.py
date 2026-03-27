from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from .forms import LoginForm, FaultTicketForm, MaterialTicketForm
from .models import User, OperationLog, FaultTicket, MaterialTicket, Material, Department
import datetime

def login_view(request):
    """
    登录视图
    """
    if request.user.is_authenticated:
        # 根据用户角色重定向到对应页面
        if request.user.role == 'admin':
            return redirect('admin_dashboard')
        elif request.user.role == 'operator':
            return redirect('operator_dashboard')
        else:
            return redirect('employee_dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                # 记录登录日志
                OperationLog.objects.create(
                    user=user,
                    operation_type='登录',
                    operation_content=f'用户 {username} 登录系统',
                    ip_address=request.META.get('REMOTE_ADDR')
                )
                # 根据用户角色重定向到对应页面
                if user.role == 'admin':
                    return redirect('admin_dashboard')
                elif user.role == 'operator':
                    return redirect('operator_dashboard')
                else:
                    return redirect('employee_dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'core/login.html', {'form': form})

def logout_view(request):
    """
    注销视图
    """
    if request.user.is_authenticated:
        # 记录注销日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='注销',
            operation_content=f'用户 {request.user.username} 注销系统',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        logout(request)
    return redirect('login')

# 权限装饰器
def admin_required(view_func):
    """
    管理员权限装饰器
    """
    @login_required
    def wrapped_view(request, *args, **kwargs):
        if request.user.role != 'admin':
            return HttpResponse('无权限访问此页面', status=403)
        return view_func(request, *args, **kwargs)
    return wrapped_view

def operator_required(view_func):
    """
    运维人员权限装饰器
    """
    @login_required
    def wrapped_view(request, *args, **kwargs):
        if request.user.role != 'operator':
            return HttpResponse('无权限访问此页面', status=403)
        return view_func(request, *args, **kwargs)
    return wrapped_view

def employee_required(view_func):
    """
    普通用户权限装饰器
    """
    @login_required
    def wrapped_view(request, *args, **kwargs):
        if request.user.role != 'employee':
            return HttpResponse('无权限访问此页面', status=403)
        return view_func(request, *args, **kwargs)
    return wrapped_view

# 仪表盘视图
@login_required
def dashboard(request):
    """
    通用仪表盘视图，根据用户角色重定向
    """
    if request.user.role == 'admin':
        return redirect('admin_dashboard')
    elif request.user.role == 'operator':
        return redirect('operator_dashboard')
    else:
        return redirect('employee_dashboard')

# 管理员仪表盘
@admin_required
def admin_dashboard(request):
    """
    管理员仪表盘
    """
    # 获取统计数据
    total_users = User.objects.filter(role__in=['employee', 'operator']).count()
    total_departments = Department.objects.count()
    total_materials = Material.objects.count()
    total_tickets = FaultTicket.objects.count() + MaterialTicket.objects.count()
    
    # 获取最近操作日志
    recent_logs = OperationLog.objects.order_by('-operation_time')[:10]
    
    context = {
        'total_users': total_users,
        'total_departments': total_departments,
        'total_materials': total_materials,
        'total_tickets': total_tickets,
        'recent_logs': recent_logs
    }
    
    return render(request, 'core/admin/dashboard.html', context)

# 组织管理
@admin_required
def organization_management(request):
    """
    组织管理页面
    """
    # 获取所有部门
    departments = Department.objects.all()
    # 获取所有用户（排除管理员）
    users = User.objects.filter(role__in=['employee', 'operator']).select_related('department')
    
    context = {
        'departments': departments,
        'users': users
    }
    
    return render(request, 'core/admin/organization.html', context)

# 物资管理
@admin_required
def material_management(request):
    """
    物资管理页面
    """
    # 获取所有物资
    materials = Material.objects.all()
    
    context = {
        'materials': materials
    }
    
    return render(request, 'core/admin/material.html', context)

# 系统管理
@admin_required
def system_management(request):
    """
    系统管理页面
    """
    # 获取操作日志
    logs = OperationLog.objects.order_by('-operation_time')[:50]
    
    # 获取所有工单
    fault_tickets = FaultTicket.objects.order_by('-submit_time')[:20]
    material_tickets = MaterialTicket.objects.order_by('-submit_time')[:20]
    
    # 获取所有运维人员
    operators = User.objects.filter(role='operator')
    
    context = {
        'logs': logs,
        'fault_tickets': fault_tickets,
        'material_tickets': material_tickets,
        'operators': operators
    }
    
    return render(request, 'core/admin/system.html', context)

# 处理物资申领审批
@admin_required
def approve_material_ticket(request, ticket_id):
    """
    处理物资申领审批
    """
    try:
        ticket = MaterialTicket.objects.get(id=ticket_id)
    except MaterialTicket.DoesNotExist:
        return JsonResponse({'success': False, 'message': '工单不存在'})
    
    if request.method == 'POST':
        action = request.POST.get('action')
        opinion = request.POST.get('opinion', '')
        
        # 更新工单状态
        if action == 'approve':
            # 检查库存是否充足
            if ticket.material.stock < ticket.quantity:
                return JsonResponse({'success': False, 'message': f'库存不足，当前库存: {ticket.material.stock}{ticket.material.unit}'})
            
            # 扣减库存
            ticket.material.stock -= ticket.quantity
            ticket.material.save()
            
            ticket.status = 'approved'
        elif action == 'reject':
            ticket.status = 'rejected'
        else:
            return JsonResponse({'success': False, 'message': '无效的操作'})
        
        ticket.approver = request.user
        ticket.approval_opinion = opinion
        ticket.approval_time = timezone.now()
        ticket.save()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='审批物资申领',
            operation_content=f'管理员 {request.user.username} {"通过" if action == "approve" else "拒绝"}了物资申领工单 #{ticket.id}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': f'工单已{"通过" if action == "approve" else "拒绝"}！'})
    
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 运维人员仪表盘
@operator_required
def operator_dashboard(request):
    """
    运维人员仪表盘
    """
    # 获取当前运维人员
    operator = request.user
    
    # 统计数据
    total_tickets = FaultTicket.objects.filter(handler=operator).count()
    pending_tickets = FaultTicket.objects.filter(handler=operator, status='pending').count()
    
    # 获取待处理工单
    pending_ticket_list = FaultTicket.objects.filter(handler=operator, status='pending').order_by('-submit_time')
    
    # 获取已处理工单
    completed_ticket_list = FaultTicket.objects.filter(handler=operator, status='completed').order_by('-process_time')
    
    context = {
        'total_tickets': total_tickets,
        'pending_tickets': pending_tickets,
        'pending_ticket_list': pending_ticket_list,
        'completed_ticket_list': completed_ticket_list
    }
    
    return render(request, 'core/operator/dashboard.html', context)

# 处理故障工单
@operator_required
def process_fault_ticket(request, ticket_id):
    """
    处理故障工单
    """
    try:
        ticket = FaultTicket.objects.get(id=ticket_id, handler=request.user)
    except FaultTicket.DoesNotExist:
        return JsonResponse({'success': False, 'message': '工单不存在或无权限处理'})
    
    if request.method == 'POST':
        processing_result = request.POST.get('processing_result', '')
        processing_status = request.POST.get('processing_status', 'completed')
        
        # 更新工单状态
        ticket.status = processing_status
        ticket.processing_result = processing_result
        ticket.process_time = timezone.now()
        ticket.save()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='处理故障工单',
            operation_content=f'运维人员 {request.user.username} 完成了故障工单 #{ticket.id}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '工单处理成功！'})
    
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 普通用户仪表盘
@employee_required
def employee_dashboard(request):
    """
    普通用户仪表盘
    """
    # 获取用户的故障工单和物资申领工单
    fault_tickets = FaultTicket.objects.filter(submitter=request.user).order_by('-submit_time')
    material_tickets = MaterialTicket.objects.filter(submitter=request.user).order_by('-submit_time')
    
    # 计算待处理工单数量
    pending_fault_tickets = fault_tickets.filter(status__in=['pending', 'processing']).count()
    pending_material_tickets = material_tickets.filter(status='pending').count()
    pending_tickets = pending_fault_tickets + pending_material_tickets
    
    # 故障报修表单
    fault_form = FaultTicketForm()
    # 物资申领表单
    material_form = MaterialTicketForm()
    
    context = {
        'fault_form': fault_form,
        'material_form': material_form,
        'fault_tickets': fault_tickets,
        'material_tickets': material_tickets,
        'pending_tickets': pending_tickets
    }
    
    return render(request, 'core/employee/dashboard.html', context)

# 提交故障报修
@employee_required
def submit_fault_ticket(request):
    """
    提交故障报修
    """
    if request.method == 'POST':
        form = FaultTicketForm(request.POST)
        if form.is_valid():
            # 创建工单
            ticket = form.save(commit=False)
            ticket.submitter = request.user
            
            # 自动分配给运维人员
            operator = User.objects.filter(role='operator').first()
            if operator:
                ticket.handler = operator
                ticket.status = 'pending'  # 待处理
            
            ticket.save()
            
            # 记录操作日志
            OperationLog.objects.create(
                user=request.user,
                operation_type='提交故障报修',
                operation_content=f'用户 {request.user.username} 提交了故障工单 #{ticket.id}',
                ip_address=request.META.get('REMOTE_ADDR')
            )
            
            return JsonResponse({'success': True, 'message': '故障报修提交成功！'})
        else:
            return JsonResponse({'success': False, 'message': '表单验证失败，请检查输入内容。'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 提交物资申领
@employee_required
def submit_material_ticket(request):
    """
    提交物资申领
    """
    if request.method == 'POST':
        form = MaterialTicketForm(request.POST)
        if form.is_valid():
            # 获取物资和数量
            material = form.cleaned_data['material']
            quantity = form.cleaned_data['quantity']
            
            # 校验库存是否充足
            if material.stock < quantity:
                return JsonResponse({'success': False, 'message': f'库存不足，当前库存: {material.stock}{material.unit}'})
            
            # 创建工单
            ticket = form.save(commit=False)
            ticket.submitter = request.user
            ticket.status = 'pending'  # 待审批
            ticket.save()
            
            # 记录操作日志
            OperationLog.objects.create(
                user=request.user,
                operation_type='提交物资申领',
                operation_content=f'用户 {request.user.username} 提交了物资申领工单 #{ticket.id}',
                ip_address=request.META.get('REMOTE_ADDR')
            )
            
            return JsonResponse({'success': True, 'message': '物资申领提交成功！'})
        else:
            return JsonResponse({'success': False, 'message': '表单验证失败，请检查输入内容。'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 编辑用户
@admin_required
def edit_user(request):
    """
    编辑用户
    """
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        username = request.POST.get('username')
        department_id = request.POST.get('department')
        phone = request.POST.get('phone')
        role = request.POST.get('role')
        password = request.POST.get('password')
        
        # 验证参数
        if not user_id or not username or not department_id or not role:
            return JsonResponse({'success': False, 'message': '请填写必填字段'})
        
        try:
            user = User.objects.get(id=user_id)
            department = Department.objects.get(id=department_id)
        except (User.DoesNotExist, Department.DoesNotExist):
            return JsonResponse({'success': False, 'message': '用户或部门不存在'})
        
        # 更新用户信息
        user.username = username
        user.department = department
        user.phone = phone
        user.role = role
        
        # 如果提供了密码，则更新密码
        if password:
            user.set_password(password)
        
        user.save()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='编辑用户',
            operation_content=f'管理员 {request.user.username} 编辑了用户 {username}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '用户编辑成功！'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 编辑物资
@admin_required
def edit_material(request):
    """
    编辑物资
    """
    if request.method == 'POST':
        material_id = request.POST.get('material_id')
        name = request.POST.get('name')
        stock = request.POST.get('stock')
        unit = request.POST.get('unit')
        warning_threshold = request.POST.get('warning_threshold')
        
        # 验证参数
        if not material_id or not name or not stock or not unit or not warning_threshold:
            return JsonResponse({'success': False, 'message': '请填写必填字段'})
        
        try:
            material = Material.objects.get(id=material_id)
        except Material.DoesNotExist:
            return JsonResponse({'success': False, 'message': '物资不存在'})
        
        # 更新物资信息
        material.name = name
        material.stock = int(stock)
        material.unit = unit
        material.warning_threshold = int(warning_threshold)
        
        # 更新状态
        if material.stock <= material.warning_threshold:
            material.status = '预警'
        else:
            material.status = '正常'
        
        material.save()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='编辑物资',
            operation_content=f'管理员 {request.user.username} 编辑了物资 {name}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '物资编辑成功！'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 删除用户
@admin_required
def delete_user(request):
    """
    删除用户
    """
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        
        # 验证参数
        if not user_id:
            return JsonResponse({'success': False, 'message': '用户ID不能为空'})
        
        try:
            user = User.objects.get(id=user_id)
            username = user.username
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': '用户不存在'})
        
        # 不能删除管理员
        if user.role == 'admin':
            return JsonResponse({'success': False, 'message': '不能删除管理员用户'})
        
        # 删除用户
        user.delete()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='删除用户',
            operation_content=f'管理员 {request.user.username} 删除了用户 {username}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '用户删除成功！'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 删除物资
@admin_required
def delete_material(request):
    """
    删除物资
    """
    if request.method == 'POST':
        material_id = request.POST.get('material_id')
        
        # 验证参数
        if not material_id:
            return JsonResponse({'success': False, 'message': '物资ID不能为空'})
        
        try:
            material = Material.objects.get(id=material_id)
            material_name = material.name
        except Material.DoesNotExist:
            return JsonResponse({'success': False, 'message': '物资不存在'})
        
        # 检查是否有相关的工单
        if MaterialTicket.objects.filter(material=material).exists():
            return JsonResponse({'success': False, 'message': '该物资存在相关工单，无法删除'})
        
        # 删除物资
        material.delete()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='删除物资',
            operation_content=f'管理员 {request.user.username} 删除了物资 {material_name}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '物资删除成功！'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 编辑部门
@admin_required
def edit_department(request):
    """
    编辑部门
    """
    if request.method == 'POST':
        department_id = request.POST.get('department_id')
        name = request.POST.get('name')
        
        # 验证参数
        if not department_id or not name:
            return JsonResponse({'success': False, 'message': '请填写部门名称'})
        
        try:
            department = Department.objects.get(id=department_id)
        except Department.DoesNotExist:
            return JsonResponse({'success': False, 'message': '部门不存在'})
        
        # 更新部门信息
        department.name = name
        department.save()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='编辑部门',
            operation_content=f'管理员 {request.user.username} 编辑了部门 {name}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '部门编辑成功！'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 删除部门
@admin_required
def delete_department(request):
    """
    删除部门
    """
    if request.method == 'POST':
        department_id = request.POST.get('department_id')
        
        # 验证参数
        if not department_id:
            return JsonResponse({'success': False, 'message': '部门ID不能为空'})
        
        try:
            department = Department.objects.get(id=department_id)
            department_name = department.name
        except Department.DoesNotExist:
            return JsonResponse({'success': False, 'message': '部门不存在'})
        
        # 检查是否有用户属于该部门
        if User.objects.filter(department=department).exists():
            return JsonResponse({'success': False, 'message': '该部门下存在用户，无法删除'})
        
        # 删除部门
        department.delete()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='删除部门',
            operation_content=f'管理员 {request.user.username} 删除了部门 {department_name}',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '部门删除成功！'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 修改密码
@login_required
def change_password(request):
    """
    修改密码
    """
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        
        # 验证参数
        if not old_password or not new_password:
            return JsonResponse({'success': False, 'message': '请填写所有必填字段'})
        
        # 验证旧密码
        if not request.user.check_password(old_password):
            return JsonResponse({'success': False, 'message': '旧密码错误'})
        
        # 设置新密码
        request.user.set_password(new_password)
        request.user.save()
        
        # 记录操作日志
        OperationLog.objects.create(
            user=request.user,
            operation_type='修改密码',
            operation_content=f'用户 {request.user.username} 修改了密码',
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return JsonResponse({'success': True, 'message': '密码修改成功！'})
    return JsonResponse({'success': False, 'message': '请求方法错误。'})

# 获取工单详情
@login_required
def get_ticket_detail(request, ticket_type, ticket_id):
    """
    获取工单详情
    """
    try:
        if ticket_type == 'fault':
            # 获取故障工单
            ticket = FaultTicket.objects.get(id=ticket_id)
            # 检查权限：只有工单提交人、处理人或管理员可以查看
            if request.user != ticket.submitter and request.user != ticket.handler and request.user.role != 'admin':
                return JsonResponse({'success': False, 'message': '无权限查看此工单'})
            
            # 构建返回数据
            data = {
                'ticket_number': ticket.ticket_number,
                'ticket_type': '故障报修',
                'status': ticket.get_status_display(),
                'submitter': ticket.submitter.username,
                'handler': ticket.handler.username if ticket.handler else '未分配',
                'description': ticket.description,
                'location': ticket.location or '未设置',
                'priority': ticket.get_priority_display(),
                'submit_time': ticket.submit_time.strftime('%Y-%m-%d %H:%M:%S'),
                'process_time': ticket.process_time.strftime('%Y-%m-%d %H:%M:%S') if ticket.process_time else '未处理',
                'processing_result': ticket.processing_result or '未处理'
            }
        elif ticket_type == 'material':
            # 获取物资工单
            ticket = MaterialTicket.objects.get(id=ticket_id)
            # 检查权限：只有工单提交人、审批人或管理员可以查看
            if request.user != ticket.submitter and (ticket.approver and request.user != ticket.approver) and request.user.role != 'admin':
                return JsonResponse({'success': False, 'message': '无权限查看此工单'})
            
            # 构建返回数据
            data = {
                'ticket_number': ticket.ticket_number,
                'ticket_type': '物资申领',
                'status': ticket.get_status_display(),
                'submitter': ticket.submitter.username,
                'approver': ticket.approver.username if ticket.approver else '未分配',
                'material': ticket.material.name,
                'quantity': ticket.quantity,
                'unit': ticket.material.unit,
                'reason': ticket.reason,
                'submit_time': ticket.submit_time.strftime('%Y-%m-%d %H:%M:%S'),
                'approval_time': ticket.approval_time.strftime('%Y-%m-%d %H:%M:%S') if ticket.approval_time else '未审批',
                'approval_opinion': ticket.approval_opinion or '未审批'
            }
        else:
            return JsonResponse({'success': False, 'message': '工单类型错误'})
        
        return JsonResponse({'success': True, 'data': data})
    except FaultTicket.DoesNotExist:
        return JsonResponse({'success': False, 'message': '故障工单不存在'})
    except MaterialTicket.DoesNotExist:
        return JsonResponse({'success': False, 'message': '物资工单不存在'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'获取工单详情失败: {str(e)}'})