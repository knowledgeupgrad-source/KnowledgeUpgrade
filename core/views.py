from django.shortcuts import render
from django.utils import timezone
from django.db.models import Q

from blog.models import BlogPost
from .models import Course


def home(request):
    today = timezone.localdate()
    courses = Course.objects.filter(is_published=True, published_at__lte=timezone.now()).filter(Q(end_date__isnull=True) | Q(end_date__gte=today)).order_by("-published_at")[:4]
    return render(request, "core/home.html", {"courses": courses})


def about(request):
    return render(request, "core/about.html")


def services(request):
    today = timezone.localdate()
    courses = Course.objects.filter(is_published=True, published_at__lte=timezone.now()).filter(Q(end_date__isnull=True) | Q(end_date__gte=today)).order_by("-published_at")
    return render(request, "core/services.html", {"courses": courses})


def contact(request):
    return render(request, "core/contact.html")


def enrollment(request):
    return render(request, "core/enrollment.html")


def blog(request):
    posts = BlogPost.objects.filter(is_published=True, approval_status="approved", published_at__lte=timezone.now())
    return render(request, "blog/list.html", {"posts": posts})


def blog_detail(request, slug):
    post = BlogPost.objects.filter(slug=slug, is_published=True, approval_status="approved", published_at__lte=timezone.now()).first()
    if post is None:
        from django.http import Http404
        raise Http404("Blog post not found")
    return render(request, "blog/detail.html", {"post": post})


def analytics_automation(request):
    modules = (
        ("Project Kickoff & Data Flow", "Understand business problems and analytics pipelines."),
        ("SQL for Analytics", "Master joins, views, CTEs and window functions."),
        ("Python for ETL", "Clean, transform and load data with reusable scripts."),
        ("Database Design", "Design normalized schemas and connect Python to PostgreSQL."),
        ("Dashboarding", "Build and deploy interactive dashboards."),
        ("Final Integration", "Optimize, document and prepare for technical interviews."),
    )
    return render(request, "core/analytics_automation.html", {"modules": modules})


def genai_db_assistant(request):
    return render(request, "core/genai_db_assistant.html")


def genai_finance_insights(request):
    return render(request, "core/genai_finance_insights.html")


def ml_classification_model(request):
    return render(request, "core/ml_classification_model.html")


def course_detail(request, slug):
    today = timezone.localdate()
    course = Course.objects.filter(slug=slug, is_published=True, published_at__lte=timezone.now()).filter(Q(end_date__isnull=True) | Q(end_date__gte=today)).first()
    if course is None:
        from django.http import Http404
        raise Http404("Course not found")
    return render(request, "core/course_detail.html", {"course": course})
