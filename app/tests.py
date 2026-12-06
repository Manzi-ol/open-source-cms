from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Page, Post, Tag
from .views import render_markdown


class CmsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tag = Tag.objects.create(name="Python")
        cls.published = Post.objects.create(title="Hello", slug="hello", body="**Bold** text", status="published")
        cls.published.tags.add(cls.tag)
        cls.draft = Post.objects.create(title="Draft", slug="draft", body="Secret", status="draft")

    def test_markdown_rendering(self):
        self.assertIn("<strong>Bold</strong>", render_markdown("**Bold** text"))

    def test_home_hides_drafts(self):
        r = self.client.get("/")
        self.assertContains(r, "Hello")
        self.assertNotContains(r, "Draft")

    def test_post_detail_renders_markdown(self):
        r = self.client.get("/posts/hello/")
        self.assertContains(r, "<strong>Bold</strong>", html=True)

    def test_draft_requires_preview(self):
        r = self.client.get("/posts/draft/")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get("/posts/draft/?preview=1").status_code, 200)

    def test_tag_filter(self):
        other = Post.objects.create(title="Other", slug="other", body="x", status="published")
        r = self.client.get("/?tag=python")
        self.assertContains(r, "Hello")
        self.assertNotContains(r, "Other")

    def test_publish_toggle(self):
        self.client.post("/posts/%s/publish/" % self.draft.pk)
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.status, "published")

    def test_slug_generated_from_title(self):
        self.client.post("/posts/new/", {"title": "My New Post", "slug": "", "body": "Body",
                                         "tags": "Python", "status": "draft"})
        post = Post.objects.get(title="My New Post")
        self.assertEqual(post.slug, "my-new-post")
        self.assertTrue(post.tags.filter(name="Python").exists())

    def test_page_renders(self):
        Page.objects.create(title="About", slug="about", body="Hello **world**")
        r = self.client.get("/pages/about/")
        self.assertContains(r, "<strong>world</strong>", html=True)

    def test_seed_is_idempotent(self):
        out = StringIO()
        call_command("seed", stdout=out)
        count = Post.objects.count()
        call_command("seed", stdout=out)
        self.assertEqual(Post.objects.count(), count)
