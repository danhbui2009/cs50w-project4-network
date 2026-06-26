
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("following", views.following, name="following"),
    path("profile/<str:username>", views.profile, name="profile"),
    path("new_post", views.new_post, name="new_post"),
    path("follow/<str:username>/", views.follow_toggle, name="follow_toggle"),
    path("edit/<int:post_id>/", views.edit_post, name="edit_post"),
    path("like_toggle/<int:post_id>/", views.like_toggle, name="like_toggle"),

    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
]
