from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def login_view(request):

    if request.user.is_authenticated:
        return redirect("blog:index-blog")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            messages.error(request, "لطفاً تمام فیلدها را وارد کنید.")
            return redirect("login")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            messages.success(request, "خوش آمدید!")
            return redirect("blog:index-blog")

        messages.error(request, "نام کاربری یا رمز عبور اشتباه است.")

    return render(request, "accounts/login.html")


def signup_view(request):

    if request.user.is_authenticated:
        return redirect("blog:index-blog")

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        email    = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm  = request.POST.get("confirm", "")

        if not username or not email or not password or not confirm:
            messages.error(request, "لطفاً تمام فیلدها را کامل کنید.")
            return redirect("signup")

        if password != confirm:
            messages.error(request, "رمزها با هم مطابقت ندارند.")
            return redirect("signup")

        if len(password) < 6:
            messages.error(request, "رمز عبور باید حداقل ۶ کاراکتر باشد.")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "این نام کاربری قبلاً انتخاب شده است.")
            return redirect("signup")

        if User.objects.filter(email=email).exists():
            messages.error(request, "این ایمیل قبلاً ثبت شده است.")
            return redirect("signup")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        login(request, user)
        messages.success(request, "ثبت‌نام با موفقیت انجام شد.")
        return redirect("blog:index-blog")

    return render(request, "accounts/signup.html")


def logout_view(request):
    logout(request)
    messages.success(request, "خروج با موفقیت انجام شد.")
    return redirect("login")
