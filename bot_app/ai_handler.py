"""
Manejador de Inteligencia Artificial
IA conversacional REAL - Sin respuestas predefinidas
"""
from openai import OpenAI
from django.conf import settings
import json
import re


class AIHandler:
    """
    Validación y conversación 100% con IA
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        """
        Valida el dato usando IA de forma conversacional
        """
        texto = respuesta_usuario.strip()
        
        # 1. Validar con IA
        validacion = self._validar_con_ia(tipo_dato, texto)
        
        # 2. Generar respuesta conversacional ÚNICA
        respuesta = self._generar_respuesta_unica(
            tipo_dato, 
            texto, 
            validacion['es_valido'],
            validacion['dato_extraido']
        )
        
        return {
            'es_valido': validacion['es_valido'],
            'dato_extraido': validacion['dato_extraido'],
            'respuesta_bot': respuesta
        }
    
    def _validar_con_ia(self, tipo_dato, texto):
        """
        Valida el dato con IA - SOLO decide si es válido
        """
        prompt_validacion = f"""Eres un validador experto. Analiza si este texto es un {tipo_dato} válido para un formulario.

TEXTO DEL USUARIO: "{texto}"

REGLAS:
{self._reglas_validacion(tipo_dato)}

Responde SOLO con JSON (sin markdown, sin explicaciones):
{{"es_valido": true/false, "dato_extraido": "valor_limpio" o null}}"""

        try:
            response = self.client.responses.create(
                model="gpt-5-nano",
                input=prompt_validacion,
                max_output_tokens=200
            )
            
            resultado_texto = response.output_text.strip()
            
            # Extraer JSON
            json_match = re.search(r'\{[^}]+\}', resultado_texto)
            if json_match:
                data = json.loads(json_match.group(0))
                return {
                    'es_valido': bool(data.get('es_valido', False)),
                    'dato_extraido': data.get('dato_extraido')
                }
        except Exception as e:
            print(f"Error validación IA: {e}")
        
        # Fallback: validación básica
        return self._validacion_fallback(tipo_dato, texto)
    
    def _generar_respuesta_unica(self, tipo_dato, texto_usuario, es_valido, dato_extraido):
        """
        Genera una respuesta ÚNICA y conversacional usando IA
        NUNCA la misma respuesta dos veces
        """
        
        if es_valido:
            prompt = f"""Eres un asistente amable y profesional de Karma Agencia recopilando datos.

El usuario acaba de darte su {tipo_dato}: "{texto_usuario}"
El dato es VÁLIDO: "{dato_extraido}"

CONTEXTO DE SIGUIENTE PASO:
{self._siguiente_paso(tipo_dato)}

INSTRUCCIONES:
- Confirma de forma NATURAL y VARIADA (no uses siempre "Perfecto")
- Varía entre: "Genial", "Estupendo", "Excelente", "Perfecto", "Gracias", etc.
- Añade UN emoji ocasionalmente (no siempre)
- Pregunta por el siguiente dato de forma conversacional
- Cada respuesta debe ser DIFERENTE

EJEMPLO DE VARIEDAD:
- "Genial, {dato_extraido}. ¿Me dices tus apellidos?"
- "Perfecto 😊 ¿Cuáles son tus apellidos?"
- "Gracias. Ahora necesito tus apellidos."
- "Estupendo. ¿Tus apellidos cuáles son?"

Genera SOLO el mensaje (una frase corta y natural):"""
        else:
            prompt = f"""Eres un asistente amable de Karma Agencia recopilando datos.

El usuario escribió: "{texto_usuario}"
Estábamos pidiendo su {tipo_dato}, pero NO es válido.

INSTRUCCIONES:
- Responde con EMPATÍA y NATURALIDAD
- VARÍA el mensaje (no uses siempre la misma frase)
- Pide amablemente que lo proporcione de forma correcta
- Sé breve y directo
- Usa diferentes formas de pedir lo mismo

EJEMPLO DE VARIEDAD:
- "Hmm, no logro identificar tu {tipo_dato}. ¿Podrías escribirlo de nuevo?"
- "Parece que hubo un error. ¿Me repites tu {tipo_dato}?"
- "No pude capturar eso. ¿Cuál es tu {tipo_dato}?"
- "Necesito que me des tu {tipo_dato} para continuar."

Genera SOLO el mensaje (una frase corta):"""

        try:
            response = self.client.responses.create(
                model="gpt-5-nano",
                input=prompt,
                max_output_tokens=150
            )
            
            respuesta = response.output_text.strip()
            
            if respuesta and len(respuesta) > 5:
                return respuesta
                
        except Exception as e:
            print(f"Error generando respuesta IA: {e}")
        
        # Fallback (raramente usado)
        return self._respuesta_fallback(tipo_dato, es_valido, dato_extraido)
    
    def _reglas_validacion(self, tipo_dato):
        """Reglas específicas por tipo de dato"""
        reglas = {
            'nombre': """
- VÁLIDO: "Juan", "María", "Carlos"
- NO VÁLIDO: "123", "???", "hola", preguntas, saludos
- Si incluye nombre + apellidos, extrae SOLO el nombre
- Capitaliza la primera letra""",
            
            'apellidos': """
- VÁLIDO: "García", "López Pérez", "De la Cruz"
- NO VÁLIDO: números, símbolos, preguntas
- Puede tener 1-3 palabras
- Capitaliza cada palabra""",
            
            'telefono': """
- VÁLIDO: "612345678", "+34 612 345 678", "612-345-678"
- NO VÁLIDO: "no tengo", letras, muy corto/largo
- Limpia espacios, guiones, paréntesis
- Mantén solo dígitos y el + inicial si existe
- Debe tener entre 7-15 dígitos""",
            
            'direccion': """
- VÁLIDO: "Calle Mayor 5, Madrid", "Av. Principal 123, Barcelona"
- NO VÁLIDO: "mi casa", "españa", muy corto
- Debe incluir: calle + número + ciudad (al menos)
- Acepta formatos variados""",
            
            'email': """
- Si dice "no", "no tengo", "ninguno", "paso" → es_valido=true, dato_extraido=null
- VÁLIDO: "usuario@dominio.com"
- NO VÁLIDO: "aaaaa", sin @, sin dominio
- El email es OPCIONAL"""
        }
        return reglas.get(tipo_dato, '')
    
    def _siguiente_paso(self, tipo_dato_actual):
        """Qué pedir después de validar"""
        siguientes = {
            'nombre': 'Ahora pide los apellidos',
            'apellidos': 'Ahora pide el número de teléfono',
            'telefono': 'Ahora pide la dirección completa',
            'direccion': 'Ahora pide el email (es opcional, puede decir "no")',
            'email': 'Ya tienes todos los datos, confirma que están siendo procesados'
        }
        return siguientes.get(tipo_dato_actual, '')
    
    def _validacion_fallback(self, tipo_dato, texto):
        """Validación simple si la IA falla"""
        texto = texto.strip()
        
        if tipo_dato == 'nombre':
            if texto.replace(' ', '').isalpha() and 2 <= len(texto) <= 30:
                return {'es_valido': True, 'dato_extraido': texto.capitalize()}
        
        elif tipo_dato == 'apellidos':
            partes = texto.split()
            if all(p.replace('-', '').isalpha() for p in partes) and 1 <= len(partes) <= 4:
                return {'es_valido': True, 'dato_extraido': texto.title()}
        
        elif tipo_dato == 'telefono':
            tel = re.sub(r'[^\d+]', '', texto)
            if 7 <= len(tel) <= 15:
                return {'es_valido': True, 'dato_extraido': tel}
        
        elif tipo_dato == 'direccion':
            if len(texto) >= 10 and any(char.isdigit() for char in texto):
                return {'es_valido': True, 'dato_extraido': texto}
        
        elif tipo_dato == 'email':
            if texto.lower() in ['no', 'no tengo', 'ninguno', 'paso', 'nada']:
                return {'es_valido': True, 'dato_extraido': None}
            if '@' in texto and '.' in texto.split('@')[-1]:
                return {'es_valido': True, 'dato_extraido': texto.lower()}
        
        return {'es_valido': False, 'dato_extraido': None}
    
    def _respuesta_fallback(self, tipo_dato, es_valido, dato_extraido):
        """Respuesta de emergencia (raramente usada)"""
        if es_valido:
            return f"Perfecto. ¿Cuál es tu {self._siguiente_campo(tipo_dato)}?"
        else:
            return f"Por favor, indícame tu {tipo_dato}."
    
    def _siguiente_campo(self, tipo_dato_actual):
        siguientes = {
            'nombre': 'apellidos',
            'apellidos': 'número de teléfono',
            'telefono': 'dirección completa',
            'direccion': 'email',
            'email': ''
        }
        return siguientes.get(tipo_dato_actual, 'información')
    
    def generar_saludo_inicial(self, nombre_usuario=""):
        """Genera un saludo inicial"""
        if nombre_usuario:
            saludo = f"¡Hola, {nombre_usuario}! 👋"
        else:
            saludo = "¡Hola! 👋"
        
        return f"""{saludo}

Soy el asistente virtual de Karma Agencia. Para poder ayudarte, necesito recopilar algunos datos.

¿Podrías decirme tu nombre?"""