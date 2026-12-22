from django.contrib import admin
from django.urls import include, path

from core.media_views import serve_media

urlpatterns = [
    path("", include("core.urls")),
    path("movies/", include("movies.urls")),
    path("actors/", include("actors.urls")),
    path("accounts/", include("accounts.urls")),
    path("reviews/", include("reviews.urls")),
    path("admin/", admin.site.urls),
    path("media/<path:filename>", serve_media),
]