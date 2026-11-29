from django.contrib import admin

from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "price", "is_published", "published_at", "end_date", "author", "updated_at")
    list_filter = ("is_published", "level", "published_at", "end_date")
    search_fields = ("title", "short_description", "overview")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    readonly_fields = ("author", "created_at", "updated_at")
    list_per_page = 30

    fieldsets = (
        ("Course", {"fields": ("title", "slug", "short_description", "overview", "featured_image")}),
        ("Course Details", {"fields": ("price", "duration", "level", "skills", "modules")}),
        ("Publishing", {"fields": ("is_published", "published_at", "end_date")}),
        ("Audit", {"fields": ("author", "created_at", "updated_at")}),
    )

    def save_model(self, request, obj, form, change):
        if obj.author is None:
            obj.author = request.user
        super().save_model(request, obj, form, change)
