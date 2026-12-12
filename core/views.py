from django.shortcuts import render, redirect
from django.db.models import Q, Count
from django.http import JsonResponse, Http404
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from blog.models import BlogComment, BlogLike, BlogPost
from .models import Course

import json
import logging
import os
import urllib.request
import urllib.error
from django.http import JsonResponse


logger = logging.getLogger(__name__)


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
    requested_service = request.GET.get("service", "")
    if request.GET.get("request") == "demo":
        requested_service = requested_service or "Free Demo"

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
        except Exception as exc:
            logger.exception("Contact email could not be sent: %s", exc)
            error = True

    return render(request, "core/contact.html", {"submitted": submitted, "error": error, "requested_service": requested_service})


def enrollment(request):
    submitted = False
    error = False

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        program = request.POST.get("program", "").strip()
        message = request.POST.get("message", "").strip()

        subject = f"New Enrollment Request: {program} — {name}"
        body = (
            f"Name: {name}\n"
            f"Email: {email}\n"
            f"Phone: {phone}\n"
            f"Program: {program}\n\n"
            f"Message:\n{message}\n\n"
            "---\n"
            f"Reply directly to this email to respond to {name}.\n"
            f"Their email: {email}"
        )

        try:
            from django.core.mail import EmailMessage

            mail = EmailMessage(
                subject=subject,
                body=body,
                from_email=f"KnowledgeUpgrad <{settings.DEFAULT_FROM_EMAIL}>",
                to=["contact@knowledgeupgrad.com", settings.CONTACT_EMAIL],
                reply_to=[email],
            )
            mail.send(fail_silently=False)
            submitted = True
        except Exception as exc:
            logger.exception("Enrollment email could not be sent: %s", exc)
            error = True

    return render(request, "core/enrollment.html", {
        "submitted": submitted,
        "error": error,
    })


def blog(request):
    selected_category = request.GET.get("category", "").strip()
    posts = BlogPost.objects.filter(
        is_published=True,
        approval_status="approved",
        published_at__lte=timezone.now(),
    ).annotate(
        approved_comment_count=Count("comments", filter=Q(comments__is_approved=True))
    )
    if selected_category:
        posts = posts.filter(category=selected_category)   # unchanged

    liked_blog_posts = set(request.session.get("liked_blog_posts", []))
    return render(request, "blog/list.html", {
        "posts": posts,
        "categories": BlogPost.CATEGORY_CHOICES,
        "selected_category": selected_category,
        "liked_blog_posts": liked_blog_posts,
    })


def blog_detail(request, slug):
    post = BlogPost.objects.filter(slug=slug, is_published=True, approval_status="approved", published_at__lte=timezone.now()).first()
    if post is None:
        from django.http import Http404
        raise Http404("Blog post not found")

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        body = request.POST.get("body", "").strip()
        if name and body:
            BlogComment.objects.create(post=post, name=name, email=email, body=body, is_approved=True)
            return redirect(f"{request.path}?commented=1#blog-comments")

    comment_submitted = request.GET.get("commented") == "1"
    comments = post.comments.filter(is_approved=True)
    liked_blog_posts = set(request.session.get("liked_blog_posts", []))
    if request.user.is_authenticated:
        liked_blog_posts.update(BlogLike.objects.filter(user=request.user).values_list("post__slug", flat=True))

    return render(request, "blog/detail.html", {
        "post": post,
        "comments": comments,
        "comment_submitted": comment_submitted,
        "post_is_liked": slug in liked_blog_posts,
    })


def analytics_automation(request):
    modules = (
        ("Business & Data Flow", "Map the decisions, metrics and source systems your team depends on."),
        ("Reporting Automation", "Replace repeated exports and manual spreadsheets with reliable scheduled reports."),
        ("Data Preparation", "Clean, validate and transform data into consistent business-ready datasets."),
        ("Analytics Data Model", "Create clear definitions and structures that keep every dashboard consistent."),
        ("Interactive Dashboards", "Give leaders and teams an accessible view of trends, exceptions and performance."),
        ("Production & Monitoring", "Deploy the workflow, track quality and support ongoing business changes."),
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


def chatbot(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required."}, status=405)

    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON request."}, status=400)

    message = str(payload.get("message", "")).strip()
    if not message:
        return JsonResponse({"error": "Please enter a message."}, status=400)
    if len(message) > 2000:
        return JsonResponse({"error": "Message is too long."}, status=400)

    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
    azure_api_key = os.getenv("AZURE_OPENAI_API_KEY", "")
    deployment = os.getenv("OPENAI_GPT4_DEPLOYMENT_NAME", "")
    api_version = os.getenv("OPENAI_API_VERSION", "").strip().strip('"').strip("'")

    required_azure = {
        "AZURE_OPENAI_ENDPOINT": azure_endpoint,
        "AZURE_OPENAI_API_KEY": azure_api_key,
        "OPENAI_GPT4_DEPLOYMENT_NAME": deployment,
        "OPENAI_API_VERSION": api_version,
    }
    missing_azure = [name for name, value in required_azure.items() if not value]

    if missing_azure:
        return JsonResponse(
            {"error": "The chatbot configuration is incomplete.", "missing": missing_azure},
            status=503,
        )

    today = timezone.localdate()
    courses = Course.objects.filter(
        is_published=True,
        published_at__lte=timezone.now(),
    ).filter(Q(end_date__isnull=True) | Q(end_date__gte=today))

    course_context = "\n".join(
        f"- {course.title}: {course.short_description}"
        for course in courses[:20]
    )
    blog_posts = BlogPost.objects.filter(
        is_published=True,
        approval_status="approved",
        published_at__lte=timezone.now(),
    )[:20]
    blog_context = "\n".join(
        f"- {post.title}: {post.excerpt or post.category}" for post in blog_posts
    )

    knowledge_context = f"""
KnowledgeUpgrad is a technology and education company offering IT services, practical training,
EdTech solutions, analytics, GenAI, machine learning, database assistants, and finance insights.

Contact: +91 9889890316
Email: contact@knowledgeupgrad.com
Website pages: Home, About Us, Innovation & Services, Blog, Contact Us, Enrollment.

Published courses:
{course_context or '- No courses currently published.'}

Recent blog posts:
{blog_context or '- No posts currently published.'}

Available service areas:
- Analytics Automation
- GenAI DB Assistant
- GenAI Finance Insights
- ML Classification Model
- EdTech Consulting
"""

    request_body = {
        "temperature": 0.3,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are the official KnowledgeUpgrad website assistant. Answer only using the provided "
                    "website knowledge. Be concise, helpful, accurate, and friendly. If a question is not "
                    "covered by the website context, say that you do not have that information and suggest "
                    "contacting KnowledgeUpgrad at contact@knowledgeupgrad.com or +91 9889890316. Do not invent "
                    "courses, prices, dates, policies, or partnerships.\n\n" + knowledge_context
                ),
            },
            {"role": "user", "content": message},
        ],
    }

    from urllib.parse import quote, urlencode
    azure_url = (
        f"{azure_endpoint}/openai/deployments/{quote(deployment, safe='')}"
        f"/chat/completions?{urlencode({'api-version': api_version})}"
    )

    api_request = urllib.request.Request(
        azure_url,
        data=json.dumps(request_body).encode("utf-8"),
        headers={
            "api-key": azure_api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )

    fallback_answer = None
    lower_message = message.lower()

    if any(word in lower_message for word in ("contact", "phone", "email", "reach", "support")):
        fallback_answer = "You can contact KnowledgeUpgrad by email at contact@knowledgeupgrad.com or by phone at +91 9889890316."
    elif any(word in lower_message for word in ("course", "training", "learn", "enroll", "enrol")):
        if courses.exists():
            course_names = ", ".join(course.title for course in courses[:8])
            fallback_answer = f"KnowledgeUpgrad currently offers: {course_names}. Visit the Services or Enrollment page for more information."
        else:
            fallback_answer = "Please visit the Services page or contact us for information about current courses and enrollment."
    elif any(word in lower_message for word in ("service", "analytics", "genai", "machine learning", "ml", "edtech", "database", "finance")):
        fallback_answer = (
            "KnowledgeUpgrad offers Analytics Automation, GenAI DB Assistant, GenAI Finance Insights, "
            "ML Classification Model, and EdTech Consulting. Use the Services page to explore each option."
        )
    elif any(word in lower_message for word in ("blog", "article", "news", "category")):
        fallback_answer = "You can explore KnowledgeUpgrad articles on the Blog page and filter posts by their categories."
    elif any(word in lower_message for word in ("hello", "hi", "hey", "who are you")):
        fallback_answer = "Hello! I can help you explore KnowledgeUpgrad courses, services, blog content, enrollment, and contact information."

    if fallback_answer is None:
        fallback_answer = (
            "I can help with KnowledgeUpgrad courses, services, enrollment, blog topics, and contact details. "
            "For other information, please email contact@knowledgeupgrad.com or call +91 9889890316."
        )

    try:
        with urllib.request.urlopen(api_request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
        answer = result["choices"][0]["message"]["content"].strip()
        return JsonResponse({"answer": answer})
    except urllib.error.HTTPError:
        return JsonResponse({"answer": fallback_answer})
    except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError):
        return JsonResponse({"answer": fallback_answer})


def edtech_consulting(request):
    return render(request, "core/edtech_consulting.html")


def privacy_policy(request):
    return render(request, "core/privacy_policy.html")


def terms(request):
    return render(request, "core/terms.html")


def refund_policy(request):
    return render(request, "core/refund_policy.html")


def blog_like(request, slug):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required."}, status=405)

    post = BlogPost.objects.filter(slug=slug, is_published=True, approval_status="approved", published_at__lte=timezone.now()).first()
    if post is None:
        raise Http404

    liked_slugs = set(request.session.get("liked_blog_posts", []))

    if request.user.is_authenticated:
        like, created = BlogLike.objects.get_or_create(post=post, user=request.user)
        if created:
            liked = True
            liked_slugs.add(slug)
            post.like_count = post.likes.count()
        else:
            like.delete()
            liked = False
            liked_slugs.discard(slug)
            post.like_count = post.likes.count()
    elif slug in liked_slugs:
        liked_slugs.remove(slug)
        post.like_count = max(0, post.like_count - 1)
        liked = False
    else:
        liked_slugs.add(slug)
        post.like_count += 1
        liked = True

    post.save(update_fields=["like_count"])
    request.session["liked_blog_posts"] = list(liked_slugs)

    return JsonResponse({"liked": liked, "like_count": post.like_count})
