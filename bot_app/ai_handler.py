"""
AIHandler - Sistema de IA Conversacional Real
Garantiza que SIEMPRE responda la IA
"""
from openai import OpenAI
from django.conf import settings
import re


class AIHandler:
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        """
        Sistema simple: IA hace TODO en una conversación natural
        """
        texto = respuesta_usuario.strip()
        
        # Llamar DIRECTAMENTE a la IA con un prompt conversacional
        resultado = self._conversar_con_ia(tipo_dato, texto)
        
        return resultado
    
    def _conversar_con_ia(self, tipo_dato, texto_usuario):
        """
        IA conversa de forma totalmente natural
        """
        
        # Construir conversación natural
        prompt_conversacion = self._construir_prompt_conversacional(tipo_dato, texto_usuario)
        
        try:
            # Llamada a IA
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Modelo más estable
                messages=[
                    {
                        "role": "system",
                        "content": """Eres un asistente profesional y humano de Karma Agencia.
                        
Tu trabajo es:
1. Validar si la respuesta del usuario es correcta
2. Responder de forma natural, única y conversacional
3. NUNCA repetir las mismas frases
4. Ser breve pero amable

IMPORTANTE: Respondes SOLO texto conversacional, NO JSON."""
                    },
                    {
                        "role": "user",
                        "content": prompt_conversacion
                    }
                ],
                temperature=0.9,  # Más creatividad
                max_tokens=150
            )
            
            # Obtener respuesta de IA
            respuesta_ia = response.choices[0].message.content.strip()
            
            print(f"✅ IA RESPONDIÓ: {respuesta_ia}")
            
            # Determinar si es válido analizando la respuesta
            es_valido, dato_extraido = self._interpretar_validacion(tipo_dato, texto_usuario, respuesta_ia)
            
            return {
                'es_valido': es_valido,
                'dato_extraido': dato_extraido,
                'respuesta_bot': respuesta_ia
            }
            
        except Exception as e:
            print(f"❌ ERROR CRÍTICO EN IA: {e}")
            
            # Validación manual de emergencia
            es_valido, dato = self._validar_manual(tipo_dato, texto_usuario)
            
            return {
                'es_valido': es_valido,
                'dato_extraido': dato,
                'respuesta_bot': self._generar_respuesta_emergencia(tipo_dato, es_valido)
            }
    
    def _construir_prompt_conversacional(self, tipo_dato, texto_usuario):
        """
        Construye un prompt conversacional natural
        """
        
        contextos = {
            'nombre': f"""El usuario debe darte su NOMBRE.
El usuario respondió: "{texto_usuario}"

Si es un nombre válido (Juan, María, Carlos):
- Confirma con variedad: "Genial, [nombre]" o "Perfecto" o "Estupendo" o "Gracias"
- Pregunta por los apellidos de forma natural

Si NO es válido (???, números, preguntas):
- Pide amablemente que te dé su nombre
- Varía el mensaje cada vez

Responde de forma natural y conversacional.""",

            'apellidos': f"""El usuario debe darte sus APELLIDOS.
El usuario respondió: "{texto_usuario}"

Si son apellidos válidos (García, López Pérez):
- Confirma con variedad
- Pregunta por el teléfono

Si NO son válidos:
- Pide amablemente que te dé sus apellidos

Responde de forma natural.""",

            'telefono': f"""El usuario debe darte su TELÉFONO.
El usuario respondió: "{texto_usuario}"

Si es un teléfono válido (números de 7-15 dígitos):
- Confirma con variedad
- Pregunta por la dirección completa (calle, número, ciudad)

Si NO es válido (frases como "el mío personal"):
- Pide que te dé el número de teléfono

Responde de forma natural.""",

            'direccion': f"""El usuario debe darte su DIRECCIÓN COMPLETA.
El usuario respondió: "{texto_usuario}"

Si es una dirección válida (Calle Mayor 5, Madrid):
- Confirma con variedad
- Pregunta por el email (menciona que es opcional)

Si NO es válida (emails, códigos raros, muy corto):
- Pide que te dé la dirección física completa

Responde de forma natural.""",

            'email': f"""El usuario debe darte su EMAIL (OPCIONAL).
El usuario respondió: "{texto_usuario}"

Si dice "no" o "no tengo":
- Acepta y confirma que sus datos están siendo procesados

Si da un email válido:
- Confirma y menciona que sus datos están siendo procesados

Si el email es inválido:
- Pide que lo corrija o diga "no" si no tiene

Responde de forma natural."""
        }
        
        return contextos.get(tipo_dato, f"El usuario respondió: {texto_usuario}")
    
    def _interpretar_validacion(self, tipo_dato, texto_usuario, respuesta_ia):
        """
        Interpreta si la IA consideró válido el dato
        Analiza el tono de la respuesta
        """
        
        respuesta_lower = respuesta_ia.lower()
        
        # Si la IA pide que repita o corriga → NO válido
        if any(palabra in respuesta_lower for palabra in ['repite', 'podrías', 'necesito', 'por favor', 'indícame', 'dame', 'cuál es']):
            return False, None
        
        # Si la IA confirma y pregunta por siguiente → VÁLIDO
        if any(palabra in respuesta_lower for palabra in ['perfecto', 'genial', 'estupendo', 'gracias', 'vale', 'muy bien', 'excelente']):
            # Extraer y limpiar dato
            dato = self._extraer_dato(tipo_dato, texto_usuario)
            return True, dato
        
        # Por defecto, asumir que no es válido
        return False, None
    
    def _extraer_dato(self, tipo_dato, texto):
        """
        Extrae y limpia el dato del texto del usuario
        """
        texto = texto.strip()
        
        if tipo_dato == 'nombre':
            nombre = texto.split()[0].capitalize()
            return nombre
        
        elif tipo_dato == 'apellidos':
            return texto.title()
        
        elif tipo_dato == 'telefono':
            tel = re.sub(r'[^\d+]', '', texto)
            return tel if len(tel) >= 7 else None
        
        elif tipo_dato == 'direccion':
            return texto
        
        elif tipo_dato == 'email':
            if texto.lower() in ['no', 'no tengo', 'ninguno', 'paso']:
                return None
            return texto.lower()
        
        return texto
    
    def _validar_manual(self, tipo_dato, texto):
        """
        Validación manual de emergencia
        """
        texto = texto.strip()
        
        if tipo_dato == 'nombre':
            if texto.replace(' ', '').isalpha() and 2 <= len(texto) <= 30:
                return True, texto.split()[0].capitalize()
        
        elif tipo_dato == 'apellidos':
            if texto.replace(' ', '').replace('-', '').isalpha():
                return True, texto.title()
        
        elif tipo_dato == 'telefono':
            tel = re.sub(r'[^\d+]', '', texto)
            if 7 <= len(tel) <= 15:
                return True, tel
        
        elif tipo_dato == 'direccion':
            if '@' not in texto and len(texto) >= 10 and any(c.isdigit() for c in texto):
                return True, texto
        
        elif tipo_dato == 'email':
            if texto.lower() in ['no', 'no tengo', 'ninguno']:
                return True, None
            if '@' in texto and '.' in texto.split('@')[-1]:
                return True, texto.lower()
        
        return False, None
    
    def _generar_respuesta_emergencia(self, tipo_dato, es_valido):
        """
        Respuesta de emergencia si IA falla totalmente
        """
        if es_valido:
            siguientes = {
                'nombre': '¿Tus apellidos?',
                'apellidos': '¿Tu teléfono?',
                'telefono': '¿Tu dirección completa?',
                'direccion': '¿Tu email? (Opcional)',
                'email': 'Perfecto. Procesando tus datos.'
            }
            return siguientes.get(tipo_dato, 'Continuemos.')
        else:
            return f'Por favor, indícame tu {tipo_dato}.'
    
    def generar_saludo_inicial(self, nombre_usuario=""):
        """Saludo inicial"""
        if nombre_usuario:
            saludo = f"¡Hola, {nombre_usuario}! 👋"
        else:
            saludo = "¡Hola! 👋"
        
        return f"""{saludo}

Soy el asistente virtual de Karma Agencia. Para poder ayudarte, necesito recopilar algunos datos.

¿Podrías decirme tu nombre?"""