"""
Configuración de la aplicación bot_app
"""
from django.apps import AppConfig


class BotAppConfig(AppConfig):
    """
    Configuración de la aplicación del bot
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'bot_app'
    verbose_name = 'Bot de Telegram'