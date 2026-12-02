from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Profile, Branch


def is_admin(user):
    return user.is_authenticated and (
        user.is_superuser or (hasattr(user, 'profile') and user.profile.role == 'ADMIN')
    )


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password!')

    return render(request, 'accounts/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def register_salesman(request):
    if not is_admin(request.user):
        messages.error(request, 'Only Admin can register new users.')
        return redirect('dashboard')

    branches = Branch.objects.all()

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        username = request.POST.get('username').strip()
        password = request.POST.get('password')
        role = request.POST.get('role', 'SALESMAN')
        branch_id = request.POST.get('branch') or None
        phone = request.POST.get('phone', '').strip()

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
        else:
            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=full_name
            )
            if role in ['ADMIN', 'MANAGER']:
                user.is_staff = True
                user.save()

            branch = Branch.objects.filter(id=branch_id).first() if branch_id else None
            Profile.objects.create(user=user, role=role, branch=branch, phone=phone)
            messages.success(request, f'User "{full_name or username}" added as {role}!')
            return redirect('salesman_list')

    return render(request, 'accounts/register.html', {
        'branches': branches,
        'role_choices': Profile.ROLE_CHOICES,
    })


@login_required
def salesman_list(request):
    for u in User.objects.all():
        Profile.objects.get_or_create(user=u)

    if request.method == 'POST':
        if not is_admin(request.user):
            messages.error(request, 'Only Admin can modify staff roles.')
            return redirect('salesman_list')

        action = request.POST.get('action')
        profile_id = request.POST.get('profile_id')
        profile = get_object_or_404(Profile, id=profile_id)

        if action == 'update_role':
            new_role = request.POST.get('role')
            branch_id = request.POST.get('branch') or None

            profile.role = new_role
            profile.branch = Branch.objects.filter(id=branch_id).first() if branch_id else None
            profile.save()

            profile.user.is_staff = new_role in ['ADMIN', 'MANAGER']
            profile.user.save()
            messages.success(request, f'Updated {profile.user.username} ({profile.get_role_display()}).')

        elif action == 'delete_staff':
            if profile.user == request.user:
                messages.error(request, 'You cannot delete your own account!')
            else:
                profile.user.delete()
                messages.success(request, 'Staff member removed successfully.')

        return redirect('salesman_list')

    profiles = Profile.objects.select_related('user', 'branch').all().order_by('-id')
    branches = Branch.objects.all()
    return render(request, 'accounts/salesman_list.html', {
        'profiles': profiles,
        'branches': branches,
        'role_choices': Profile.ROLE_CHOICES,
    })


@login_required
def branch_list(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        address = request.POST.get('address', '')
        phone = request.POST.get('phone', '')
        if name:
            Branch.objects.create(name=name, address=address, phone=phone)
            messages.success(request, f'Branch "{name}" added successfully!')
            return redirect('branch_list')

    branches = Branch.objects.all()
    return render(request, 'accounts/branch_list.html', {'branches': branches})