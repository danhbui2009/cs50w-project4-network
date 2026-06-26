from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # Khai báo ManyToMany rất chuẩn của bạn:
    following = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=False,
        related_name="followers" # Các user đang theo dõi mình
    )

class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, blank=True, related_name="liked_posts")

    def __str__(self):
        return f"{self.user.username}: {self.content[:30]}"