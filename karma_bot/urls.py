"""
URLs principales del proyecto karma_bot
Conecta las rutas de la aplicación bot_app
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('bot_app.urls')),  # Rutas de nuestra aplicación
]