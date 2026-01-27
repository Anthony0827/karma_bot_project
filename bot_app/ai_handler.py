"""
Manejador de Inteligencia Artificial
Valida datos usando IA semántica (GPT-5 nano)
"""

from openai import OpenAI
from django.conf import settings
import json


class AIHandler:
    """
    La IA interpreta si un dato es válido y qué valor extraer.
    NO usa response_format (no soportado aún por el SDK).
    """

    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    # ==========================================================
    # MÉTODO PRINCIPAL
    # ==========================================================

    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        prompts = {
            "nombre": self._prompt_nombre(),
            "apellidos": self._prompt_apellidos(),
            "telefono": self._prompt_telefono(),
            "direccion": self._prompt_direccion(),
            "email": self._prompt_email(),
        }

        prompt = prompts.get(tipo_dato)
        if not prompt:
            return self._fallback(tipo_dato, False)

        try:
            response = self.client.responses.create(
                model="gpt-5-nano",
                input=[
                    {"role": "system", "content": prompt},
                    {
                        "role": "user",
                        "content": f"Texto del usuario: {respuesta_usuario}",
                    },
                ],
                max_output_tokens=250,
            )

            texto = self._extraer_texto_response(response)
            return self._parsear_json(texto, tipo_dato)

        except Exception as e:
            print(f"Error IA ({tipo_dato}): {e}")
            return self._fallback(tipo_dato, False)

    # ==========================================================
    # EXTRACCIÓN DE TEXTO (CLAVE)
    # ==========================================================

    def _extraer_texto_response(self, response):
        """
        Extrae texto de responses.create() de forma SEGURA.
        """
        textos = []

        if not hasattr(response, "output"):
            return ""

        for item in response.output:
            if item.get("type") == "message":
                for content in item.get("content", []):
                    if content.get("type") == "output_text":
                        textos.append(content.get("text", ""))

        return "\n".join(textos).strip()

    # ==========================================================
    # PARSEO JSON ROBUSTO
    # ==========================================================

    def _parsear_json(self, texto, tipo_dato):
        try:
            if not texto:
                raise ValueError("Texto vacío")

            # Recortar solo el JSON aunque venga con texto extra
            if "{" in texto and "}" in texto:
                texto = texto[texto.find("{") : texto.rfind("}") + 1]

            data = json.loads(texto)

            es_valido = bool(data.get("es_valido"))
            dato = data.get("dato_extraido")
            respuesta = data.get("respuesta_bot")

            if not respuesta or not respuesta.strip():
                respuesta = self._mensaje_por_defecto(tipo_dato, es_valido)

            return {
                "es_valido": es_valido,
                "dato_extraido": dato,
                "respuesta_bot": respuesta,
            }

        except Exception:
            return self._fallback(tipo_dato, False)

    # ==========================================================
    # FALLBACKS
    # ==========================================================

    def _fallback(self, tipo_dato, es_valido):
        return {
            "es_valido": es_valido,
            "dato_extraido": None,
            "respuesta_bot": self._mensaje_por_defecto(tipo_dato, es_valido),
        }

    def _mensaje_por_defecto(self, tipo_dato, es_valido):
        if es_valido:
            mensajes = {
                "nombre": "Perfecto. ¿Cuáles son tus apellidos?",
                "apellidos": "Excelente. ¿Cuál es tu número de teléfono?",
                "telefono": "Genial. ¿Cuál es tu dirección completa?",
                "direccion": "Perfecto. ¿Tienes un correo electrónico? (Opcional)",
                "email": "Entendido. Tus datos están siendo procesados.",
            }
        else:
            mensajes = {
                "nombre": "Por favor, indícame tu nombre real para continuar.",
                "apellidos": "Necesito tus apellidos para continuar.",
                "telefono": "Necesito un número de teléfono válido.",
                "direccion": "Necesito tu dirección completa.",
                "email": "Ese correo no parece válido. Puedes decir 'no' si no tienes.",
            }

        return mensajes.get(tipo_dato, "Por favor, continúa.")

    # ==========================================================
    # PROMPTS (IA = JUEZ SEMÁNTICO)
    # ==========================================================

    def _prompt_nombre(self):
        return """
Analiza si el texto puede razonablemente ser el NOMBRE REAL de una persona humana.

Reglas:
- "Luis", "Anthony" → válido
- "Mi nombre es Luis", "Me llamo Anthony" → válido (extrae SOLO el nombre)
- Palabras conceptuales, bromas o evasivas ("muerte", "hola", "??") → NO válido
- Si no hay un nombre humano razonable, devuelve null

Responde SOLO con JSON:

{"es_valido": true/false, "dato_extraido": "Nombre" o null, "respuesta_bot": "mensaje"}
"""

    def _prompt_apellidos(self):
        return """
Analiza si el texto puede ser razonablemente APELLIDOS reales.

- Puede tener uno o dos apellidos
- No deben ser frases ni conceptos

Responde SOLO con JSON:

{"es_valido": true/false, "dato_extraido": "Apellidos" o null, "respuesta_bot": "mensaje"}
"""

    def _prompt_telefono(self):
        return """
Analiza si el texto es razonablemente un NÚMERO DE TELÉFONO.

- Acepta prefijos internacionales
- Limpia espacios y guiones
- Si no parece un teléfono real, marca como inválido

Responde SOLO con JSON:

{"es_valido": true/false, "dato_extraido": "telefono" o null, "respuesta_bot": "mensaje"}
"""

    def _prompt_direccion(self):
        return """
Analiza si el texto puede ser una DIRECCIÓN POSTAL razonable.

- Debe contener calle/avenida, número y ciudad
- Frases vagas no son válidas

Responde SOLO con JSON:

{"es_valido": true/false, "dato_extraido": "direccion" o null, "respuesta_bot": "mensaje"}
"""

    def _prompt_email(self):
        return """
Analiza si el texto es un EMAIL válido.

- El email es OPCIONAL
- Si el usuario dice que no tiene, es válido con dato_extraido null
- Si da un email, debe tener formato válido

Responde SOLO con JSON:

{"es_valido": true/false, "dato_extraido": "email" o null, "respuesta_bot": "mensaje"}
"""

    # ==========================================================
    # SALUDO
    # ==========================================================

    def generar_saludo_inicial(self, nombre_usuario=""):
        saludo = "¡Hola! Bienvenido/a."
        if nombre_usuario:
            saludo = f"¡Hola, {nombre_usuario}! Bienvenido/a."

        return f"""{saludo}

Soy el asistente virtual de Karma Agencia.
Para poder ayudarte, necesito recopilar algunos datos.

¿Podrías decirme tu nombre, por favor?
"""
