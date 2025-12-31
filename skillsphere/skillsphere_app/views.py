
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Profile, Course, Enrollment
from django.contrib import messages

# -------- AUTH --------

from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password1 = request.POST.get("password")
        password2 = request.POST.get("confirm_password")

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('signup')

        user = User.objects.create_user(
            username=username,
            password=password1
        )

        login(request, user)
        return redirect('dashboard')

    return render(request, 'skillsphere_app/signup.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'skillsphere_app/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def profile_view(request):
    profile = getattr(request.user, 'profile', None)

    if request.method == "POST":
        # Update user info
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()

        # Update avatar if exists
        if profile and 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
            profile.save()

        messages.success(request, "Profile updated successfully!")
        return redirect('profile')

    return render(request, 'skillsphere_app/profile.html', {'profile': profile})


@login_required(login_url='login')
def dashboard(request):
    enrollments = Enrollment.objects.filter(user=request.user)
    return render(request, 'skillsphere_app/dashboard.html', {
        'enrollments': enrollments
    })

# -------- COURSES --------
def course_list(request):
    courses = Course.objects.all()
    return render(request, 'skillsphere_app/course_list.html', {'courses': courses})


def course_detail(request, id):
    course = get_object_or_404(Course, id=id)
    return render(request, 'skillsphere_app/course_detail.html', {'course': course})


# -------- ENROLLMENT --------

@login_required
def enroll_course(request, id):
    course = Course.objects.get(id=id)
    Enrollment.objects.create(user=request.user, course=course)
    return redirect('my_courses')


@login_required
def my_courses(request):
    enrollments = Enrollment.objects.filter(user=request.user)
    return render(request, 'skillsphere_app/my_courses.html', {'enrollments': enrollments})
