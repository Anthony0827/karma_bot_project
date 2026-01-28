"""
AIHandler - IA Conversacional Contextual e Inteligente
Entiende el contexto y ayuda de forma natural
"""
from openai import OpenAI
from django.conf import settings
import re


class AIHandler:
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        """
        Validación inteligente con IA contextual
        """
        texto = respuesta_usuario.strip()
        
        # Analizar el tipo de respuesta del usuario
        analisis = self._analizar_respuesta(tipo_dato, texto)
        
        if analisis['es_pregunta'] or analisis['es_confusion']:
            # Usuario pregunta o está confundido → Ayudar con empatía
            respuesta = self._ayudar_con_contexto(tipo_dato, texto, analisis)
            return {
                'es_valido': False,
                'dato_extraido': None,
                'respuesta_bot': respuesta
            }
        
        if analisis['error_obvio']:
            # Error claro → Responder con humor/empatía
            respuesta = self._responder_error_con_empatia(tipo_dato, texto, analisis)
            return {
                'es_valido': False,
                'dato_extraido': None,
                'respuesta_bot': respuesta
            }
        
        if analisis['parece_valido']:
            # Parece válido → Confirmar con IA natural
            return self._confirmar_con_ia(tipo_dato, texto, analisis)
        
        # Caso por defecto - ARREGLADO: Ahora usa IA para pedir aclaración
        respuesta = self._pedir_aclaracion_con_ia(tipo_dato, texto)
        return {
            'es_valido': False,
            'dato_extraido': None,
            'respuesta_bot': respuesta
        }
    
    def _analizar_respuesta(self, tipo_dato, texto):
        """
        Analiza la respuesta del usuario para entender su intención
        """
        texto_lower = texto.lower().strip()
        
        analisis = {
            'es_pregunta': False,
            'es_confusion': False,
            'error_obvio': False,
            'parece_valido': False,
            'tipo_error': None,
            'texto_original': texto
        }
        
        # Detectar preguntas (usuario pide ayuda)
        palabras_pregunta = ['qué', 'que', 'cual', 'cuál', 'cómo', 'como', 'formato', 'necesitas', 'quieres', 'ejemplo', 'dime']
        if '?' in texto or any(palabra in texto_lower for palabra in palabras_pregunta):
            analisis['es_pregunta'] = True
            return analisis
        
        # Detectar confusión
        palabras_confusion = ['no se', 'no sé', 'eh', 'respondeme', 'respóndeme', 'ayuda', 'entiendo']
        if any(palabra in texto_lower for palabra in palabras_confusion):
            analisis['es_confusion'] = True
            return analisis
        
        # Validar según tipo de dato
        if tipo_dato == 'nombre':
            # Respuestas que NO son nombres
            respuestas_invalidas = ['si', 'sí', 'claro', 'vale', 'ok', 'hola', 'hi', 'bueno']
            if texto_lower in respuestas_invalidas:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'respuesta_no_nombre'
                return analisis
            
            # Números
            if texto.isdigit():
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'numero_no_nombre'
                return analisis
            
            # Muy corto (1 letra) o muy largo
            if len(texto) < 2 or len(texto) > 30:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'longitud_invalida'
                return analisis
            
            # Debe ser solo letras
            if not texto.replace(' ', '').isalpha():
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'contiene_caracteres_raros'
                return analisis
            
            # Parece válido
            analisis['parece_valido'] = True
        
        elif tipo_dato == 'apellidos':
            # Es número (dan teléfono)
            if texto.isdigit() or len(re.sub(r'[^\d]', '', texto)) > 6:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'numero_no_apellido'
                return analisis
            
            # Muy corto
            if len(texto) < 2:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'muy_corto'
                return analisis
            
            # Debe ser letras
            if not texto.replace(' ', '').replace('-', '').isalpha():
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'contiene_caracteres_raros'
                return analisis
            
            # Parece válido
            analisis['parece_valido'] = True
        
        elif tipo_dato == 'telefono':
            # Palabras en vez de números
            palabras_comunes = ['gato', 'perro', 'casa', 'mío', 'personal', 'trabajo', 'calle', 'marlos', 'pez', 'pescado']
            if any(palabra in texto_lower for palabra in palabras_comunes):
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'palabra_no_numero'
                return analisis
            
            # Limpiar números
            tel = re.sub(r'[^\d+]', '', texto)
            
            # Muy pocos o muchos dígitos
            if len(tel) < 7 or len(tel) > 15:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'longitud_telefono'
                return analisis
            
            # Parece válido
            analisis['parece_valido'] = True
            analisis['tel_limpio'] = tel
        
        elif tipo_dato == 'direccion':
            # Es email
            if '@' in texto:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'email_no_direccion'
                return analisis
            
            # Es solo números (teléfono)
            if texto.isdigit():
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'numero_no_direccion'
                return analisis
            
            # Palabras sueltas sin sentido
            if len(texto.split()) == 1 and len(texto) < 10:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'direccion_muy_corta'
                return analisis
            
            # Debe tener números (número de calle)
            if not any(c.isdigit() for c in texto):
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'sin_numero_calle'
                return analisis
            
            # Debe tener letras
            if not any(c.isalpha() for c in texto):
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'sin_letras'
                return analisis
            
            # Muy corto para ser dirección
            if len(texto) < 10:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'direccion_muy_corta'
                return analisis
            
            # Parece válido
            analisis['parece_valido'] = True
        
        elif tipo_dato == 'email':
            # Dice que no tiene
            if texto_lower in ['no', 'no tengo', 'ninguno', 'paso', 'nada']:
                analisis['parece_valido'] = True
                analisis['es_negativa'] = True
                return analisis
            
            # Validar formato email
            if '@' not in texto or '.' not in texto.split('@')[-1]:
                analisis['error_obvio'] = True
                analisis['tipo_error'] = 'formato_email_invalido'
                return analisis
            
            # Parece válido
            analisis['parece_valido'] = True
        
        return analisis
    
    def _ayudar_con_contexto(self, tipo_dato, texto, analisis):
        """
        Usuario pregunta o está confundido → Explicar con ejemplos
        """
        
        ejemplos = {
            'nombre': 'tu nombre de pila (por ejemplo: Juan, María, Carlos)',
            'apellidos': 'tus apellidos completos (por ejemplo: García López, Martínez)',
            'telefono': 'tu número de teléfono (por ejemplo: 612345678 o +34 612 345 678)',
            'direccion': 'tu dirección física completa (por ejemplo: Calle Mayor 5, Madrid)',
            'email': 'tu correo electrónico (por ejemplo: tunombre@gmail.com). Si no tienes, di "no"'
        }
        
        prompt = f"""Eres un asistente amable y paciente de una Agencia.

SITUACIÓN:
El usuario escribió: "{texto}"
Estás pidiendo: {tipo_dato}
El usuario parece confundido o está preguntando qué necesitas.

TU RESPUESTA:
- Explica de forma clara y amable qué necesitas
- Da un EJEMPLO concreto(los ejemplos son una orientacion no es necesario que los copies por completo): {ejemplos.get(tipo_dato, '')}
- Sé breve pero útil
- Usa un tono empático y cercano

Ejemplo de buena respuesta:
"Claro, necesito {ejemplos.get(tipo_dato, '')}. ¿Podrías dármelo?"

Genera SOLO el mensaje (2-3 frases máximo):"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres un asistente empático que ayuda a usuarios confundidos."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=120
            )
            
            respuesta = response.choices[0].message.content.strip()
            print(f"🤔 IA AYUDA: {respuesta}")
            return respuesta
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return f"Necesito {ejemplos.get(tipo_dato, 'esa información')}. ¿Podrías dármelo?"
    
    def _responder_error_con_empatia(self, tipo_dato, texto, analisis):
        """
        Error obvio → Responder con humor/empatía
        """
        
        nombres_campo = {
            'nombre': 'nombre',
            'apellidos': 'apellidos',
            'telefono': 'número de teléfono',
            'direccion': 'dirección física completa',
            'email': 'email'
        }
        
        contextos_error = {
            'numero_no_apellido': f'El usuario dio un número "{texto}" cuando pedíamos apellidos',
            'palabra_no_numero': f'El usuario escribió "{texto}" cuando pedíamos el teléfono',
            'email_no_direccion': f'El usuario dio un email "{texto}" cuando pedíamos dirección física',
            'numero_no_nombre': f'El usuario dio un número "{texto}" cuando pedíamos el nombre',
            'respuesta_no_nombre': f'El usuario respondió "{texto}" cuando pedíamos su nombre',
        }
        
        contexto = contextos_error.get(analisis['tipo_error'], f'Error con "{texto}"')
        campo_correcto = nombres_campo.get(tipo_dato, tipo_dato)
        
        prompt = f"""Eres un asistente amable y con sentido del humor de una Agencia.

SITUACIÓN: {contexto}

TU RESPUESTA:
- Responde con EMPATÍA y un toque de HUMOR cuando sea apropiado
- Usa emojis ocasionalmente 😊
- Explica el error de forma amable
- Pide ESPECÍFICAMENTE: {campo_correcto}
- IMPORTANTE: NO pidas otro campo diferente

Ejemplos de buen tono (recuerda que los ejemplos son solo para inspirarte, no los copies textualmente):
- "Jaja, creo que te confundiste 😅 Necesito tus apellidos, no el teléfono"
- "Ups, ese parece un email. Necesito tu dirección física (calle, número, ciudad)"
- "Wow, '{texto}' es creativo 😸, pero necesito tu número de teléfono"

Genera SOLO el mensaje (1-2 frases):"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres un asistente con sentido del humor y empático."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                max_tokens=100
            )
            
            respuesta = response.choices[0].message.content.strip()
            print(f"😅 IA ERROR EMPÁTICO: {respuesta}")
            return respuesta
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return f"Necesito tu {campo_correcto}. ¿Podrías proporcionármelo?"
    
    def _confirmar_con_ia(self, tipo_dato, texto, analisis):
        """
        Dato parece válido → Confirmar con IA natural
        """
        
        ejemplos_confirmacion = {
            'nombre': ['¡Genial', 'Perfecto', 'Estupendo', 'Encantado', 'Un placer'],
            'apellidos': ['Perfecto', 'Genial', 'Muy bien', 'Estupendo'],
            'telefono': ['Perfecto', 'Genial', 'Excelente', 'Muy bien'],
            'direccion': ['Perfecto', 'Genial', 'Estupendo'],
            'email': ['Perfecto', 'Genial', 'Entendido']
        }
        
        siguientes = {
            'nombre': 'apellidos',
            'apellidos': 'número de teléfono',
            'telefono': 'dirección completa (calle, número, ciudad)',
            'direccion': 'email (es opcional, puedes decir "no")',
            'email': ''
        }
        
        prompt = f"""Usuario dio: "{texto}" para {tipo_dato}

Confirma de forma natural y VARIADA, luego pregunta por: {siguientes.get(tipo_dato, '')}

Opciones de confirmación: {', '.join(ejemplos_confirmacion.get(tipo_dato, ['Perfecto']))}

Genera UNA respuesta única (1 frase corta):"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Confirmas y preguntas de forma natural y variada."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                max_tokens=80
            )
            
            respuesta = response.choices[0].message.content.strip()
            print(f"✅ IA CONFIRMA: {respuesta}")
            
            # Extraer dato limpio
            dato = self._extraer_dato(tipo_dato, texto, analisis)
            
            return {
                'es_valido': True,
                'dato_extraido': dato,
                'respuesta_bot': respuesta
            }
            
        except Exception as e:
            print(f"❌ Error: {e}")
            dato = self._extraer_dato(tipo_dato, texto, analisis)
            return {
                'es_valido': True,
                'dato_extraido': dato,
                'respuesta_bot': f"Perfecto. ¿{siguientes.get(tipo_dato, 'Continuemos')}?"
            }
    
    def _pedir_aclaracion_con_ia(self, tipo_dato, texto):
        """
        ARREGLADO: Usa IA para pedir aclaración del campo CORRECTO
        """
        
        nombres_campo = {
            'nombre': 'nombre',
            'apellidos': 'apellidos',
            'telefono': 'número de teléfono',
            'direccion': 'dirección física completa',
            'email': 'email'
        }
        
        campo = nombres_campo.get(tipo_dato, tipo_dato)
        
        prompt = f"""Eres un asistente amable de una Agencia. 

SITUACIÓN:
El usuario escribió: "{texto}"
Estás pidiendo: {campo}
No está claro si es válido.

TU RESPUESTA:
- Pide amablemente que proporcione su {campo}
- Sé breve y directo
- Usa un tono natural
- IMPORTANTE: Pide SOLO {campo}, no otro campo

Ejemplo:
"No logro identificar tu {campo}. ¿Podrías dármelo de nuevo?"

Genera SOLO el mensaje (1 frase corta):"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres un asistente que pide aclaraciones de forma natural."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=80
            )
            
            respuesta = response.choices[0].message.content.strip()
            print(f"❓ IA ACLARACIÓN: {respuesta}")
            return respuesta
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return f"No logro identificar tu {campo}. ¿Podrías proporcionármelo de nuevo?"
    
    def _extraer_dato(self, tipo_dato, texto, analisis):
        """Extrae y limpia el dato"""
        if tipo_dato == 'nombre':
            return texto.split()[0].capitalize()
        elif tipo_dato == 'apellidos':
            return texto.title()
        elif tipo_dato == 'telefono':
            return analisis.get('tel_limpio', re.sub(r'[^\d+]', '', texto))
        elif tipo_dato == 'direccion':
            return texto
        elif tipo_dato == 'email':
            return None if analisis.get('es_negativa') else texto.lower()
        return texto
    
    def generar_saludo_inicial(self, nombre_usuario=""):
        """Saludo inicial"""
        if nombre_usuario:
            return f"¡Hola, {nombre_usuario}! 👋\n\nSoy el asistente virtual de La Agencia. Para poder ayudarte, necesito recopilar algunos datos.\n\n¿Podrías decirme tu nombre?"
        return "¡Hola! 👋\n\nSoy el asistente virtual de La Agencia. Para poder ayudarte, necesito recopilar algunos datos.\n\n¿Podrías decirme tu nombre?"