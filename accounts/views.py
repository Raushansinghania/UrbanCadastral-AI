from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme
from .models import User, UserRole, ActivityLog
from .forms import RegistrationForm, LoginForm, ProfileUpdateForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                ActivityLog.objects.create(
                    user=user,
                    action="USER_LOGIN",
                    details=f"User {user.username} logged in successfully.",
                    ip_address=request.META.get('REMOTE_ADDR')
                )
                messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
                next_url = request.POST.get('next') or request.GET.get('next')
                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password. Please verify your credentials.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    if request.user.is_authenticated:
        ActivityLog.objects.create(
            user=request.user,
            action="USER_LOGOUT",
            details=f"User {request.user.username} logged out.",
            ip_address=request.META.get('REMOTE_ADDR')
        )
    logout(request)
    messages.info(request, "You have been logged out securely.")
    return redirect('login')

def register_view(request):
    is_admin_creating = request.user.is_authenticated and request.user.is_admin_role
    if request.user.is_authenticated and not is_admin_creating:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST, allow_admin_role=is_admin_creating)
        if form.is_valid():
            user = form.save()
            ActivityLog.objects.create(
                user=request.user if is_admin_creating else user,
                action="USER_REGISTERED",
                details=f"User {user.username} registered with role {user.get_role_display()}.",
                ip_address=request.META.get('REMOTE_ADDR')
            )
            if is_admin_creating:
                messages.success(request, f"Created user '{user.username}' ({user.get_role_display()}).")
                return redirect('user_management')
            login(request, user)
            messages.success(request, f"Registration successful! Welcome to UrbanCadastral AI, {user.username}.")
            return redirect('dashboard')
    else:
        form = RegistrationForm(allow_admin_role=is_admin_creating)

    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            ActivityLog.objects.create(
                user=user,
                action="PROFILE_UPDATED",
                details="User updated profile information.",
                ip_address=request.META.get('REMOTE_ADDR')
            )
            messages.success(request, "Profile details updated successfully.")
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=user)

    user_logs = ActivityLog.objects.filter(user=user)[:15]
    return render(request, 'accounts/profile.html', {
        'form': form,
        'user_logs': user_logs
    })

@login_required
def user_management_view(request):
    if not request.user.is_admin_role:
        messages.error(request, "Access restricted to System Administrators.")
        return redirect('dashboard')

    users = User.objects.all().order_by('-date_joined')
    return render(request, 'accounts/users.html', {'users': users})
