"""
URLs de la aplicación bot_app
Define las rutas para el dashboard web
"""
from django.urls import path
from . import views

app_name = 'bot_app'

urlpatterns = [
    # Dashboard principal
    path('', views.dashboard, name='dashboard'),
    
    # Operaciones con usuarios
    path('usuario/<int:usuario_id>/', views.obtener_usuario, name='obtener_usuario'),
    path('usuario/<int:usuario_id>/editar/', views.editar_usuario, name='editar_usuario'),
    path('usuario/<int:usuario_id>/eliminar/', views.eliminar_usuario, name='eliminar_usuario'),
    
    # Exportar Excel
    path('exportar/', views.exportar_excel, name='exportar_excel'),
]