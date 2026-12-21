import json

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import User, Post

def paginate_posts(request, posts):
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    return paginator.get_page(page_number)


def index(request):
    posts = Post.objects.all().order_by("-timestamp")
    page_obj = paginate_posts(request, posts)

    return render(request, "network/index.html", {
        "page_obj": page_obj,
        "title": "All Posts"
    })


@login_required
def new_post(request):
    if request.method == "POST":
        content = request.POST.get("content")

        if content:
            Post.objects.create(
                user=request.user,
                content=content
            )

    return redirect("index")


@login_required
def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    user_posts = Post.objects.filter(user=profile_user).order_by('-timestamp')
    
    paginator = Paginator(user_posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # 🎯 THAY ĐỔI: Đếm trực tiếp từ ManyToMany của model User
    following_count = profile_user.following.count()
    followers_count = profile_user.followers.count()
    
    # 🎯 THAY ĐỔI: Kiểm tra xem user hiện tại đã follow người này chưa
    is_following = False
    if request.user.is_authenticated:
        is_following = request.user.following.filter(id=profile_user.id).exists()
        
    return render(request, "network/profile.html", {
        "profile_user": profile_user,
        "page_obj": page_obj,
        "followers_count": followers_count,
        "following_count": following_count,
        "is_following": is_following,
        "title": f"Profile: {profile_user.username}"
    })

@login_required
def follow_toggle(request, username):
    if request.method != "POST":
        return JsonResponse({"error": "POST required."}, status=405)
    target_user = get_object_or_404(User, username=username)
    
    if request.user != target_user:
        # 🎯 THAY ĐỔI: Nếu đã follow thì remove(), chưa follow thì add()
        if request.user.following.filter(id=target_user.id).exists():
            request.user.following.remove(target_user)
        else:
            request.user.following.add(target_user)
            
    return HttpResponseRedirect(reverse("profile", args=[username]))


@login_required(login_url="login") # Bắt buộc đăng nhập, nếu chưa sẽ đá về trang login
def following(request):
    # 1. Lấy danh sách ID của những người mà request.user đang follow
    followed_users = request.user.following.all()
    
    # 2. Lấy tất cả bài viết thuộc về danh sách ID trên, sắp xếp mới nhất lên đầu
    posts = Post.objects.filter(user__in=followed_users).order_by('-timestamp')
    
    # 3. Thực hiện phân trang 10 bài viết/trang đúng quy định
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, "network/index.html", {
        "page_obj": page_obj,
        "title": "Following"
    })


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == "PUT":
        try:
            # Giải mã dữ liệu JSON từ JavaScript gửi lên
            data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"error": "Dữ liệu JSON không hợp lệ."}, status=400)

        # Lấy nội dung mới dựa theo từ khóa 'content'
        if not isinstance(data, dict) or not isinstance(data.get("content"), str):
            return JsonResponse({"error": "Invalid content."}, status=400)
        new_content = data["content"].strip()

        # Kiểm tra nếu người dùng xóa hết chữ, không cho phép lưu trống
        if not new_content:
            return JsonResponse({"error": "Nội dung không được để trống."}, status=400)

        # Kiểm tra bảo mật lại một lần nữa trước khi lưu
        if post.user == request.user:
            post.content = new_content
            post.save() # Lưu vào db.sqlite3
            return JsonResponse({"message": "Cập nhật thành công!"}, status=200)
        else:
            return JsonResponse({"error": "Không có quyền."}, status=403)

    return JsonResponse({"error": "PUT method required."}, status=400)


@login_required
def like_toggle(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == "PUT":
        if request.user in post.likes.all():
            post.likes.remove(request.user)
            liked = False
        else:
            post.likes.add(request.user)
            liked = True

        return JsonResponse({
            "liked": liked,
            "likes_count": post.likes.count()
        })

    return JsonResponse({"error": "PUT request required."}, status=400)


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


@require_POST
def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")
