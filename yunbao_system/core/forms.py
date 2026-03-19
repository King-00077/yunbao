from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import User, FaultTicket, MaterialTicket, Material

class LoginForm(AuthenticationForm):
    """登录表单"""
    username = forms.CharField(
        label='用户名',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': '请输入用户名',
                'autofocus': True
            }
        )
    )
    password = forms.CharField(
        label='密码',
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': '请输入密码'
            }
        )
    )
    
    class Meta:
        model = User
        fields = ['username', 'password']

class FaultTicketForm(forms.ModelForm):
    """故障报修表单"""
    class Meta:
        model = FaultTicket
        fields = ['description', 'location', 'priority']
        widgets = {
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': '请详细描述故障情况'
                }
            ),
            'location': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': '例如：技术部办公室'
                }
            ),
            'priority': forms.Select(
                attrs={
                    'class': 'form-control'
                }
            )
        }
        labels = {
            'description': '故障描述 *',
            'location': '发生位置',
            'priority': '紧急程度'
        }

class MaterialTicketForm(forms.ModelForm):
    """物资申领表单"""
    class Meta:
        model = MaterialTicket
        fields = ['material', 'quantity', 'reason']
        widgets = {
            'material': forms.Select(
                attrs={
                    'class': 'form-control'
                }
            ),
            'quantity': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': '请输入申领数量',
                    'min': 1
                }
            ),
            'reason': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': '请说明申领理由'
                }
            )
        }
        labels = {
            'material': '选择物资 *',
            'quantity': '申领数量 *',
            'reason': '申领理由 *'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 在选择框中显示物资名称和库存
        self.fields['material'].choices = [
            (m.id, f'{m.name} (库存: {m.stock}{m.unit})') 
            for m in Material.objects.all()
        ]