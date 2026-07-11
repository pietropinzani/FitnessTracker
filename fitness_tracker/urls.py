from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('workouts.urls')),
]

# Serve user-uploaded files (profile pictures) during local development.
# In production, a real web server (or whitenoise-style setup) should serve
# these instead, but for this assignment's demo/deploy target this is fine.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
