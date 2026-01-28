# 🤖 Bot de Telegram con IA Conversacional

Sistema de captación de datos mediante bot de Telegram con inteligencia artificial integrada (GPT-4o-mini). Los datos se almacenan automáticamente en Google Sheets y pueden gestionarse desde un dashboard web moderno.

---

## 🎯 Características

- ✅ **Bot conversacional con IA** - Validación inteligente de datos usando OpenAI
- ✅ **Captura natural de datos** - El bot conversa de forma humana, no usa menús predefinidos
- ✅ **Almacenamiento en Google Sheets** - Datos sincronizados en tiempo real
- ✅ **Dashboard web completo** - Visualización, edición y eliminación de usuarios
- ✅ **Sin base de datos SQL** - Todo se guarda directamente en Google Sheets
- ✅ **Validación contextual** - La IA detecta errores y ayuda al usuario con ejemplos
- ✅ **Respuestas únicas** - Cada interacción es diferente, nunca respuestas robóticas

---

## 📋 Requisitos Previos

- Python 3.9+
- Cuenta de Telegram
- Cuenta de Google (para Google Sheets API)
- Cuenta de OpenAI (para GPT-4o-mini)

---

## 🚀 Instalación

### 1. Clonar o descargar el proyecto

```bash
git clone <tu-repositorio>
cd karma_bot_project
```

### 2. Crear entorno virtual

```bash
python -m venv venv
```

**Activar el entorno:**

- **Windows:**
  ```bash
  venv\Scripts\activate
  ```

- **Mac/Linux:**
  ```bash
  source venv/bin/activate
  ```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuración

### 1. Crear bot de Telegram

1. Habla con [@BotFather](https://t.me/BotFather) en Telegram
2. Envía `/newbot` y sigue las instrucciones
3. Guarda el **Token** que te da

### 2. Configurar Google Sheets API

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto
3. Habilita **Google Sheets API**
4. Crea credenciales de **Service Account**:
   - APIs & Services → Credentials
   - Create Credentials → Service Account
   - Descarga el archivo JSON
5. Renombra el archivo descargado a `credentials.json` y colócalo en la raíz del proyecto

### 3. Crear Google Sheet

1. Crea una nueva hoja en [Google Sheets](https://sheets.google.com)
2. Copia el **ID** de la URL:
   ```
   https://docs.google.com/spreadsheets/d/TU_ID_AQUI/edit
   ```
3. **Compartir la hoja** con el email del service account (está en `credentials.json` como `client_email`)
4. Dale permisos de **Editor**

### 4. Obtener API Key de OpenAI

1. Ve a [OpenAI Platform](https://platform.openai.com/)
2. Crea una nueva API Key
3. Añade saldo a tu cuenta (mínimo $5)

### 5. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
# Telegram
TELEGRAM_BOT_TOKEN=tu_token_de_telegram

# OpenAI
OPENAI_API_KEY=tu_api_key_de_openai

# Google Sheets
GOOGLE_SHEET_ID=tu_id_de_google_sheet
GOOGLE_SHEET_URL=https://docs.google.com/spreadsheets/d/TU_ID_AQUI/edit
GOOGLE_CREDENTIALS_FILE=credentials.json

# Django
SECRET_KEY=django-insecure-tu-clave-secreta-aqui
DEBUG=True
```

---

## 🎮 Uso

### 1. Inicializar base de datos de Django

```bash
python manage.py migrate
```

### 2. Iniciar el servidor web (Dashboard)

```bash
python manage.py runserver
```

El dashboard estará disponible en: **http://localhost:8000/**

### 3. Iniciar el bot de Telegram

**En otra terminal** (con el entorno virtual activado):

```bash
python manage.py run_bot
```

### 4. Interactuar con el bot

1. Busca tu bot en Telegram
2. Envía `/start`
3. El bot te pedirá los siguientes datos de forma conversacional:
   - Nombre
   - Apellidos
   - Teléfono
   - Dirección
   - Email (opcional)

---

## 📊 Dashboard Web

### Características del Dashboard

- **Estadísticas en tiempo real**: Total de usuarios, completos y pendientes
- **Búsqueda avanzada**: Busca por nombre, teléfono, email, etc.
- **Filtros**: Filtra por estado (completos/pendientes)
- **Edición**: Edita cualquier campo del usuario
- **Eliminación**: Elimina usuarios (sin recargar página)
- **Checkbox de estado**: Marca manualmente usuarios como completos/pendientes
- **Ordenación**: Haz clic en las columnas para ordenar
- **Acceso directo a Google Sheets**: Botón para abrir la hoja directamente

### Acceder al Dashboard

```
http://localhost:8000/
```

---

## 🧠 Cómo Funciona la IA

### Validación Inteligente

El bot usa GPT-4o-mini para:

1. **Detectar errores comunes**:
   - Usuario escribe "gato" cuando pide teléfono → Bot responde con humor
   - Usuario escribe "???" cuando pide nombre → Bot pide amablemente el nombre

2. **Ayudar con contexto**:
   - Usuario pregunta "¿qué formato?" → Bot da ejemplos concretos

3. **Validar datos**:
   - Nombres: Solo letras, no números ni símbolos
   - Teléfonos: 7-15 dígitos, limpia automáticamente espacios
   - Direcciones: Debe tener calle + número + ciudad
   - Email: Formato válido, acepta "no" si no tiene

4. **Responder de forma única**:
   - Cada confirmación es diferente: "Genial", "Perfecto", "Estupendo", etc.
   - Nunca usa las mismas palabras dos veces seguidas

---

## 📁 Estructura del Proyecto

```
karma_bot_project/
├── manage.py
├── requirements.txt
├── .env                          # Configuración (NO subir a Git)
├── .gitignore
├── credentials.json              # Credenciales Google (NO subir a Git)
│
├── karma_bot/                    # Configuración Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── bot_app/                      # Aplicación principal
    ├── models.py                 # Modelo de datos (clase Python)
    ├── views.py                  # Vistas del dashboard
    ├── urls.py                   # URLs del dashboard
    ├── bot.py                    # Lógica del bot de Telegram
    ├── ai_handler.py             # Integración con OpenAI
    ├── sheets_manager.py         # Gestor de Google Sheets
    │
    ├── templates/bot_app/
    │   └── dashboard.html        # Dashboard web
    │
    └── management/commands/
        └── run_bot.py            # Comando para iniciar el bot
```

---

## 🔧 Solución de Problemas

### El bot no responde

- Verifica que `TELEGRAM_BOT_TOKEN` en `.env` sea correcto
- Asegúrate de que el bot esté corriendo (`python manage.py run_bot`)
- Revisa la terminal por errores

### Error de Google Sheets

- Verifica que `credentials.json` esté en la raíz del proyecto
- Asegúrate de haber compartido la hoja con el service account
- Verifica que `GOOGLE_SHEET_ID` en `.env` sea correcto

### Error de OpenAI

- Verifica que `OPENAI_API_KEY` en `.env` sea correcta
- Asegúrate de tener saldo en tu cuenta de OpenAI
- El modelo usado es `gpt-4o-mini` (verifica que esté disponible)

### El dashboard no muestra datos

- Verifica que el servidor esté corriendo (`python manage.py runserver`)
- Abre la consola del navegador (F12) para ver errores
- Verifica que haya datos en Google Sheets

---

## 💰 Costos Estimados

### OpenAI (GPT-4o-mini)

- **Input**: ~$0.15 por 1M tokens
- **Output**: ~$0.60 por 1M tokens
- **Por conversación**: ~$0.002 (medio centavo)
- **1000 conversaciones**: ~$2 USD

### Telegram

- ✅ **GRATIS**

### Google Sheets

- ✅ **GRATIS** (hasta 500 requests/100 segundos)

---



## 📝 Variables de Entorno

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | Token del bot de Telegram | `123456:ABC-DEF...` |
| `OPENAI_API_KEY` | API Key de OpenAI | `sk-proj-...` |
| `GOOGLE_SHEET_ID` | ID de la hoja de Google Sheets | `1_vQ1m3w1x3qxBv...` |
| `GOOGLE_SHEET_URL` | URL completa de la hoja | `https://docs.google.com/...` |
| `GOOGLE_CREDENTIALS_FILE` | Nombre del archivo de credenciales | `credentials.json` |
| `SECRET_KEY` | Clave secreta de Django | `django-insecure-...` |
| `DEBUG` | Modo debug de Django | `True` / `False` |

---

## 🚀 Despliegue en Producción

### Preparación

1. Cambia `DEBUG=False` en `.env`
2. Genera una nueva `SECRET_KEY` segura
3. Configura un servidor web (Nginx + Gunicorn)
4. Usa un servicio de supervisión para el bot (systemd, supervisor, etc.)

### Recomendaciones

- Usa un servidor VPS (DigitalOcean, AWS, Heroku)
- Configura HTTPS para el dashboard
- Usa variables de entorno del sistema en vez de `.env`
- Implementa logs y monitoreo

---

## 📖 Comandos Útiles

```bash
# Iniciar dashboard
python manage.py runserver

# Iniciar bot
python manage.py run_bot

# Migraciones Django
python manage.py migrate

# Ver logs del bot (si usas systemd)
journalctl -u telegram-bot -f
```

---

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Añade nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

---

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

---

## 👨‍💻 Autor

Desarrollado como proyecto de práctica para demostrar integración de:
- Telegram Bot API
- OpenAI GPT-4o-mini
- Google Sheets API
- Django Framework

---

## 🙏 Agradecimientos

- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - Librería de Telegram
- [OpenAI](https://openai.com/) - API de inteligencia artificial
- [gspread](https://github.com/burnash/gspread) - Cliente de Google Sheets para Python
- [Django](https://www.djangoproject.com/) - Framework web

---



---

