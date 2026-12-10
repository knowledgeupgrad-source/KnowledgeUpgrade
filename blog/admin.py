from django.contrib import admin
from django_summernote.admin import SummernoteModelAdmin

from .models import BlogComment, BlogLike, BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(SummernoteModelAdmin):
    list_display = ("title", "category", "author", "approval_status", "published_at", "is_published", "updated_at")
    list_filter = ("approval_status", "is_published", "category", "published_at")
    search_fields = ("title", "excerpt", "content")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 30
    summernote_fields = ("content",)

    def save_model(self, request, obj, form, change):
        if obj.author is None:
            obj.author = request.user
        super().save_model(request, obj, form, change)


@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ("name", "post", "is_approved", "created_at")
    list_filter = ("is_approved", "created_at")
    search_fields = ("name", "email", "body")


@admin.register(BlogLike)
class BlogLikeAdmin(admin.ModelAdmin):
    list_display = ("post", "user", "created_at")
    list_filter = ("created_at",)
    search_fields = ("post__title", "user__username", "user__email")
