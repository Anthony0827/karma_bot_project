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
from .sheets_manager import SheetsManager
import logging

# ------------------------------------------------------------------
# Logging
# ------------------------------------------------------------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


class TelegramBot:
    """
    Clase principal del bot de Telegram
    Gestiona el flujo de conversación y captura de datos
    """

    def __init__(self):
        self.token = settings.TELEGRAM_BOT_TOKEN
        self.ai_handler = AIHandler()
        self.sheets_manager = SheetsManager()

        # Estados del formulario
        self.ESTADOS = {
            "INICIO": "inicio",
            "ESPERANDO_NOMBRE": "nombre",
            "ESPERANDO_APELLIDOS": "apellidos",
            "ESPERANDO_TELEFONO": "telefono",
            "ESPERANDO_DIRECCION": "direccion",
            "ESPERANDO_EMAIL": "email",
            "COMPLETADO": "completado",
        }

    # ------------------------------------------------------------------
    # Comandos
    # ------------------------------------------------------------------

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        telegram_id = user.id
        username = user.username or "usuario"

        logger.info(f"Usuario {telegram_id} (@{username}) inició conversación")

        usuario_excel = self.sheets_manager.obtener_usuario_por_telegram_id(telegram_id)

        if usuario_excel and usuario_excel.get("datos_completos"):
            await update.message.reply_text(
                "¡Hola de nuevo! 😊\n\n"
                "Ya tenemos tus datos y están siendo procesados por nuestro equipo.\n"
                "Si necesitas actualizar algo, contáctanos directamente."
            )
            return

        if usuario_excel:
            usuario_obj = Usuario.from_dict(usuario_excel)
            logger.info(f"Usuario existente retomando registro: {telegram_id}")
        else:
            usuario_obj = Usuario(
                telegram_id=telegram_id,
                telegram_username=username,
            )
            logger.info(f"Nuevo usuario creado: {telegram_id}")

        saludo = self.ai_handler.generar_saludo_inicial(username)
        await update.message.reply_text(saludo)

        context.user_data["estado"] = self.ESTADOS["ESPERANDO_NOMBRE"]
        context.user_data["usuario"] = usuario_obj

    # ------------------------------------------------------------------
    # Mensajes
    # ------------------------------------------------------------------

    async def manejar_mensaje(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        mensaje_usuario = update.message.text.strip()
        estado_actual = context.user_data.get("estado", self.ESTADOS["INICIO"])

        logger.info(
            f"Usuario {update.effective_user.id} "
            f"en estado '{estado_actual}' escribió: {mensaje_usuario}"
        )

        if estado_actual == self.ESTADOS["INICIO"]:
            await self.start(update, context)
            return

        if estado_actual == self.ESTADOS["COMPLETADO"]:
            await update.message.reply_text(
                "Tus datos ya fueron registrados ✅\n"
                "Nuestro equipo se pondrá en contacto contigo pronto."
            )
            return

        usuario_obj = context.user_data.get("usuario")
        if not usuario_obj:
            data = self.sheets_manager.obtener_usuario_por_telegram_id(
                update.effective_user.id
            )
            if not data:
                await self.start(update, context)
                return
            usuario_obj = Usuario.from_dict(data)
            context.user_data["usuario"] = usuario_obj

        if estado_actual == self.ESTADOS["ESPERANDO_NOMBRE"]:
            await self._procesar_nombre(update, context, mensaje_usuario, usuario_obj)

        elif estado_actual == self.ESTADOS["ESPERANDO_APELLIDOS"]:
            await self._procesar_apellidos(update, context, mensaje_usuario, usuario_obj)

        elif estado_actual == self.ESTADOS["ESPERANDO_TELEFONO"]:
            await self._procesar_telefono(update, context, mensaje_usuario, usuario_obj)

        elif estado_actual == self.ESTADOS["ESPERANDO_DIRECCION"]:
            await self._procesar_direccion(update, context, mensaje_usuario, usuario_obj)

        elif estado_actual == self.ESTADOS["ESPERANDO_EMAIL"]:
            await self._procesar_email(update, context, mensaje_usuario, usuario_obj)

    # ------------------------------------------------------------------
    # Procesadores (IMPORTANTE: defensas añadidas)
    # ------------------------------------------------------------------

    async def _procesar_nombre(self, update, context, mensaje, usuario):
        resultado = self.ai_handler.validar_dato('nombre', mensaje)
        logger.info(f"IA NOMBRE → {resultado}")

        # CRÍTICO: Solo avanzar si HAY dato extraído
        if resultado.get('es_valido') and resultado.get('dato_extraido'):
            usuario.nombre = resultado['dato_extraido']
            self.sheets_manager.agregar_usuario(usuario.to_dict())
            context.user_data['estado'] = self.ESTADOS['ESPERANDO_APELLIDOS']
            logger.info(f"✅ NOMBRE GUARDADO: {usuario.nombre}")

        await update.message.reply_text(resultado['respuesta_bot'])

    async def _procesar_apellidos(self, update, context, mensaje, usuario):
        resultado = self.ai_handler.validar_dato("apellidos", mensaje)
        logger.info(f"IA APELLIDOS → {resultado}")

        if resultado.get("es_valido") and resultado.get("dato_extraido"):
            usuario.apellidos = resultado["dato_extraido"]

            self.sheets_manager.agregar_usuario(usuario.to_dict())
            context.user_data["estado"] = self.ESTADOS["ESPERANDO_TELEFONO"]

        await update.message.reply_text(resultado["respuesta_bot"])

    async def _procesar_telefono(self, update, context, mensaje, usuario):
        resultado = self.ai_handler.validar_dato("telefono", mensaje)
        logger.info(f"IA TELÉFONO → {resultado}")

        if resultado.get("es_valido") and resultado.get("dato_extraido"):
            usuario.telefono = resultado["dato_extraido"]

            self.sheets_manager.agregar_usuario(usuario.to_dict())
            context.user_data["estado"] = self.ESTADOS["ESPERANDO_DIRECCION"]

        await update.message.reply_text(resultado["respuesta_bot"])

    async def _procesar_direccion(self, update, context, mensaje, usuario):
        resultado = self.ai_handler.validar_dato('direccion', mensaje)
        logger.info(f"IA DIRECCIÓN → {resultado}")

        # CRÍTICO: Solo avanzar si HAY dato extraído
        if resultado.get('es_valido') and resultado.get('dato_extraido'):
            usuario.direccion = resultado['dato_extraido']
            self.sheets_manager.agregar_usuario(usuario.to_dict())
            context.user_data['estado'] = self.ESTADOS['ESPERANDO_EMAIL']
            logger.info(f"✅ DIRECCIÓN GUARDADA: {usuario.direccion}")

        await update.message.reply_text(resultado['respuesta_bot'])

    async def _procesar_email(self, update, context, mensaje, usuario):
        resultado = self.ai_handler.validar_dato("email", mensaje)
        logger.info(f"IA EMAIL → {resultado}")

        if resultado.get("es_valido"):
            usuario.email = resultado.get("dato_extraido")
            usuario.datos_completos = True

            self.sheets_manager.agregar_usuario(usuario.to_dict())
            context.user_data["estado"] = self.ESTADOS["COMPLETADO"]

            await update.message.reply_text(
                "✅ ¡Perfecto! Todos tus datos han sido registrados.\n\n"
                "Nuestro equipo se pondrá en contacto contigo pronto.\n"
                "Gracias por confiar en Karma Agencia."
            )
            logger.info(f"Formulario completado por {usuario.telegram_id}")
            return

        await update.message.reply_text(resultado["respuesta_bot"])

    # ------------------------------------------------------------------
    # Ayuda
    # ------------------------------------------------------------------

    async def ayuda(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🤖 *Bot de Karma Agencia*\n\n"
            "/start – Iniciar o reiniciar el registro\n"
            "/ayuda – Mostrar este mensaje\n\n"
            "Solo respóndeme con la información que te voy solicitando 🙂",
            parse_mode="Markdown",
        )

    # ------------------------------------------------------------------
    # Run
    # ------------------------------------------------------------------

    def run(self):
        logger.info("🚀 Iniciando bot de Telegram...")

        application = Application.builder().token(self.token).build()

        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("ayuda", self.ayuda))
        application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.manejar_mensaje)
        )

        application.run_polling()
