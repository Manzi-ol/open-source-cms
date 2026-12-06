from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("posts/new/", views.post_new, name="post_new"),
    path("posts/<slug:slug>/", views.post_detail, name="post_detail"),
    path("posts/<int:pk>/publish/", views.publish, name="publish"),
    path("pages/", views.pages, name="pages"),
    path("pages/<slug:slug>/", views.page_detail, name="page_detail"),
]
