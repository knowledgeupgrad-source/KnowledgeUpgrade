from django.urls import path
from django.views.generic.base import RedirectView

from . import views

urlpatterns = [
    path("favicon.ico", RedirectView.as_view(url="/static/images/favicon.ico", permanent=True), name="favicon"),
    path("", views.home, name="home"),
    path("about-us/", views.about, name="about"),
    path("services/", views.services, name="services"),
    path("contact-us/", views.contact, name="contact"),
    path("enrollment/", views.enrollment, name="enrollment"),
    path("blog/", views.blog, name="blog"),
    path("blog/<slug:slug>/", views.blog_detail, name="blog_detail"),
    path("blog/<slug:slug>/like/", views.blog_like, name="blog_like"),

    path("analytics_automation/", views.analytics_automation, name="analytics_automation"),
    path("genai_db_assistant/", views.genai_db_assistant, name="genai_db_assistant"),
    path("genai_finance_insights/", views.genai_finance_insights, name="genai_finance_insights"),
    path("ml_classification_model/", views.ml_classification_model, name="ml_classification_model"),
    path("courses/<slug:slug>/", views.course_detail, name="course_detail"),
    path("api/chatbot/", views.chatbot, name="chatbot"),
    path("edtech_consulting/", views.edtech_consulting, name="edtech_consulting"),
    path("privacy-policy/", views.privacy_policy, name="privacy_policy"),
    path("terms/", views.terms, name="terms"),
    path("refund-policy/", views.refund_policy, name="refund_policy"),
]
