from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from django.views.static import serve
from dashboard import views as dashboard_views


def health_check(request):
    return JsonResponse({'status': 'ok', 'service': 'UrbanCadastral AI'})


urlpatterns = [
    path('health/', health_check, name='health_check'),
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('dashboard/', dashboard_views.dashboard_home, name='dashboard_alias'),
    path('accounts/', include('accounts.urls')),
    path('projects/', include('projects.urls')),
    path('datasets/', include('datasets.urls')),
    path('ai/', include('ai_engine.urls')),
    path('gis/', include('gis_engine.urls')),
    path('map/', include('mapviewer.urls')),
    path('validation/', include('validation.urls')),
    path('ground-truth/', include('ground_truth.urls')),
    path('reports/', include('reports.urls')),

    # REST API endpoints
    path('api/', include('config.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
elif getattr(settings, 'SERVE_MEDIA', False):
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]

