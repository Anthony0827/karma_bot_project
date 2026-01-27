"""
AIHandler - Sistema Híbrido Robusto
Validación rápida + Respuesta 100% IA
"""
from openai import OpenAI
from django.conf import settings
import json
import re


class AIHandler:
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def validar_dato(self, tipo_dato, respuesta_usuario, contexto=""):
        """
        Sistema de 2 fases:
        1. Validación rápida (reglas + IA si necesario)
        2. Respuesta SIEMPRE por IA
        """
        texto = respuesta_usuario.strip()
        
        # FASE 1: VALIDAR (rápido y confiable)
        es_valido, dato_extraido = self._validar_rapido(tipo_dato, texto)
        
        # FASE 2: RESPONDER (siempre con IA)
        respuesta = self._generar_respuesta_ia(tipo_dato, texto, es_valido, dato_extraido)
        
        return {
            'es_valido': es_valido,
            'dato_extraido': dato_extraido,
            'respuesta_bot': respuesta
        }
    
    # ============================================================
    # FASE 1: VALIDACIÓN RÁPIDA Y CONFIABLE
    # ============================================================
    
    def _validar_rapido(self, tipo_dato, texto):
        """
        Validación híbrida: reglas simples + IA para casos ambiguos
        """
        
        # NOMBRE
        if tipo_dato == 'nombre':
            # Reglas claras
            if len(texto) < 2 or len(texto) > 30:
                return False, None
            if texto.lower() in ['que', '??', '???', 'hola', 'hi']:
                return False, None
            if texto.isdigit():
                return False, None
            
            # Si parece nombre válido
            if texto.replace(' ', '').isalpha():
                nombre = texto.split()[0].capitalize()  # Solo primer nombre
                return True, nombre
        
        # APELLIDOS
        elif tipo_dato == 'apellidos':
            if len(texto) < 2:
                return False, None
            if texto.isdigit():
                return False, None
            
            partes = texto.split()
            if all(p.replace('-', '').isalpha() for p in partes):
                return True, texto.title()
        
        # TELÉFONO
        elif tipo_dato == 'telefono':
            # Limpiar
            tel_limpio = re.sub(r'[^\d+]', '', texto)
            
            # Verificar longitud
            if 7 <= len(tel_limpio) <= 15:
                return True, tel_limpio
            
            # Frases como "el mío personal" son inválidas
            if any(palabra in texto.lower() for palabra in ['mio', 'mío', 'personal', 'casa', 'trabajo']):
                return False, None
        
        # DIRECCIÓN
        elif tipo_dato == 'direccion':
            # NO acepta emails
            if '@' in texto:
                return False, None
            
            # NO acepta códigos raros sin sentido
            if len(texto) < 10:
                return False, None
            
            # Debe tener al menos un número
            if not any(c.isdigit() for c in texto):
                return False, None
            
            # Debe tener letras
            if not any(c.isalpha() for c in texto):
                return False, None
            
            # Si pasa todas las validaciones
            return True, texto
        
        # EMAIL
        elif tipo_dato == 'email':
            # Acepta "no" como válido
            if texto.lower() in ['no', 'no tengo', 'ninguno', 'paso', 'nada']:
                return True, None
            
            # Valida formato email
            if '@' in texto and '.' in texto.split('@')[-1]:
                return True, texto.lower()
            
            return False, None
        
        # Por defecto: no válido
        return False, None
    
    # ============================================================
    # FASE 2: RESPUESTA CONVERSACIONAL CON IA
    # ============================================================
    
    def _generar_respuesta_ia(self, tipo_dato, texto_usuario, es_valido, dato_extraido):
        """
        Genera respuesta conversacional ÚNICA usando IA
        """
        
        if es_valido:
            situacion = f"El usuario proporcionó un {tipo_dato} VÁLIDO: '{dato_extraido}'"
            instruccion = f"""Confirma de forma natural y variada (NO uses siempre "Perfecto"):
- Opciones: Genial/Estupendo/Perfecto/Gracias/Vale/Muy bien/Entendido
- Añade emoji ocasionalmente
- Pregunta por: {self._siguiente_campo(tipo_dato)}
- SÉ BREVE (1 frase corta)"""
        else:
            situacion = f"El usuario escribió '{texto_usuario}' pero NO es un {tipo_dato} válido"
            instruccion = f"""Responde con empatía pidiendo que lo proporcione correctamente:
- Varía el mensaje (no siempre igual)
- Sé amable y breve
- Explica qué necesitas si es necesario"""
        
        prompt = f"""Eres un asistente amable de Karma Agencia.

{situacion}

{instruccion}

Genera SOLO el mensaje (1 frase corta, natural, conversacional).
NO incluyas JSON, NO incluyas formato, SOLO el texto del mensaje."""

        try:
            response = self.client.responses.create(
                model="gpt-5-nano",
                input=prompt,
                max_output_tokens=100
            )
            
            respuesta = response.output_text.strip()
            
            # Limpiar cualquier artefacto
            respuesta = re.sub(r'```.*?```', '', respuesta, flags=re.DOTALL)
            respuesta = re.sub(r'\{.*?\}', '', respuesta, flags=re.DOTALL)
            respuesta = respuesta.strip()
            
            if len(respuesta) > 5:
                return respuesta
        
        except Exception as e:
            print(f"⚠️ Error IA respuesta: {e}")
        
        # Fallback simple si IA falla
        return self._respuesta_simple(tipo_dato, es_valido)
    
    # ============================================================
    # UTILIDADES
    # ============================================================
    
    def _siguiente_campo(self, tipo_dato_actual):
        """Qué campo viene después"""
        siguientes = {
            'nombre': 'los apellidos',
            'apellidos': 'el teléfono',
            'telefono': 'la dirección completa (calle, número, ciudad)',
            'direccion': 'el email (opcional, puede decir "no")',
            'email': ''
        }
        return siguientes.get(tipo_dato_actual, 'el siguiente dato')
    
    def _respuesta_simple(self, tipo_dato, es_valido):
        """
        Respuesta simple de emergencia (raramente usada)
        """
        if es_valido:
            return f"Perfecto. ¿{self._siguiente_campo(tipo_dato)}?"
        else:
            return f"Por favor, indícame tu {tipo_dato}."
    
    def generar_saludo_inicial(self, nombre_usuario=""):
        """Saludo inicial"""
        if nombre_usuario:
            saludo = f"¡Hola, {nombre_usuario}! 👋"
        else:
            saludo = "¡Hola! 👋"
        
        return f"""{saludo}

Soy el asistente virtual de Karma Agencia. Para poder ayudarte, necesito recopilar algunos datos.

¿Podrías decirme tu nombre?"""