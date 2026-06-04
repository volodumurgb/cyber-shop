from django.contrib import admin
from django.urls import path, include
from django.conf import settings             # Обов'язково
from django.conf.urls.static import static   # Обов'язково

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('shop.urls')),
    path('catalog/', include('catalog.urls')),
    path('about/', include('about.urls')),
    path('contacts/', include('contacts.urls')),
    path('users/', include('users.urls')),
]

# ЦЕЙ БЛОК ДОЗВОЛЯЄ БРАУЗЕРУ БАЧИТИ КАРТИНКИ
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)