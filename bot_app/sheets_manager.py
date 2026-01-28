"""
Google Sheets Manager
Gestiona almacenamiento en Google Sheets
"""
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from django.conf import settings
from datetime import datetime
import os


class SheetsManager:
    """
    Gestiona operaciones con Google Sheets
    """
    
    def __init__(self):
        # Configurar credenciales
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        
        creds_file = os.path.join(settings.BASE_DIR, settings.GOOGLE_CREDENTIALS_FILE)
        credentials = ServiceAccountCredentials.from_json_keyfile_name(creds_file, scope)
        
        # Conectar a Google Sheets
        self.client = gspread.authorize(credentials)
        self.sheet = self.client.open_by_key(settings.GOOGLE_SHEET_ID).sheet1
        
        # Crear encabezados si no existen
        self._inicializar_hoja()
    
    def _inicializar_hoja(self):
        """Crea encabezados si la hoja está vacía"""
        try:
            first_row = self.sheet.row_values(1)
            if not first_row:
                encabezados = [
                    'ID',
                    'Telegram ID',
                    'Usuario Telegram',
                    'Nombre',
                    'Apellidos',
                    'Teléfono',
                    'Dirección',
                    'Email',
                    'Datos Completos',
                    'Fecha Creación',
                    'Última Actualización'
                ]
                self.sheet.append_row(encabezados)
                print("✅ Encabezados creados en Google Sheets")
        except Exception as e:
            print(f"Error inicializando hoja: {e}")
    
    def obtener_siguiente_id(self):
        """Obtiene el siguiente ID incremental"""
        try:
            all_records = self.sheet.get_all_records()
            if not all_records:
                return 1
            
            ids = [int(record['ID']) for record in all_records if record.get('ID')]
            return max(ids) + 1 if ids else 1
        except Exception as e:
            print(f"Error obteniendo ID: {e}")
            return 1
    
    def obtener_usuario_por_telegram_id(self, telegram_id):
        """Busca usuario por Telegram ID"""
        try:
            all_records = self.sheet.get_all_records()
            
            for record in all_records:
                if str(record.get('Telegram ID')) == str(telegram_id):
                    return {
                        'id_incremental': record.get('ID'),
                        'telegram_id': record.get('Telegram ID'),
                        'telegram_username': record.get('Usuario Telegram'),
                        'nombre': record.get('Nombre'),
                        'apellidos': record.get('Apellidos'),
                        'telefono': record.get('Teléfono'),
                        'direccion': record.get('Dirección'),
                        'email': record.get('Email'),
                        'datos_completos': record.get('Datos Completos') == 'Sí',
                        'fecha_creacion': record.get('Fecha Creación'),
                        'fecha_actualizacion': record.get('Última Actualización')
                    }
            
            return None
        except Exception as e:
            print(f"Error buscando usuario: {e}")
            return None
    
    def obtener_todos_usuarios(self):
        """Obtiene todos los usuarios"""
        try:
            all_records = self.sheet.get_all_records()
            usuarios = []
            
            for record in all_records:
                usuarios.append({
                    'id_incremental': record.get('ID'),
                    'telegram_id': record.get('Telegram ID'),
                    'telegram_username': record.get('Usuario Telegram'),
                    'nombre': record.get('Nombre'),
                    'apellidos': record.get('Apellidos'),
                    'telefono': record.get('Teléfono'),
                    'direccion': record.get('Dirección'),
                    'email': record.get('Email'),
                    'datos_completos': record.get('Datos Completos') == 'Sí',
                    'fecha_creacion': record.get('Fecha Creación'),
                    'fecha_actualizacion': record.get('Última Actualización')
                })
            
            return usuarios
        except Exception as e:
            print(f"Error obteniendo usuarios: {e}")
            return []
    
    def agregar_usuario(self, usuario_dict):
        """Agrega o actualiza usuario"""
        try:
            telegram_id = usuario_dict.get('telegram_id')
            
            # Buscar si existe
            all_records = self.sheet.get_all_records()
            fila_existente = None
            
            for idx, record in enumerate(all_records, start=2):
                if str(record.get('Telegram ID')) == str(telegram_id):
                    fila_existente = idx
                    break
            
            # Preparar datos
            datos_completos = 'Sí' if usuario_dict.get('datos_completos') else 'No'
            fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            if fila_existente:
                # Actualizar fila existente
                self.sheet.update(f'D{fila_existente}', [[usuario_dict.get('nombre', '')]])
                self.sheet.update(f'E{fila_existente}', [[usuario_dict.get('apellidos', '')]])
                self.sheet.update(f'F{fila_existente}', [[usuario_dict.get('telefono', '')]])
                self.sheet.update(f'G{fila_existente}', [[usuario_dict.get('direccion', '')]])
                self.sheet.update(f'H{fila_existente}', [[usuario_dict.get('email', '')]])
                self.sheet.update(f'I{fila_existente}', [[datos_completos]])
                self.sheet.update(f'K{fila_existente}', [[fecha_actual]])
                
                print(f"✅ Usuario actualizado en fila {fila_existente}")
            else:
                # Agregar nueva fila
                id_incremental = self.obtener_siguiente_id()
                
                nueva_fila = [
                    id_incremental,
                    usuario_dict.get('telegram_id'),
                    usuario_dict.get('telegram_username', ''),
                    usuario_dict.get('nombre', ''),
                    usuario_dict.get('apellidos', ''),
                    usuario_dict.get('telefono', ''),
                    usuario_dict.get('direccion', ''),
                    usuario_dict.get('email', ''),
                    datos_completos,
                    fecha_actual,
                    fecha_actual
                ]
                
                self.sheet.append_row(nueva_fila)
                print(f"✅ Usuario agregado con ID {id_incremental}")
            
            return True
        except Exception as e:
            print(f"❌ Error guardando usuario: {e}")
            return False
    
    def eliminar_usuario(self, usuario_id):
        """Elimina usuario por ID"""
        try:
            all_records = self.sheet.get_all_records()
            
            for idx, record in enumerate(all_records, start=2):
                if str(record.get('ID')) == str(usuario_id):
                    self.sheet.delete_rows(idx)
                    print(f"✅ Usuario {usuario_id} eliminado")
                    return True
            
            return False
        except Exception as e:
            print(f"❌ Error eliminando usuario: {e}")
            return False