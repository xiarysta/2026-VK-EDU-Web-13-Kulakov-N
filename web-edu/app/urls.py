"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.http import FileResponse, HttpResponse
from django.urls import path, include
from django.utils.timezone import now


def cache_demo(request):
    timestamp = now().isoformat(timespec="microseconds")
    return HttpResponse(f"Generated at {timestamp}\n", content_type="text/plain")


def benchmark_file(request):
    return FileResponse((settings.STATIC_ROOT / "benchmark.txt").open("rb"))


urlpatterns = [
    path('cache-demo/', cache_demo),
    path('benchmark.txt', benchmark_file),
    path('admin/', admin.site.urls),
    path('', include("questions.urls")), # если префикс = '', то иди ищи в questions/urls.py
    path('', include("users.urls")),
]

if settings.DEBUG:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
