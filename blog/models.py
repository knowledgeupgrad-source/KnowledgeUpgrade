from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


CATEGORY_CHOICES = (
    ("AI & Machine Learning", "AI & Machine Learning"),
    ("Data Analytics", "Data Analytics"),
    ("GenAI & LLM", "GenAI & LLM"),
    ("Finance", "Finance"),
    ("Economics", "Economics"),
    ("Stock Market", "Stock Market"),
    ("Investing", "Investing"),
    ("Personal Finance", "Personal Finance"),
    ("FinTech", "FinTech"),
    ("Business & Startups", "Business & Startups"),
    ("Crypto & Digital Assets", "Crypto & Digital Assets"),
    ("EdTech", "EdTech"),
    ("Career & Jobs", "Career & Jobs"),
    ("Industry News", "Industry News"),
    ("Tutorials", "Tutorials"),
)


class BlogPost(models.Model):
    CATEGORY_CHOICES = CATEGORY_CHOICES

    title = models.CharField(max_length=240)
    slug = models.SlugField(max_length=260, unique=True, blank=True)
    excerpt = models.TextField(blank=True)
    content = models.TextField()
    featured_image = models.ImageField(upload_to="blog/", blank=True, null=True)
    category = models.CharField(max_length=100, default="AI News", choices=CATEGORY_CHOICES)
    source_link = models.URLField(blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="blog_posts", null=True, blank=True)
    approval_status = models.CharField(max_length=20, choices=(("draft", "Draft"), ("approved", "Approved"), ("rejected", "Rejected")), default="approved")
    published_at = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    like_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("-published_at", "-created_at")
        indexes = [
            models.Index(fields=("-published_at",)),
            models.Index(fields=("is_published", "-published_at")),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 2
            while BlogPost.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class BlogComment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name="comments")
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    body = models.TextField(max_length=1500)
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at",)

    def __str__(self):
        return f"Comment by {self.name} on {self.post.title}"


class BlogLike(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blog_likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("post", "user"), name="unique_blog_like_per_user"),
        ]

    def __str__(self):
        return f"{self.user.username} likes {self.post.title}"
