"""
Manejador de Inteligencia Artificial
Integra OpenAI ChatGPT para procesar respuestas y validar datos de forma inteligente
"""
from openai import OpenAI
from django.conf import settings
import json


class AIHandler:
    """
    Clase que gestiona la interacción con la API de OpenAI
    Valida datos y genera respuestas conversacionales naturales
    """
    
    def __init__(self):
        """Inicializa el cliente de OpenAI con la API key"""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        """
        Valida si la respuesta del usuario corresponde al tipo de dato solicitado
        
        Args:
            tipo_dato: 'nombre', 'apellidos', 'telefono', 'direccion', 'email'
            respuesta_usuario: texto que escribió el usuario
            contexto: información adicional sobre la conversación
            
        Returns:
            dict: {
                'es_valido': bool,
                'dato_extraido': str o None,
                'respuesta_bot': str (mensaje para el usuario)
            }
        """
        
        # Prompt especializado según el tipo de dato
        prompts = {
            'nombre': self._prompt_validar_nombre(),
            'apellidos': self._prompt_validar_apellidos(),
            'telefono': self._prompt_validar_telefono(),
            'direccion': self._prompt_validar_direccion(),
            'email': self._prompt_validar_email(),
        }
        
        prompt = prompts.get(tipo_dato, '')
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-5-nano",  # Modelo más económico y rápido de OpenAI
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": f"Respuesta del usuario: {respuesta_usuario}"}
                ],
                temperature=0.3,  # Respuestas más deterministas
                max_tokens=300
            )
            
            # Procesar la respuesta de la IA
            resultado_texto = response.choices[0].message.content.strip()
            
            # La IA debe devolver JSON con el formato esperado
            try:
                resultado = json.loads(resultado_texto)
            except json.JSONDecodeError:
                # Si no es JSON válido, interpretamos la respuesta
                resultado = {
                    'es_valido': False,
                    'dato_extraido': None,
                    'respuesta_bot': resultado_texto
                }
            
            return resultado
            
        except Exception as e:
            print(f"Error en validación con IA: {e}")
            return {
                'es_valido': False,
                'dato_extraido': None,
                'respuesta_bot': f"Disculpe, podría repetir su {tipo_dato} por favor?"
            }
    
    def _prompt_validar_nombre(self):
        """Prompt para validar nombres"""
        return """Eres un asistente que valida si un texto corresponde a un NOMBRE de persona.

Analiza la respuesta del usuario y determina:
1. ¿Es realmente un nombre? (no una pregunta, saludo, número, etc.)
2. Extrae solo el nombre (sin apellidos si los mencionó)

Responde SOLO con un JSON válido con este formato exacto:
{
    "es_valido": true/false,
    "dato_extraido": "nombre extraído" o null,
    "respuesta_bot": "mensaje amable para el usuario"
}

Ejemplos:
- "Juan" → {"es_valido": true, "dato_extraido": "Juan", "respuesta_bot": "Perfecto, Juan. ¿Cuáles son tus apellidos?"}
- "¿Qué necesitas?" → {"es_valido": false, "dato_extraido": null, "respuesta_bot": "Estaré encantado de ayudarte, pero primero necesito saber tu nombre. ¿Cómo te llamas?"}
- "123" → {"es_valido": false, "dato_extraido": null, "respuesta_bot": "Eso no parece un nombre válido. Por favor, indícame tu nombre."}

Sé profesional, amable y conciso."""

    def _prompt_validar_apellidos(self):
        """Prompt para validar apellidos"""
        return """Eres un asistente que valida si un texto corresponde a APELLIDOS de persona.

Analiza la respuesta y determina:
1. ¿Son apellidos válidos?
2. Extrae los apellidos completos

Responde SOLO con JSON:
{
    "es_valido": true/false,
    "dato_extraido": "apellidos" o null,
    "respuesta_bot": "mensaje para el usuario"
}

Ejemplos:
- "García López" → {"es_valido": true, "dato_extraido": "García López", "respuesta_bot": "Excelente. Ahora, ¿cuál es tu número de teléfono?"}
- "no sé" → {"es_valido": false, "dato_extraido": null, "respuesta_bot": "Necesito tus apellidos para continuar. ¿Cuáles son?"}

Sé profesional y directo."""

    def _prompt_validar_telefono(self):
        """Prompt para validar teléfonos"""
        return """Eres un asistente que valida NÚMEROS DE TELÉFONO.

Valida si el texto es un número de teléfono válido (puede tener espacios, guiones, o prefijos como +34).

Responde SOLO con JSON:
{
    "es_valido": true/false,
    "dato_extraido": "teléfono limpio" o null,
    "respuesta_bot": "mensaje"
}

Ejemplos:
- "612345678" → {"es_valido": true, "dato_extraido": "612345678", "respuesta_bot": "Perfecto. ¿Cuál es tu dirección completa?"}
- "+34 612 34 56 78" → {"es_valido": true, "dato_extraido": "+34612345678", "respuesta_bot": "Genial. Ahora necesito tu dirección."}
- "no tengo" → {"es_valido": false, "dato_extraido": null, "respuesta_bot": "El número de teléfono es necesario. Por favor, indícamelo."}

Limpia el teléfono pero mantén el formato internacional si tiene prefijo."""

    def _prompt_validar_direccion(self):
        """Prompt para validar direcciones"""
        return """Eres un asistente que valida DIRECCIONES POSTALES.

Una dirección válida debe incluir al menos: calle/avenida, número, ciudad.

Responde SOLO con JSON:
{
    "es_valido": true/false,
    "dato_extraido": "dirección completa" o null,
    "respuesta_bot": "mensaje"
}

Ejemplos:
- "Calle Mayor 5, Madrid" → {"es_valido": true, "dato_extraido": "Calle Mayor 5, Madrid", "respuesta_bot": "Excelente. ¿Tienes un correo electrónico? (Opcional)"}
- "en mi casa" → {"es_valido": false, "dato_extraido": null, "respuesta_bot": "Necesito tu dirección completa (calle, número, ciudad). ¿Podrías proporcionármela?"}

Acepta direcciones completas y razonables."""

    def _prompt_validar_email(self):
        """Prompt para validar emails (opcional)"""
        return """Eres un asistente que valida CORREOS ELECTRÓNICOS.

El email es OPCIONAL. Si el usuario dice "no tengo", "no", "paso", etc., acepta como válido pero sin dato.

Responde SOLO con JSON:
{
    "es_valido": true/false,
    "dato_extraido": "email@ejemplo.com" o null,
    "respuesta_bot": "mensaje"
}

Ejemplos:
- "juan@gmail.com" → {"es_valido": true, "dato_extraido": "juan@gmail.com", "respuesta_bot": "Perfecto. Tus datos están siendo procesados."}
- "no tengo" → {"es_valido": true, "dato_extraido": null, "respuesta_bot": "Entendido. Tus datos están siendo procesados."}
- "aaaaa" → {"es_valido": false, "dato_extraido": null, "respuesta_bot": "Ese no parece un email válido. ¿Tienes uno? (Puedes decir 'no' si no tienes)"}

El email es opcional pero si lo dan debe ser válido."""

    def generar_saludo_inicial(self, nombre_usuario=""):
        """
        Genera un saludo inicial profesional y cálido
        
        Args:
            nombre_usuario: username de Telegram si está disponible
            
        Returns:
            str: mensaje de saludo
        """
        saludo_base = "¡Hola! Bienvenido/a."
        
        if nombre_usuario:
            saludo_base = f"¡Hola, {nombre_usuario}! Bienvenido/a."
        
        mensaje = f"""{saludo_base}

Soy el asistente virtual de Karma Agencia. Para poder ayudarte de la mejor manera, necesito recopilar algunos datos.

¿Podrías decirme tu nombre, por favor?"""
        
        return mensaje