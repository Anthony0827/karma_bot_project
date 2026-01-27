"""
Bot de Telegram - Lógica Principal
Gestiona la conversación con usuarios y captura datos mediante IA
ALMACENAMIENTO: Solo Excel (NO base de datos SQL)
"""
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from django.conf import settings
from .models import Usuario
from .ai_handler import AIHandler
from .excel_manager import ExcelManager
import logging

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramBot:
    """
    Clase principal del bot de Telegram
    Gestiona el flujo de conversación y captura de datos
    """
    
    def __init__(self):
        """Inicializa el bot con sus componentes"""
        self.token = settings.TELEGRAM_BOT_TOKEN
        self.ai_handler = AIHandler()
        self.excel_manager = ExcelManager()
        
        # Estados del formulario conversacional
        self.ESTADOS = {
            'INICIO': 'inicio',
            'ESPERANDO_NOMBRE': 'nombre',
            'ESPERANDO_APELLIDOS': 'apellidos',
            'ESPERANDO_TELEFONO': 'telefono',
            'ESPERANDO_DIRECCION': 'direccion',
            'ESPERANDO_EMAIL': 'email',
            'COMPLETADO': 'completado'
        }
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Comando /start - Inicia la conversación con el bot
        """
        user = update.effective_user
        telegram_id = user.id
        username = user.username if user.username else "usuario"
        
        logger.info(f"Usuario {telegram_id} (@{username}) inició conversación")
        
        # Verificar si el usuario ya existe en Excel
        usuario_existente = self.excel_manager.obtener_usuario_por_telegram_id(telegram_id)
        
        if usuario_existente and usuario_existente.get('datos_completos'):
            await update.message.reply_text(
                "¡Hola de nuevo! Veo que ya has completado el formulario anteriormente.\n\n"
                "Tus datos ya están siendo procesados por nuestro equipo. "
                "Si necesitas actualizar algún dato, por favor contacta directamente con nosotros."
            )
            return
        
        # Crear objeto Usuario nuevo o usar el existente
        if not usuario_existente:
            usuario_obj = Usuario(
                telegram_id=telegram_id,
                telegram_username=username
            )
            logger.info(f"Nuevo usuario creado: {telegram_id}")
        else:
            # Usuario existe pero no completó el formulario, reiniciar
            usuario_obj = Usuario.from_dict(usuario_existente)
            logger.info(f"Reiniciando captura para usuario {telegram_id}")
        
        # Generar saludo inicial con IA
        saludo = self.ai_handler.generar_saludo_inicial(username)
        await update.message.reply_text(saludo)
        
        # Establecer estado inicial
        context.user_data['estado'] = self.ESTADOS['ESPERANDO_NOMBRE']
        context.user_data['usuario'] = usuario_obj
    
    async def manejar_mensaje(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Maneja todos los mensajes de texto del usuario
        Procesa según el estado actual del formulario
        """
        user = update.effective_user
        mensaje_usuario = update.message.text
        estado_actual = context.user_data.get('estado', self.ESTADOS['INICIO'])
        
        logger.info(f"Usuario {user.id} en estado '{estado_actual}' escribió: {mensaje_usuario}")
        
        # Si no hay estado, iniciar con /start
        if estado_actual == self.ESTADOS['INICIO']:
            await self.start(update, context)
            return
        
        # Si ya completó el formulario
        if estado_actual == self.ESTADOS['COMPLETADO']:
            await update.message.reply_text(
                "Tus datos ya han sido procesados. ¡Gracias por tu paciencia! "
                "Nuestro equipo se pondrá en contacto contigo pronto."
            )
            return
        
        # Obtener el usuario del contexto
        usuario_obj = context.user_data.get('usuario')
        if not usuario_obj:
            # Recuperar del Excel si se perdió la referencia
            usuario_data = self.excel_manager.obtener_usuario_por_telegram_id(user.id)
            if usuario_data:
                usuario_obj = Usuario.from_dict(usuario_data)
                context.user_data['usuario'] = usuario_obj
            else:
                await self.start(update, context)
                return
        
        # Procesar según el campo que estamos esperando
        if estado_actual == self.ESTADOS['ESPERANDO_NOMBRE']:
            await self._procesar_nombre(update, context, mensaje_usuario, usuario_obj)
        
        elif estado_actual == self.ESTADOS['ESPERANDO_APELLIDOS']:
            await self._procesar_apellidos(update, context, mensaje_usuario, usuario_obj)
        
        elif estado_actual == self.ESTADOS['ESPERANDO_TELEFONO']:
            await self._procesar_telefono(update, context, mensaje_usuario, usuario_obj)
        
        elif estado_actual == self.ESTADOS['ESPERANDO_DIRECCION']:
            await self._procesar_direccion(update, context, mensaje_usuario, usuario_obj)
        
        elif estado_actual == self.ESTADOS['ESPERANDO_EMAIL']:
            await self._procesar_email(update, context, mensaje_usuario, usuario_obj)
    
    async def _procesar_nombre(self, update, context, mensaje, usuario_obj):
        """Procesa y valida el nombre usando IA"""
        resultado = self.ai_handler.validar_dato('nombre', mensaje)
        
        if resultado['es_valido']:
            # Guardar nombre
            usuario_obj.nombre = resultado['dato_extraido']
            
            # Guardar en Excel
            self.excel_manager.agregar_usuario(usuario_obj.to_dict())
            
            # Avanzar al siguiente campo
            context.user_data['estado'] = self.ESTADOS['ESPERANDO_APELLIDOS']
            
            # Enviar respuesta de la IA
            await update.message.reply_text(resultado['respuesta_bot'])
        else:
            # No es válido, pedir de nuevo con mensaje de IA
            await update.message.reply_text(resultado['respuesta_bot'])
    
    async def _procesar_apellidos(self, update, context, mensaje, usuario_obj):
        """Procesa y valida los apellidos usando IA"""
        resultado = self.ai_handler.validar_dato('apellidos', mensaje)
        
        if resultado['es_valido']:
            usuario_obj.apellidos = resultado['dato_extraido']
            self.excel_manager.agregar_usuario(usuario_obj.to_dict())
            
            context.user_data['estado'] = self.ESTADOS['ESPERANDO_TELEFONO']
            await update.message.reply_text(resultado['respuesta_bot'])
        else:
            await update.message.reply_text(resultado['respuesta_bot'])
    
    async def _procesar_telefono(self, update, context, mensaje, usuario_obj):
        """Procesa y valida el teléfono usando IA"""
        resultado = self.ai_handler.validar_dato('telefono', mensaje)
        
        if resultado['es_valido']:
            usuario_obj.telefono = resultado['dato_extraido']
            self.excel_manager.agregar_usuario(usuario_obj.to_dict())
            
            context.user_data['estado'] = self.ESTADOS['ESPERANDO_DIRECCION']
            await update.message.reply_text(resultado['respuesta_bot'])
        else:
            await update.message.reply_text(resultado['respuesta_bot'])
    
    async def _procesar_direccion(self, update, context, mensaje, usuario_obj):
        """Procesa y valida la dirección usando IA"""
        resultado = self.ai_handler.validar_dato('direccion', mensaje)
        
        if resultado['es_valido']:
            usuario_obj.direccion = resultado['dato_extraido']
            self.excel_manager.agregar_usuario(usuario_obj.to_dict())
            
            context.user_data['estado'] = self.ESTADOS['ESPERANDO_EMAIL']
            await update.message.reply_text(resultado['respuesta_bot'])
        else:
            await update.message.reply_text(resultado['respuesta_bot'])
    
    async def _procesar_email(self, update, context, mensaje, usuario_obj):
        """Procesa y valida el email (opcional) usando IA"""
        resultado = self.ai_handler.validar_dato('email', mensaje)
        
        if resultado['es_valido']:
            # Email puede ser None si el usuario no tiene
            usuario_obj.email = resultado['dato_extraido']
            usuario_obj.datos_completos = True
            
            # Guardar en Excel con datos completos
            self.excel_manager.agregar_usuario(usuario_obj.to_dict())
            
            # Marcar como completado
            context.user_data['estado'] = self.ESTADOS['COMPLETADO']
            
            # Mensaje final
            mensaje_final = (
                "✅ ¡Perfecto! Todos tus datos han sido registrados correctamente.\n\n"
                "Nuestro equipo los está procesando y se pondrá en contacto contigo "
                "en las próximas horas.\n\n"
                "Gracias por confiar en Karma Agencia. ¡Que tengas un excelente día!"
            )
            
            await update.message.reply_text(mensaje_final)
            logger.info(f"✅ Usuario {usuario_obj.telegram_id} completó el formulario")
        else:
            await update.message.reply_text(resultado['respuesta_bot'])
    
    async def ayuda(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /ayuda - Muestra información de ayuda"""
        mensaje_ayuda = (
            "🤖 *Bot de Karma Agencia*\n\n"
            "Soy un asistente virtual que te ayudará a registrarte.\n\n"
            "📝 *Comandos disponibles:*\n"
            "/start - Iniciar o reiniciar el registro\n"
            "/ayuda - Mostrar este mensaje\n\n"
            "Si tienes dudas durante el proceso, simplemente escríbeme "
            "y haré mi mejor esfuerzo por ayudarte."
        )
        await update.message.reply_text(mensaje_ayuda, parse_mode='Markdown')
    
    def run(self):
        """
        Inicia el bot y lo mantiene en ejecución
        Este método bloquea el hilo hasta que se detenga el bot
        """
        logger.info("🚀 Iniciando bot de Telegram...")
        
        # Crear la aplicación del bot
        application = Application.builder().token(self.token).build()
        
        # Registrar manejadores de comandos
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("ayuda", self.ayuda))
        
        # Registrar manejador de mensajes de texto
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.manejar_mensaje))
        
        # Iniciar el bot
        logger.info("✅ Bot iniciado correctamente. Presiona Ctrl+C para detener.")
        application.run_polling(allowed_updates=Update.ALL_TYPES)