"""
Comando personalizado de Django para iniciar el bot de Telegram
Uso: python manage.py run_bot
"""
from django.core.management.base import BaseCommand
from bot_app.bot import TelegramBot


class Command(BaseCommand):
    """
    Comando para ejecutar el bot de Telegram integrado con Django
    """
    help = 'Inicia el bot de Telegram para captura de usuarios'

    def handle(self, *args, **options):
        """
        Ejecuta el bot cuando se llama al comando
        """
        self.stdout.write(self.style.SUCCESS('🤖 Iniciando bot de Telegram...'))
        
        # Crear instancia del bot
        bot = TelegramBot()
        
        # Iniciar el bot (esto bloqueará el hilo hasta Ctrl+C)
        try:
            bot.run()
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\n⚠️ Bot detenido por el usuario'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error al ejecutar el bot: {e}'))