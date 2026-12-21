from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Post


class NetworkTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.alice = User.objects.create_user(username="alice", password="test-password")
        cls.bob = User.objects.create_user(username="bob", password="test-password")
        cls.post = Post.objects.create(user=cls.bob, content="A post")

    def test_following_uses_user_relationship(self):
        self.client.force_login(self.alice)
        url = reverse("follow_toggle", args=[self.bob.username])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.assertTrue(self.alice.following.filter(pk=self.bob.pk).exists())
        response = self.client.get(reverse("following"))
        self.assertContains(response, "A post")
        self.client.post(url)
        self.assertFalse(self.alice.following.filter(pk=self.bob.pk).exists())

    def test_edit_requires_owner_and_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.alice)
        url = reverse("edit_post", args=[self.post.pk])
        self.assertEqual(client.put(url, '{"content":"changed"}', content_type="application/json").status_code, 403)
        client.get(reverse("index"))
        token = client.cookies["csrftoken"].value
        response = client.put(url, '{"content":"changed"}', content_type="application/json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.content, "A post")

    def test_owner_can_edit_and_like(self):
        self.client.force_login(self.bob)
        response = self.client.put(reverse("edit_post", args=[self.post.pk]),
                                   '{"content":"updated"}', content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.post.refresh_from_db()
        self.assertEqual(self.post.content, "updated")
        self.assertEqual(self.client.put(reverse("like_toggle", args=[self.post.pk])).status_code, 200)

    def test_logout_requires_post(self):
        self.client.force_login(self.alice)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)
