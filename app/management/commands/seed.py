from django.core.management.base import BaseCommand

from app.models import Page, Post, Tag


class Command(BaseCommand):
    help = "Create demo posts and pages"

    def handle(self, *args, **options):
        if Post.objects.exists():
            self.stdout.write("Demo data already present.")
            return
        python = Tag.objects.create(name="Python")
        django = Tag.objects.create(name="Django")
        post = Post.objects.create(title="Welcome to the CMS", slug="welcome",
                                   body="This is **Markdown** with a [link](https://github.com/Manzi-ol).",
                                   status="published")
        post.tags.add(python, django)
        Post.objects.create(title="Draft roadmap notes", slug="roadmap-notes",
                            body="Still editing this one.", status="draft")
        Page.objects.create(title="About", slug="about",
                            body="A small open-source CMS built for the 100 projects roadmap.")
        self.stdout.write("CMS demo data created.")
