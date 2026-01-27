"""
Clase de datos para usuarios (NO es un modelo de Django)
Solo define la estructura de datos - todo se guarda en Excel
"""
from datetime import datetime


class Usuario:
    """
    Clase que representa un usuario capturado por el bot de Telegram
    Los datos se almacenan SOLO en Excel, no en base de datos SQL
    """
    
    def __init__(self, telegram_id, telegram_username="", nombre="", apellidos="", 
                 telefono="", direccion="", email="", datos_completos=False,
                 id_incremental=None, fecha_creacion=None, fecha_actualizacion=None):
        """
        Inicializa un objeto Usuario
        """
        self.id_incremental = id_incremental
        self.telegram_id = telegram_id
        self.telegram_username = telegram_username or "Sin username"
        self.nombre = nombre
        self.apellidos = apellidos
        self.telefono = telefono
        self.direccion = direccion
        self.email = email or None
        self.datos_completos = datos_completos
        self.fecha_creacion = fecha_creacion or datetime.now()
        self.fecha_actualizacion = fecha_actualizacion or datetime.now()
    
    def __str__(self):
        return f"{self.nombre} {self.apellidos} (@{self.telegram_username})"
    
    def to_dict(self):
        """
        Convierte el usuario a diccionario para fácil manejo
        """
        return {
            'id': self.id_incremental,
            'telegram_id': self.telegram_id,
            'telegram_username': self.telegram_username or 'Sin username',
            'nombre': self.nombre,
            'apellidos': self.apellidos,
            'telefono': self.telefono,
            'direccion': self.direccion,
            'email': self.email or 'No proporcionado',
            'datos_completos': self.datos_completos,
            'fecha_creacion': self.fecha_creacion.strftime('%Y-%m-%d %H:%M:%S') if isinstance(self.fecha_creacion, datetime) else str(self.fecha_creacion),
            'fecha_actualizacion': self.fecha_actualizacion.strftime('%Y-%m-%d %H:%M:%S') if isinstance(self.fecha_actualizacion, datetime) else str(self.fecha_actualizacion),
        }
    
    @staticmethod
    def from_dict(data):
        """
        Crea un objeto Usuario desde un diccionario
        """
        return Usuario(
            telegram_id=data.get('telegram_id'),
            telegram_username=data.get('telegram_username', ''),
            nombre=data.get('nombre', ''),
            apellidos=data.get('apellidos', ''),
            telefono=data.get('telefono', ''),
            direccion=data.get('direccion', ''),
            email=data.get('email'),
            datos_completos=data.get('datos_completos', False),
            id_incremental=data.get('id'),
            fecha_creacion=data.get('fecha_creacion'),
            fecha_actualizacion=data.get('fecha_actualizacion')
        )