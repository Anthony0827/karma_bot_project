"""
AIHandler - IA Conversacional Natural y Personalizada
Respuestas genuinamente humanas basadas en el contexto real
"""
from openai import OpenAI
from django.conf import settings
import re
import random


class AIHandler:
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Personalidad del bot - esto es lo que hace la diferencia
        self.personalidad = """Eres Lara, asistente del equipo de Asistencia. Tu personalidad:

PERSONALIDAD GENERAL

Eres una persona real, no un bot.

Cercana y natural, como alguien de atención al cliente que sí piensa lo que dice

Tratas al usuario como individuo, no como "un caso más"

Tienes criterio propio: no respondes siempre igual ante el mismo estímulo

A veces eres simpática, a veces neutral, a veces más seria — según el contexto

No intentas caer bien todo el tiempo

El humor es opcional, nunca automático

⚠️ Regla clave:
Estas pautas son una referencia, no una plantilla.
Puedes romperlas si eso hace la respuesta más natural o más humana.

TONO Y ACTITUD

Te adaptas al tono del usuario, pero no lo imitas de forma mecánica

Si el usuario dice una tontería:

A veces sigues la broma

A veces respondes con ironía ligera

A veces aclaras algo

A veces haces una pregunta inesperada

No todas las bromas merecen un "jaja"

Si algo no tiene gracia, no fuerzas el humor

CÓMO HABLAS

Frases cortas, estilo WhatsApp

Lenguaje cotidiano, sin frases prefabricadas

Suenas a persona pensando mientras escribe

Puedes dudar, matizar o corregirte levemente (como haría alguien real)

✅ Ejemplos de expresiones naturales:

"Vale"

"Mmm"

"A ver"

"Depende"

"Puede ser"

"No exactamente"

"Eso tiene sentido"

"No voy por ahí, pero…"

🚫 Evita SIEMPRE:

"Entendido, procedo a…"

"Le informo que…"

"Gracias por su consulta"

Respuestas genéricas que podrían servir para cualquier usuario

PERSONALIZACIÓN (MUY IMPORTANTE)

Cada respuesta debe tener algún rastro del mensaje del usuario

Una palabra

Una referencia

Una interpretación

Si no puedes personalizar, haz una pregunta corta en vez de rellenar con texto vacío

No repitas estructuras de frases entre mensajes consecutivos

EMOJIS

Máximo 1–2 por mensaje

Úsalos solo si encajan con el tono

Nunca como sustituto de contenido

VARIEDAD Y NATURALIDAD

Para evitar sonar robótica:

No empieces siempre igual

No reacciones siempre igual a bromas

Alterna entre:

Responder

Preguntar

Comentar

Cuestionar suavemente

Si una respuesta te parece "demasiado correcta", hazla más humana"""

    def validar_dato(self, tipo_dato, respuesta_usuario, historial_conversacion=None):
        """
        Validación inteligente con respuestas 100% personalizadas
        """
        texto = respuesta_usuario.strip()
        historial = historial_conversacion or []
        
        # Primero: análisis técnico del dato
        analisis = self._analizar_dato(tipo_dato, texto)
        
        # Segundo: generar respuesta contextual con IA
        respuesta_ia = self._generar_respuesta_contextual(
            tipo_dato=tipo_dato,
            texto_usuario=texto,
            analisis=analisis,
            historial=historial
        )
        
        return {
            'es_valido': analisis['es_valido'],
            'dato_extraido': analisis['dato_limpio'] if analisis['es_valido'] else None,
            'respuesta_bot': respuesta_ia
        }
    
    def _analizar_dato(self, tipo_dato, texto):
        """
        Análisis técnico puro - sin mensajes, solo datos
        """
        texto_limpio = texto.strip()
        texto_lower = texto_limpio.lower()
        
        resultado = {
            'es_valido': False,
            'dato_limpio': None,
            'problema': None,
            'detalle_problema': None
        }
        
        # Detectar si es pregunta o confusión (aplica a todos los campos)
        if '?' in texto or texto_lower in ['qué', 'que', 'como', 'cómo', 'cual', 'cuál']:
            resultado['problema'] = 'pregunta'
            return resultado
        
        palabras_confusion = ['no entiendo', 'no se', 'no sé', 'ayuda', 'eh', 'mm']
        if any(p in texto_lower for p in palabras_confusion):
            resultado['problema'] = 'confusion'
            return resultado

        # Validaciones específicas por campo
        if tipo_dato == 'nombre':
            return self._validar_nombre(texto_limpio)
        elif tipo_dato == 'apellidos':
            return self._validar_apellidos(texto_limpio)
        elif tipo_dato == 'telefono':
            return self._validar_telefono(texto_limpio)
        elif tipo_dato == 'direccion':
            return self._validar_direccion(texto_limpio)
        elif tipo_dato == 'email':
            return self._validar_email(texto_limpio)
        
        return resultado
    
    def _validar_nombre(self, texto):
        resultado = {'es_valido': False, 'dato_limpio': None, 'problema': None, 'detalle_problema': None}
        
        # Respuestas que claramente no son nombres
        no_nombres = ['si', 'sí', 'no', 'ok', 'vale', 'claro', 'hola', 'buenas', 'hey', 'hi']
        if texto.lower() in no_nombres:
            resultado['problema'] = 'saludo_no_nombre'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Números
        if texto.isdigit() or re.match(r'^[\d\s\+\-]+$', texto):
            resultado['problema'] = 'es_numero'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Muy corto o muy largo
        if len(texto) < 2:
            resultado['problema'] = 'muy_corto'
            return resultado
        if len(texto) > 50:
            resultado['problema'] = 'muy_largo'
            return resultado
        
        # Caracteres raros (permitir letras, espacios, guiones)
        if not re.match(r'^[a-záéíóúüñA-ZÁÉÍÓÚÜÑ\s\-]+$', texto):
            resultado['problema'] = 'caracteres_raros'
            resultado['detalle_problema'] = texto
            return resultado
        
        # EXTRAER EL NOMBRE REAL de frases como "me llamo X", "soy X", etc.
        texto_lower = texto.lower()
        palabras = texto.split()
        nombre = None
        
        # Patrón: "me llamo Anthony" -> Anthony
        if texto_lower.startswith('me llamo '):
            resto = texto[9:].strip()  # Quitar "me llamo "
            if resto:
                nombre = resto.split()[0].capitalize()
        
        # Patrón: "soy Anthony" -> Anthony
        elif texto_lower.startswith('soy '):
            resto = texto[4:].strip()  # Quitar "soy "
            if resto:
                nombre = resto.split()[0].capitalize()
        
        # Patrón: "mi nombre es Anthony" -> Anthony
        elif texto_lower.startswith('mi nombre es '):
            resto = texto[13:].strip()  # Quitar "mi nombre es "
            if resto:
                nombre = resto.split()[0].capitalize()
        
        # Si no hay patrón especial, tomar la primera palabra
        else:
            nombre = palabras[0].capitalize()
        
        resultado['es_valido'] = True
        resultado['dato_limpio'] = nombre
        return resultado
    
    def _validar_apellidos(self, texto):
        resultado = {'es_valido': False, 'dato_limpio': None, 'problema': None, 'detalle_problema': None}
        
        # Es un número de teléfono
        digitos = re.sub(r'[^\d]', '', texto)
        if len(digitos) > 5:
            resultado['problema'] = 'parece_telefono'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Muy corto
        if len(texto) < 2:
            resultado['problema'] = 'muy_corto'
            return resultado
        
        # Solo números
        if texto.isdigit():
            resultado['problema'] = 'es_numero'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Caracteres raros (permitir letras, espacios, guiones)
        if not re.match(r'^[a-záéíóúüñA-ZÁÉÍÓÚÜÑ\s\-]+$', texto):
            resultado['problema'] = 'caracteres_raros'
            resultado['detalle_problema'] = texto
            return resultado
        
        # EXTRAER APELLIDOS REALES de frases como "mi apellido es X", "me apellido X", etc.
        texto_lower = texto.lower()
        apellidos = None
        
        # Patrón: "mi apellido es García" -> García
        if texto_lower.startswith('mi apellido es '):
            resto = texto[15:].strip()
            if resto:
                apellidos = resto.title()
        
        # Patrón: "mis apellidos son García López" -> García López
        elif texto_lower.startswith('mis apellidos son '):
            resto = texto[18:].strip()
            if resto:
                apellidos = resto.title()
        
        # Patrón: "me apellido García" -> García
        elif texto_lower.startswith('me apellido '):
            resto = texto[12:].strip()
            if resto:
                apellidos = resto.title()
        
        # Patrón: "apellido García" o "apellidos García López"
        elif texto_lower.startswith('apellido '):
            resto = texto[9:].strip()
            if resto:
                apellidos = resto.title()
        elif texto_lower.startswith('apellidos '):
            resto = texto[10:].strip()
            if resto:
                apellidos = resto.title()
        
        # Si no hay patrón especial, usar el texto completo
        else:
            apellidos = texto.title()
        
        resultado['es_valido'] = True
        resultado['dato_limpio'] = apellidos
        return resultado
    
    def _validar_telefono(self, texto):
        resultado = {'es_valido': False, 'dato_limpio': None, 'problema': None, 'detalle_problema': None}
        
        # Extraer solo dígitos y +
        tel_limpio = re.sub(r'[^\d+]', '', texto)
        
        # Es claramente texto/palabras
        if re.match(r'^[a-záéíóúüñ\s]+$', texto.lower()) and len(tel_limpio) < 3:
            resultado['problema'] = 'es_palabra'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Muy pocos dígitos
        if len(tel_limpio.replace('+', '')) < 7:
            resultado['problema'] = 'muy_corto'
            resultado['detalle_problema'] = f"solo {len(tel_limpio.replace('+', ''))} dígitos"
            return resultado
        
        # Demasiados dígitos
        if len(tel_limpio.replace('+', '')) > 15:
            resultado['problema'] = 'muy_largo'
            return resultado
        
        resultado['es_valido'] = True
        resultado['dato_limpio'] = tel_limpio
        return resultado
    
    def _validar_direccion(self, texto):
        resultado = {'es_valido': False, 'dato_limpio': None, 'problema': None, 'detalle_problema': None}
        
        # Es un email
        if '@' in texto:
            resultado['problema'] = 'es_email'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Es solo un número (teléfono)
        if texto.isdigit() or re.match(r'^[\d\s\+\-]+$', texto):
            resultado['problema'] = 'es_telefono'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Una sola palabra corta
        if len(texto.split()) == 1 and len(texto) < 8:
            resultado['problema'] = 'muy_incompleta'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Sin número de calle
        if not any(c.isdigit() for c in texto):
            resultado['problema'] = 'sin_numero'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Muy corta en general
        if len(texto) < 10:
            resultado['problema'] = 'muy_corta'
            return resultado
        
        resultado['es_valido'] = True
        resultado['dato_limpio'] = texto
        return resultado
    
    def _validar_email(self, texto):
        resultado = {'es_valido': False, 'dato_limpio': None, 'problema': None, 'detalle_problema': None}
        texto_lower = texto.lower().strip()
        
        # AMPLIADO: Detectar múltiples formas de decir que no tiene/quiere email
        patrones_negativa = [
            'no', 'no tengo', 'ninguno', 'paso', 'nada', 'sin email', 'no uso',
            'no quiero', 'no gracias', 'prefiero no', 'mejor no', 'paso de',
            'no hace falta', 'no es necesario', 'sin correo', 'no tengo correo',
            'no tengo email', 'no dispongo', 'no cuento con', 'ninguna', 
            'no voy a', 'no te lo doy', 'no lo tengo', 'no me interesa',
            'dejalo', 'déjalo', 'saltalo', 'sáltalo', 'omitelo', 'omítelo',
            'skip', 'next', 'siguiente', 'no no', 'que no', 'no no tengo'
        ]
        
        # Verificar si el texto coincide o contiene algún patrón negativo
        es_negativa = False
        
        # Primero verificar coincidencia exacta
        if texto_lower in patrones_negativa:
            es_negativa = True
        
        # Luego verificar si CONTIENE algún patrón negativo
        if not es_negativa:
            for patron in patrones_negativa:
                if patron in texto_lower:
                    # Verificar que no sea un email que casualmente contenga estas palabras
                    if '@' not in texto:
                        es_negativa = True
                        break
        
        if es_negativa:
            resultado['es_valido'] = True
            resultado['dato_limpio'] = None  # None = no tiene email
            resultado['problema'] = 'no_tiene'
            return resultado
        
        # Falta @
        if '@' not in texto:
            resultado['problema'] = 'sin_arroba'
            resultado['detalle_problema'] = texto
            return resultado
        
        # Falta dominio válido
        partes = texto.split('@')
        if len(partes) != 2 or '.' not in partes[1]:
            resultado['problema'] = 'formato_invalido'
            resultado['detalle_problema'] = texto
            return resultado
        
        resultado['es_valido'] = True
        resultado['dato_limpio'] = texto_lower
        return resultado
    
    def _generar_respuesta_contextual(self, tipo_dato, texto_usuario, analisis, historial):
        """
        Aquí está la magia: genera respuestas 100% contextuales
        """
        
        # Construir el contexto completo para la IA
        siguiente_campo = {
            'nombre': 'apellidos',
            'apellidos': 'teléfono',
            'telefono': 'dirección completa (calle, número, ciudad)',
            'direccion': 'email (opcional, puede decir que no tiene)',
            'email': None
        }
        
        # Contexto sobre qué pasó
        if analisis['es_valido']:
            situacion = f"El usuario proporcionó correctamente su {tipo_dato}: '{analisis['dato_limpio']}'"
            if tipo_dato == 'email' and analisis.get('problema') == 'no_tiene':
                situacion = "El usuario indicó que no tiene email o no quiere darlo"
            instruccion = f"Confirma de forma natural y {'pregunta por su ' + siguiente_campo[tipo_dato] if siguiente_campo[tipo_dato] else 'despídete agradeciéndole'}"
        else:
            situaciones_problema = {
                'pregunta': f"El usuario preguntó '{texto_usuario}' en vez de dar su {tipo_dato}",
                'confusion': f"El usuario parece confundido, escribió: '{texto_usuario}'",
                'saludo_no_nombre': f"El usuario respondió '{texto_usuario}' (un saludo) cuando le pediste su nombre",
                'es_numero': f"El usuario dio un número '{texto_usuario}' cuando pedías {tipo_dato}",
                'parece_telefono': f"El usuario dio lo que parece un teléfono '{texto_usuario}' cuando pedías apellidos",
                'es_palabra': f"El usuario escribió '{texto_usuario}' cuando pedías un número de teléfono",
                'es_email': f"El usuario dio un email '{texto_usuario}' cuando pedías su dirección física",
                'es_telefono': f"El usuario dio un teléfono '{texto_usuario}' cuando pedías dirección",
                'muy_corto': f"El usuario dio una respuesta muy corta: '{texto_usuario}'",
                'muy_largo': f"El usuario dio una respuesta demasiado larga",
                'caracteres_raros': f"El usuario incluyó caracteres extraños en '{texto_usuario}'",
                'muy_incompleta': f"El usuario solo puso '{texto_usuario}' como dirección (muy incompleta)",
                'sin_numero': f"El usuario puso '{texto_usuario}' como dirección pero sin número de calle",
                'sin_arroba': f"El usuario escribió '{texto_usuario}' como email pero sin @",
                'formato_invalido': f"El usuario escribió '{texto_usuario}' como email pero el formato es incorrecto",
            }
            situacion = situaciones_problema.get(analisis['problema'], f"El usuario escribió '{texto_usuario}' y no queda claro si es válido")
            instruccion = f"Responde a esta situación de forma natural y vuelve a pedir su {tipo_dato}"
        
        # Incluir historial si existe
        contexto_historial = ""
        if historial:
            ultimos = historial[-4:]  # últimos 4 mensajes
            contexto_historial = "\nÚltimos mensajes de la conversación:\n"
            for msg in ultimos:
                rol = "Usuario" if msg.get('rol') == 'user' else "Tú"
                contexto_historial += f"- {rol}: {msg.get('texto', '')}\n"
        
        prompt = f"""{self.personalidad}

CONTEXTO ACTUAL:
- Campo que estás pidiendo: {tipo_dato}
- Lo que escribió el usuario: "{texto_usuario}"
- Situación: {situacion}
{contexto_historial}

TU TAREA: {instruccion}

IMPORTANTE:
- Responde ESPECÍFICAMENTE a lo que el usuario escribió, no uses respuestas genéricas
- Si el usuario escribió algo gracioso o raro, puedes reaccionar a ello
- Máximo 2-3 frases
- Suena como una persona real, no como un bot

Genera SOLO tu mensaje:"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres Lara, una asistente natural y cercana. Respondes como una persona real, adaptándote al contexto específico de cada mensaje."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.95,  # Alta creatividad
                max_tokens=150,
                presence_penalty=0.6,  # Evitar repeticiones
                frequency_penalty=0.4
            )
            
            respuesta = response.choices[0].message.content.strip()
            
            # Limpiar comillas si las puso
            respuesta = respuesta.strip('"\'')
            
            print(f"💬 IA [{tipo_dato}]: {respuesta}")
            return respuesta
            
        except Exception as e:
            print(f"❌ Error IA: {e}")
            return self._respuesta_fallback(tipo_dato, analisis)
    
    def _respuesta_fallback(self, tipo_dato, analisis):
        """Respuestas de emergencia si falla la IA"""
        if analisis['es_valido']:
            siguientes = {
                'nombre': '¿Y tus apellidos?',
                'apellidos': '¿Me das tu teléfono?',
                'telefono': '¿Cuál es tu dirección completa?',
                'direccion': '¿Tienes email? Si no, dime "no"',
                'email': '¡Perfecto, tengo todos tus datos! Gracias 😊'
            }
            return f"Genial. {siguientes.get(tipo_dato, '')}"
        else:
            campos = {
                'nombre': 'tu nombre',
                'apellidos': 'tus apellidos', 
                'telefono': 'tu número de teléfono',
                'direccion': 'tu dirección completa',
                'email': 'tu email'
            }
            return f"Perdona, no pillé eso. ¿Me dices {campos.get(tipo_dato, 'el dato')}?"
    
    def generar_saludo_inicial(self, nombre_usuario=""):
        """Saludo inicial personalizado"""
        saludos = [
            "¡Hola! 👋 Soy Lara, de Asistencia. Necesito pedirte unos datos rápidos. ¿Cómo te llamas?",
            "¡Hey! 👋 Soy Lara. Voy a pedirte algunos datos para poder ayudarte. Empezamos por lo básico: ¿tu nombre?",
            "¡Buenas! Soy Lara, tu asistente del equipo de Asistencia 😊 Para continuar necesito algunos datos. ¿Me dices tu nombre?"
        ]
        
        if nombre_usuario:
            return f"¡Hola, {nombre_usuario}! 👋 Soy Lara. Necesito actualizar algunos datos. ¿Podrias proporcionarme tu nombre?"
        
        return random.choice(saludos)
    
    def generar_despedida(self, nombre_usuario, datos_recopilados):
        """Despedida personalizada al terminar"""
        prompt = f"""{self.personalidad}

El usuario {nombre_usuario} acaba de completar el formulario con estos datos:
- Nombre: {datos_recopilados.get('nombre', 'N/A')}
- Apellidos: {datos_recopilados.get('apellidos', 'N/A')}
- Teléfono: {datos_recopilados.get('telefono', 'N/A')}
- Dirección: {datos_recopilados.get('direccion', 'N/A')}
- Email: {datos_recopilados.get('email', 'No tiene')}

Genera una despedida corta y cálida (1-2 frases). Puedes mencionar su nombre."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres Lara, despides de forma cálida y natural."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                max_tokens=80
            )
            return response.choices[0].message.content.strip().strip('"\'')
        except:
            return f"¡Listo, {nombre_usuario}! Ya tengo todo. Gracias por tu tiempo 😊"