from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, UserRole

class RegistrationForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=[(UserRole.SURVEYOR, UserRole.SURVEYOR.label), (UserRole.GIS_OFFICER, UserRole.GIS_OFFICER.label)],
        initial=UserRole.SURVEYOR,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    organization = forms.CharField(max_length=255, initial="Department of Land Resources (DoLR)", widget=forms.TextInput(attrs={'class': 'form-control'}))
    designation = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Cadastral Surveyor / GIS Officer'}))
    phone_number = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}))
    badge_number = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. DoLR-SURV-2026-44'}))

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'organization', 'designation', 'phone_number', 'badge_number')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, allow_admin_role=False, **kwargs):
        super().__init__(*args, **kwargs)
        if allow_admin_role:
            self.fields['role'].choices = UserRole.choices


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))


class ProfileUpdateForm(forms.ModelForm):
    """Self-service profile edit form excluding role to prevent privilege escalation."""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'organization', 'designation', 'phone_number', 'badge_number')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'organization': forms.TextInput(attrs={'class': 'form-control'}),
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'badge_number': forms.TextInput(attrs={'class': 'form-control'}),
        }


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'organization', 'designation', 'phone_number', 'badge_number', 'role')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'organization': forms.TextInput(attrs={'class': 'form-control'}),
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'badge_number': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
        }

