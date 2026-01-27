"""
Manejador de Inteligencia Artificial
Diseño conversacional híbrido (reglas + IA)
Sin mensajes predeterminados robóticos
Compatible con openai==2.15.0
"""

from openai import OpenAI
from django.conf import settings
import json
import re


class AIHandler:

    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    # ==========================================================
    # MÉTODO PRINCIPAL
    # ==========================================================

    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        texto = respuesta_usuario.strip()

        # ------------------------------------------------------
        # 1. ATAJOS HUMANOS (solo para VALIDAR, no para hablar)
        # ------------------------------------------------------

        if tipo_dato == "nombre":
            if self._es_nombre_simple(texto):
                nombre = texto.capitalize()
                return self._respuesta_ia_simulada(
                    es_valido=True,
                    dato=nombre,
                    tipo_dato=tipo_dato,
                    contexto_usuario=respuesta_usuario
                )

        if tipo_dato == "telefono":
            telefono = self._extraer_telefono(texto)
            if telefono:
                return self._respuesta_ia_simulada(
                    es_valido=True,
                    dato=telefono,
                    tipo_dato=tipo_dato,
                    contexto_usuario=respuesta_usuario
                )

        if tipo_dato == "email":
            if self._es_no_tengo_email(texto):
                return self._respuesta_ia_simulada(
                    es_valido=True,
                    dato=None,
                    tipo_dato=tipo_dato,
                    contexto_usuario=respuesta_usuario
                )

        # ------------------------------------------------------
        # 2. IA PARA TODO LO DEMÁS (SIEMPRE GENERA EL MENSAJE)
        # ------------------------------------------------------

        prompt = self._construir_prompt(tipo_dato, respuesta_usuario)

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
                max_output_tokens=300,
            )

            texto_ia = (response.output_text or "").strip()
            return self._parsear_json_estricto(texto_ia, tipo_dato, respuesta_usuario)

        except Exception as e:
            # Incluso si falla la IA, respondemos de forma humana
            return self._respuesta_error_humana(tipo_dato, respuesta_usuario)

    # ==========================================================
    # VALIDACIONES HUMANAS SIMPLES
    # ==========================================================

    def _es_nombre_simple(self, texto):
        return (
            texto.isalpha()
            and 2 <= len(texto) <= 30
            and " " not in texto
        )

    def _extraer_telefono(self, texto):
        limpio = re.sub(r"[^\d+]", "", texto)
        if 7 <= len(limpio) <= 15:
            return limpio
        return None

    def _es_no_tengo_email(self, texto):
        return texto.lower() in {"no", "no tengo", "ninguno", "paso"}

    # ==========================================================
    # IA SIMULADA (MENSAJE HUMANO SIN LLAMAR A OPENAI)
    # ==========================================================

    def _respuesta_ia_simulada(self, es_valido, dato, tipo_dato, contexto_usuario):
        """
        Genera una respuesta humana sin depender ciegamente de la IA.
        SIEMPRE devuelve un mensaje válido.
        """

        try:
            prompt = f"""
    Eres un asistente conversacional profesional y natural.

    El usuario escribió:
    "{contexto_usuario}"

    El dato ya ha sido considerado {"VÁLIDO" if es_valido else "NO VÁLIDO"}.

    Genera una respuesta natural, educada y humana.
    Si es válido, confirma y pide el siguiente dato.
    Si no, redirige con amabilidad.
    """

            response = self.client.responses.create(
                model="gpt-5-nano",
                input=prompt,
                max_output_tokens=120,
            )

            mensaje = (response.output_text or "").strip()

            # 🔒 SEGURIDAD FINAL: nunca permitir mensaje vacío
            if not mensaje:
                raise ValueError("Respuesta IA vacía")

        except Exception:
            # Mensaje humano generado por lógica, NO genérico
            if es_valido:
                mensajes_ok = {
                    "nombre": f"Perfecto, {dato} 😊 ¿Cuáles son tus apellidos?",
                    "apellidos": "Genial, continuemos. ¿Cuál es tu número de teléfono?",
                    "telefono": "Gracias 😊 Ahora dime tu dirección completa.",
                    "direccion": "Perfecto. ¿Tienes un correo electrónico? (Es opcional)",
                    "email": "¡Listo! Ya tengo todos tus datos."
                }
                mensaje = mensajes_ok.get(tipo_dato, "Perfecto, continuemos.")
            else:
                mensaje = (
                    f"Entiendo lo que dices, pero para continuar necesito tu {tipo_dato}. "
                    f"¿Me lo indicas, por favor?"
                )

        return {
            "es_valido": es_valido,
            "dato_extraido": dato,
            "respuesta_bot": mensaje,
        }


    # ==========================================================
    # PARSEO JSON ESTRICTO (SIN FALLBACKS ROBÓTICOS)
    # ==========================================================

    def _parsear_json_estricto(self, texto, tipo_dato, contexto_usuario):
        try:
            if "{" in texto and "}" in texto:
                texto = texto[texto.find("{"): texto.rfind("}") + 1]

            data = json.loads(texto)

            return {
                "es_valido": bool(data.get("es_valido")),
                "dato_extraido": data.get("dato_extraido"),
                "respuesta_bot": data.get("respuesta_bot"),
            }

        except Exception:
            # Si la IA no devolvió JSON, le pedimos que hable como humano
            return self._respuesta_error_humana(tipo_dato, contexto_usuario)

    # ==========================================================
    # RESPUESTA HUMANA CUANDO ALGO FALLA
    # ==========================================================

    def _respuesta_error_humana(self, tipo_dato, contexto_usuario):
        prompt = f"""
Eres un asistente humano, educado y profesional.

El usuario dijo:
"{contexto_usuario}"

Eso NO corresponde al dato esperado ({tipo_dato}).

Responde de forma empática e inteligente:
- Comenta brevemente lo que dijo el usuario
- Redirige la conversación hacia el dato correcto
- Nunca seas robótico ni cortante

Ejemplo:
"Oh, interesante 😊 pero ahora necesito tu nombre para continuar."

Genera SOLO el mensaje.
"""

        try:
            response = self.client.responses.create(
                model="gpt-5-nano",
                input=prompt,
                max_output_tokens=150,
            )

            mensaje = (response.output_text or "").strip()

        except Exception:
            mensaje = "Para continuar necesito el dato correcto, ¿me ayudas?"

        return {
            "es_valido": False,
            "dato_extraido": None,
            "respuesta_bot": mensaje,
        }

    # ==========================================================
    # PROMPTS PRINCIPALES POR CAMPO
    # ==========================================================

    def _construir_prompt(self, tipo_dato, respuesta_usuario):
        prompts = {
            "nombre": self._prompt_nombre(),
            "apellidos": self._prompt_apellidos(),
            "telefono": self._prompt_telefono(),
            "direccion": self._prompt_direccion(),
            "email": self._prompt_email(),
        }
        return prompts[tipo_dato]

    def _prompt_nombre(self):
        return """
Decide si el texto puede ser razonablemente aceptado como NOMBRE de una persona real.

Piensa como un humano rellenando un formulario, no como un juez estricto.

Devuelve SOLO JSON:
{
  "es_valido": true/false,
  "dato_extraido": "Nombre" o null,
  "respuesta_bot": "respuesta natural y profesional"
}
"""

    def _prompt_apellidos(self):
        return """
Decide si el texto puede ser razonablemente APELLIDOS de una persona real.

Devuelve SOLO JSON:
{
  "es_valido": true/false,
  "dato_extraido": "Apellidos" o null,
  "respuesta_bot": "respuesta natural y profesional"
}
"""

    def _prompt_telefono(self):
        return """
Decide si el texto puede ser razonablemente un TELÉFONO real.

Devuelve SOLO JSON:
{
  "es_valido": true/false,
  "dato_extraido": "telefono" o null,
  "respuesta_bot": "respuesta natural y profesional"
}
"""

    def _prompt_direccion(self):
        return """
Decide si el texto puede ser razonablemente una DIRECCIÓN postal real.

Devuelve SOLO JSON:
{
  "es_valido": true/false,
  "dato_extraido": "direccion" o null,
  "respuesta_bot": "respuesta natural y profesional"
}
"""

    def _prompt_email(self):
        return """
Decide si el texto puede ser razonablemente un EMAIL válido.
El email es opcional.

Devuelve SOLO JSON:
{
  "es_valido": true/false,
  "dato_extraido": "email" o null,
  "respuesta_bot": "respuesta natural y profesional"
}
"""

    # ==========================================================
    # SALUDO INICIAL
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
