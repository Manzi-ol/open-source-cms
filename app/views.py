from datetime import date

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from .models import Page, Post, Tag

try:
    import markdown as md
except ImportError:  # pragma: no cover
    md = None


def render_markdown(text):
    if md:
        return md.markdown(text, extensions=["extra", "sane_lists"])
    return "<p>" + str(text).replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"


def form_page(request, title, fields, save, cancel):
    if request.method == "POST":
        data = {f["name"]: request.POST.get(f["name"], "").strip() for f in fields}
        try:
            return redirect(save(data))
        except (ValidationError, ValueError, IntegrityError) as exc:
            if hasattr(exc, "messages"):
                message = exc.messages[0]
            elif "UNIQUE constraint failed" in str(exc):
                message = "That slug is already in use."
            else:
                message = str(exc) or "Please check the form."
            messages.error(request, message)
            for field in fields:
                if field["name"] in data:
                    field["value"] = data[field["name"]]
    return render(request, "form.html", {"title": title, "fields": fields, "cancel": cancel})


def home(request):
    posts = Post.objects.filter(status="published").prefetch_related("tags")
    tag = request.GET.get("tag")
    if tag:
        posts = posts.filter(tags__slug=tag)
    return render(request, "index.html", {"posts": posts, "tags": Tag.objects.order_by("name"),
                                          "tag": tag, "today": date.today()})


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.status != "published" and not request.GET.get("preview"):
        messages.error(request, "That post is still a draft.")
        return redirect("/")
    return render(request, "detail.html", {"post": post, "html": render_markdown(post.body)})


def post_new(request):
    fields = [
        {"name": "title", "label": "Title", "required": True},
        {"name": "slug", "label": "Slug (optional)"},
        {"name": "body", "label": "Markdown body", "type": "textarea", "required": True},
        {"name": "tags", "label": "Tags (comma separated)"},
        {"name": "status", "label": "Status", "type": "select", "options": [
            {"value": "draft", "label": "Draft", "selected": True},
            {"value": "published", "label": "Published"}]},
    ]

    def save(data):
        post = Post(title=data["title"], slug=data["slug"], body=data["body"], status=data["status"])
        post.full_clean()
        post.save()
        for name in [x.strip() for x in data["tags"].split(",") if x.strip()]:
            tag, _ = Tag.objects.get_or_create(name=name)
            post.tags.add(tag)
        return "/posts/%s/?preview=1" % post.slug
    return form_page(request, "New post", fields, save, "/")


def publish(request, pk):
    post = get_object_or_404(Post, pk=pk)
    post.status = "published" if post.status == "draft" else "draft"
    post.save(update_fields=["status"])
    messages.success(request, "Post is now %s." % post.status)
    return redirect("/posts/%s/?preview=1" % post.slug)


def pages(request):
    items = Page.objects.filter(published=True).order_by("title")
    return render(request, "pages.html", {"pages": items})


def page_detail(request, slug):
    page = get_object_or_404(Page, slug=slug, published=True)
    return render(request, "page.html", {"page": page, "html": render_markdown(page.body)})
