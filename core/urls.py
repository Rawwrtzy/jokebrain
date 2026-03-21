# Core URL configuration with api/vl versioning and swagger
from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="Joke Trivia API",
        default_version='v1',
        description="Get a joke and trivia question by category"
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('jokes.urls')),
    re_path(r'^swagger/', schema_view.with_ui('swagger')),
    path('', TemplateView.as_view(template_name='dashboard.html')),
]