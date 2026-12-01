from django.shortcuts import render
from django.utils import timezone
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings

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
    submitted = False
    error = False
    if request.method == "POST":
        name     = request.POST.get("name", "").strip()
        email    = request.POST.get("email", "").strip()
        phone    = request.POST.get("phone", "").strip()
        interest = request.POST.get("interest", "").strip()
        message  = request.POST.get("message", "").strip()

        subject = f"New Enquiry from {name} ({email})"
        body = (
            f"Name:     {name}\n"
            f"Email:    {email}\n"
            f"Phone:    {phone}\n"
            f"Interest: {interest}\n\n"
            f"Message:\n{message}\n\n"
            f"---\n"
            f"Reply directly to this email to respond to {name}.\n"
            f"Their email: {email}"
        )
        try:
            from django.core.mail import EmailMessage
            msg = EmailMessage(
                subject=subject,
                body=body,
                from_email=f"KnowledgeUpgrad <{settings.DEFAULT_FROM_EMAIL}>",
                to=["contact@knowledgeupgrad.com", "knowledgeupgrad06@gmail.com"],
                reply_to=[email],
            )
            msg.send(fail_silently=False)
            submitted = True
        except Exception:
            error = True

    return render(request, "core/contact.html", {"submitted": submitted, "error": error})


def enrollment(request):
    return render(request, "core/enrollment.html")


def blog(request):
    selected_category = request.GET.get("category", "").strip()
    posts = BlogPost.objects.filter(
        is_published=True,
        approval_status="approved",
        published_at__lte=timezone.now(),
    )
    if selected_category:
        posts = posts.filter(category=selected_category)

    return render(request, "blog/list.html", {
        "posts": posts,
        "categories": BlogPost.CATEGORY_CHOICES,
        "selected_category": selected_category,
    })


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


def edtech_consulting(request):
    return render(request, "core/edtech_consulting.html")
