"""
Gestor de archivos Excel - SISTEMA PRINCIPAL DE ALMACENAMIENTO
Este es el ÚNICO lugar donde se guardan los datos (no hay base de datos SQL)
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from django.conf import settings
import os
from datetime import datetime


class ExcelManager:
    """
    Gestiona la creación y actualización del archivo Excel
    ESTE ES EL SISTEMA DE ALMACENAMIENTO PRINCIPAL
    """
    
    def __init__(self):
        """Inicializa el gestor con la ruta del archivo Excel"""
        self.file_path = settings.EXCEL_FILE_PATH
        self.crear_excel_si_no_existe()
    
    def crear_excel_si_no_existe(self):
        """
        Crea el archivo Excel con encabezados si no existe
        """
        if not os.path.exists(self.file_path):
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Usuarios Capturados"
            
            # Definir encabezados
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
            
            # Escribir encabezados con estilo
            for col, encabezado in enumerate(encabezados, start=1):
                cell = ws.cell(row=1, column=col, value=encabezado)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                cell.alignment = Alignment(horizontal="center", vertical="center")
            
            # Ajustar anchos de columna
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 15
            ws.column_dimensions['C'].width = 20
            ws.column_dimensions['D'].width = 20
            ws.column_dimensions['E'].width = 25
            ws.column_dimensions['F'].width = 15
            ws.column_dimensions['G'].width = 40
            ws.column_dimensions['H'].width = 30
            ws.column_dimensions['I'].width = 15
            ws.column_dimensions['J'].width = 20
            ws.column_dimensions['K'].width = 20
            
            wb.save(self.file_path)
            print(f"✅ Archivo Excel creado: {self.file_path}")
    
    def obtener_siguiente_id(self):
        """
        Obtiene el siguiente ID incremental disponible
        """
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        max_id = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] and isinstance(row[0], int):
                max_id = max(max_id, row[0])
        
        wb.close()
        return max_id + 1
    
    def obtener_usuario_por_telegram_id(self, telegram_id):
        """
        Busca un usuario por su Telegram ID
        
        Returns:
            dict con los datos del usuario o None si no existe
        """
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[1] == telegram_id:  # Columna B = Telegram ID
                usuario = {
                    'id': row[0],
                    'telegram_id': row[1],
                    'telegram_username': row[2] or 'Sin username',
                    'nombre': row[3] or '',
                    'apellidos': row[4] or '',
                    'telefono': row[5] or '',
                    'direccion': row[6] or '',
                    'email': row[7] or None,
                    'datos_completos': row[8] == 'Sí',
                    'fecha_creacion': row[9],
                    'fecha_actualizacion': row[10],
                }
                wb.close()
                return usuario
        
        wb.close()
        return None
    
    def obtener_todos_usuarios(self):
        """
        Obtiene todos los usuarios del Excel
        
        Returns:
            lista de diccionarios con datos de usuarios
        """
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        usuarios = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0]:  # Si tiene ID
                usuario = {
                    'id': row[0],
                    'telegram_id': row[1],
                    'telegram_username': row[2] or 'Sin username',
                    'nombre': row[3] or '',
                    'apellidos': row[4] or '',
                    'telefono': row[5] or '',
                    'direccion': row[6] or '',
                    'email': row[7] or None,
                    'datos_completos': row[8] == 'Sí',
                    'fecha_creacion': row[9],
                    'fecha_actualizacion': row[10],
                }
                usuarios.append(usuario)
        
        wb.close()
        return usuarios
    
    def agregar_usuario(self, usuario_dict):
        """
        Agrega o actualiza un usuario en el Excel
        
        Args:
            usuario_dict: diccionario con los datos del usuario
        """
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        # Verificar si el usuario ya existe (por telegram_id)
        telegram_id = usuario_dict.get('telegram_id')
        usuario_existente = False
        fila_actualizar = None
        
        for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
            if row[1].value == telegram_id:  # Columna B = Telegram ID
                usuario_existente = True
                fila_actualizar = row_num
                break
        
        # Actualizar fecha de actualización
        usuario_dict['fecha_actualizacion'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        if usuario_existente:
            # Actualizar fila existente
            self._actualizar_fila(ws, fila_actualizar, usuario_dict)
            print(f"📝 Usuario actualizado en Excel: {usuario_dict.get('nombre')}")
        else:
            # Asignar ID si no tiene
            if not usuario_dict.get('id'):
                usuario_dict['id'] = self.obtener_siguiente_id()
            
            # Asignar fecha de creación si no tiene
            if not usuario_dict.get('fecha_creacion'):
                usuario_dict['fecha_creacion'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Agregar nueva fila
            nueva_fila = [
                usuario_dict.get('id'),
                usuario_dict.get('telegram_id'),
                usuario_dict.get('telegram_username'),
                usuario_dict.get('nombre'),
                usuario_dict.get('apellidos'),
                usuario_dict.get('telefono'),
                usuario_dict.get('direccion'),
                usuario_dict.get('email'),
                'Sí' if usuario_dict.get('datos_completos') else 'No',
                usuario_dict.get('fecha_creacion'),
                usuario_dict.get('fecha_actualizacion'),
            ]
            ws.append(nueva_fila)
            print(f"✅ Usuario agregado a Excel: {usuario_dict.get('nombre')}")
        
        wb.save(self.file_path)
        wb.close()
    
    def _actualizar_fila(self, ws, fila, usuario_dict):
        """
        Actualiza una fila existente del Excel
        """
        ws.cell(row=fila, column=1, value=usuario_dict.get('id'))
        ws.cell(row=fila, column=2, value=usuario_dict.get('telegram_id'))
        ws.cell(row=fila, column=3, value=usuario_dict.get('telegram_username'))
        ws.cell(row=fila, column=4, value=usuario_dict.get('nombre'))
        ws.cell(row=fila, column=5, value=usuario_dict.get('apellidos'))
        ws.cell(row=fila, column=6, value=usuario_dict.get('telefono'))
        ws.cell(row=fila, column=7, value=usuario_dict.get('direccion'))
        ws.cell(row=fila, column=8, value=usuario_dict.get('email'))
        ws.cell(row=fila, column=9, value='Sí' if usuario_dict.get('datos_completos') else 'No')
        ws.cell(row=fila, column=10, value=usuario_dict.get('fecha_creacion'))
        ws.cell(row=fila, column=11, value=usuario_dict.get('fecha_actualizacion'))
    
    def eliminar_usuario(self, usuario_id):
        """
        Elimina un usuario del Excel por su ID
        
        Args:
            usuario_id: ID incremental del usuario
            
        Returns:
            bool: True si se eliminó, False si no se encontró
        """
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
            if row[0].value == usuario_id:  # Columna A = ID
                ws.delete_rows(row_num)
                wb.save(self.file_path)
                wb.close()
                print(f"🗑️ Usuario con ID {usuario_id} eliminado del Excel")
                return True
        
        wb.close()
        return False