"""
AIHandler - Sistema de IA Conversacional Inteligente
Validación robusta + Respuestas 100% naturales de IA
"""
from openai import OpenAI
from django.conf import settings
import re


class AIHandler:
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        """
        Sistema de validación inteligente con IA conversacional
        """
        texto = respuesta_usuario.strip()
        
        # PASO 1: Pre-validación rápida (detectar errores obvios)
        pre_check = self._pre_validar(tipo_dato, texto)
        
        if pre_check['error_obvio']:
            # Error claro, responder con IA de forma empática
            respuesta = self._generar_respuesta_ia_error(tipo_dato, texto, pre_check['razon'])
            return {
                'es_valido': False,
                'dato_extraido': None,
                'respuesta_bot': respuesta
            }
        
        # PASO 2: Conversar con IA para respuesta natural
        resultado = self._conversar_con_ia(tipo_dato, texto, pre_check)
        
        return resultado
    
    def _pre_validar(self, tipo_dato, texto):
        """
        Pre-validación para detectar errores OBVIOS antes de llamar a IA
        """
        
        texto_lower = texto.lower().strip()
        
        if tipo_dato == 'nombre':
            # Lista de palabras que NO son nombres
            palabras_invalidas = [
                'que', 'qué', '??', '???', 'hola', 'hi', 'hello',
                'quien', 'quién', 'como', 'cómo', 'necesitas',
                'quieres', 'bueno', 'vale', 'ok', 'si', 'sí',
                'no', 'por', 'favor'
            ]
            
            # Si contiene estas palabras → NO es nombre
            if any(palabra in texto_lower for palabra in palabras_invalidas):
                return {'error_obvio': True, 'razon': 'no_es_nombre'}
            
            # Detectar preguntas (contiene ?)
            if '?' in texto:
                return {'error_obvio': True, 'razon': 'es_pregunta'}
            
            # Muy corto o muy largo
            if len(texto) < 2 or len(texto) > 30:
                return {'error_obvio': True, 'razon': 'longitud_invalida'}
            
            # Es número
            if texto.isdigit():
                return {'error_obvio': True, 'razon': 'es_numero'}
            
            # Parece válido SI:
            # - Solo letras (y espacios)
            # - No tiene palabras inválidas
            # - No es pregunta
            if texto.replace(' ', '').isalpha():
                return {'error_obvio': False, 'parece_valido': True}
        
        elif tipo_dato == 'apellidos':
            # CRÍTICO: Detectar si es un número (teléfono)
            if texto.isdigit() or len(re.sub(r'[^\d]', '', texto)) > 6:
                return {'error_obvio': True, 'razon': 'es_numero_no_apellido'}
            
            # Muy corto
            if len(texto) < 2:
                return {'error_obvio': True, 'razon': 'muy_corto'}
            
            # Parece válido
            if texto.replace(' ', '').replace('-', '').isalpha():
                return {'error_obvio': False, 'parece_valido': True}
        
        elif tipo_dato == 'telefono':
            # NO acepta frases
            if any(palabra in texto_lower for palabra in ['mio', 'mío', 'personal', 'casa', 'trabajo', 'el ', 'de ']):
                return {'error_obvio': True, 'razon': 'es_frase'}
            
            # Limpiar y validar
            tel = re.sub(r'[^\d+]', '', texto)
            if len(tel) < 7 or len(tel) > 15:
                return {'error_obvio': True, 'razon': 'longitud_invalida'}
            
            return {'error_obvio': False, 'parece_valido': True, 'tel_limpio': tel}
        
        elif tipo_dato == 'direccion':
            # NO acepta emails
            if '@' in texto:
                return {'error_obvio': True, 'razon': 'es_email_no_direccion'}
            
            # Muy corto
            if len(texto) < 10:
                return {'error_obvio': True, 'razon': 'muy_corto'}
            
            # Sin números (calle debe tener número)
            if not any(c.isdigit() for c in texto):
                return {'error_obvio': True, 'razon': 'sin_numero'}
            
            return {'error_obvio': False, 'parece_valido': True}
        
        elif tipo_dato == 'email':
            # Acepta "no"
            if texto_lower in ['no', 'no tengo', 'ninguno', 'paso', 'nada']:
                return {'error_obvio': False, 'es_negativa': True}
            
            # Valida formato
            if '@' not in texto or '.' not in texto.split('@')[-1]:
                return {'error_obvio': True, 'razon': 'formato_invalido'}
            
            return {'error_obvio': False, 'parece_valido': True}
        
        return {'error_obvio': False}
    
    def _generar_respuesta_ia_error(self, tipo_dato, texto, razon):
        """
        Genera respuesta empática de IA cuando hay error obvio
        """
        
        contextos_error = {
            'apellidos': {
                'es_numero_no_apellido': f'El usuario escribió un número "{texto}" cuando pedimos apellidos',
            },
            'telefono': {
                'es_frase': f'El usuario escribió una frase "{texto}" en lugar del número',
            },
            'direccion': {
                'es_email_no_direccion': f'El usuario dio un email "{texto}" en lugar de dirección física',
            }
        }
        
        contexto = contextos_error.get(tipo_dato, {}).get(razon, f'El usuario dio "{texto}" pero no es válido')
        
        prompt = f"""Eres un asistente amable de Karma Agencia.

SITUACIÓN: {contexto}

Responde de forma empática y natural:
- Explica brevemente el error
- Pide amablemente que proporcione el {tipo_dato} correcto
- Sé breve y amable
- VARÍA el mensaje cada vez

Ejemplo para apellidos con número:
"Parece que me diste un número. Necesito tus apellidos (tu nombre de familia). ¿Cuáles son?"

Genera SOLO el mensaje (1-2 frases cortas):"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres un asistente conversacional natural y empático."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.9,
                max_tokens=100
            )
            
            respuesta = response.choices[0].message.content.strip()
            print(f"✅ IA ERROR: {respuesta}")
            return respuesta
            
        except Exception as e:
            print(f"❌ Error IA: {e}")
            return f"Necesito tu {tipo_dato}. ¿Podrías proporcionármelo?"
    
    def _conversar_con_ia(self, tipo_dato, texto_usuario, pre_check):
        """
        Conversación natural con IA para casos válidos
        """
        
        prompt = self._construir_prompt_conversacional(tipo_dato, texto_usuario, pre_check)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": """Eres un asistente profesional de Karma Agencia.
                        
Respondes de forma:
- Natural y conversacional
- Única (NUNCA repites las mismas frases)
- Breve pero amable
- Variada (Genial/Perfecto/Estupendo/Gracias/Vale/Muy bien)

SOLO generas el mensaje, NO JSON."""
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.9,
                max_tokens=120
            )
            
            respuesta_ia = response.choices[0].message.content.strip()
            print(f"✅ IA VÁLIDO: {respuesta_ia}")
            
            # Extraer dato limpio
            dato = self._extraer_dato(tipo_dato, texto_usuario, pre_check)
            
            return {
                'es_valido': True,
                'dato_extraido': dato,
                'respuesta_bot': respuesta_ia
            }
            
        except Exception as e:
            print(f"❌ Error IA: {e}")
            
            # Fallback simple
            dato = self._extraer_dato(tipo_dato, texto_usuario, pre_check)
            return {
                'es_valido': True,
                'dato_extraido': dato,
                'respuesta_bot': self._respuesta_simple(tipo_dato)
            }
    
    def _construir_prompt_conversacional(self, tipo_dato, texto, pre_check):
        """
        Prompt conversacional para validaciones exitosas
        """
        
        contextos = {
            'nombre': f"""El usuario dio su nombre: "{texto}"
            
Es válido. Confirma de forma natural y variada, luego pregunta por los apellidos.

Ejemplos de variedad:
- "¡Genial, {texto.split()[0].capitalize()}! ¿Tus apellidos?"
- "Perfecto. ¿Me dices tus apellidos?"
- "Estupendo 😊 ¿Cuáles son tus apellidos?"

Genera UNA respuesta única y natural:""",

            'apellidos': f"""El usuario dio sus apellidos: "{texto}"
            
Son válidos. Confirma y pregunta por el teléfono.

Ejemplos:
- "Perfecto. ¿Tu número de teléfono?"
- "Genial. ¿Me das tu teléfono?"
- "Estupendo. ¿Cuál es tu teléfono?"

Genera UNA respuesta única:""",

            'telefono': f"""El usuario dio su teléfono: "{pre_check.get('tel_limpio', texto)}"
            
Es válido. Confirma y pregunta por la dirección completa (calle, número, ciudad).

Ejemplos:
- "Perfecto. ¿Tu dirección completa?"
- "Genial. ¿Cuál es tu dirección? (calle, número, ciudad)"

Genera UNA respuesta única:""",

            'direccion': f"""El usuario dio su dirección: "{texto}"
            
Es válida. Confirma y pregunta por el email (menciona que es opcional).

Ejemplos:
- "Perfecto. ¿Tu email? (Opcional, puedes decir 'no')"
- "Genial. ¿Tienes email? Si no, di 'no'"

Genera UNA respuesta única:""",

            'email': f"""El usuario respondió sobre el email: "{texto}"

{('Es válido' if not pre_check.get('es_negativa') else 'Dijo que no tiene')}. Confirma que los datos están siendo procesados.

Ejemplos:
- "Perfecto. Tus datos están siendo procesados ✅"
- "Entendido. Ya tengo toda tu información"

Genera UNA respuesta única:"""
        }
        
        return contextos.get(tipo_dato, f"Usuario: {texto}")
    
    def _extraer_dato(self, tipo_dato, texto, pre_check):
        """
        Extrae y limpia el dato
        """
        texto = texto.strip()
        
        if tipo_dato == 'nombre':
            return texto.split()[0].capitalize()
        
        elif tipo_dato == 'apellidos':
            return texto.title()
        
        elif tipo_dato == 'telefono':
            return pre_check.get('tel_limpio', re.sub(r'[^\d+]', '', texto))
        
        elif tipo_dato == 'direccion':
            return texto
        
        elif tipo_dato == 'email':
            if pre_check.get('es_negativa'):
                return None
            return texto.lower()
        
        return texto
    
    def _respuesta_simple(self, tipo_dato):
        """Respuesta de emergencia"""
        siguientes = {
            'nombre': '¿Tus apellidos?',
            'apellidos': '¿Tu teléfono?',
            'telefono': '¿Tu dirección?',
            'direccion': '¿Tu email? (Opcional)',
            'email': 'Tus datos están siendo procesados.'
        }
        return siguientes.get(tipo_dato, 'Continuemos.')
    
    def generar_saludo_inicial(self, nombre_usuario=""):
        """Saludo inicial"""
        if nombre_usuario:
            saludo = f"¡Hola, {nombre_usuario}! 👋"
        else:
            saludo = "¡Hola! 👋"
        
        return f"""{saludo}

Soy el asistente virtual de Karma Agencia. Para poder ayudarte, necesito recopilar algunos datos.

¿Podrías decirme tu nombre?"""