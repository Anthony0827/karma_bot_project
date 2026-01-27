"""
Vistas de la aplicación web
Gestiona el dashboard para visualizar y editar usuarios
DATOS: Leídos y escritos en Excel (NO en base de datos SQL)
"""
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from .excel_manager import ExcelManager
import json


def dashboard(request):
    """
    Vista principal del dashboard
    Muestra todos los usuarios capturados en una tabla interactiva
    Lee datos del archivo Excel
    """
    excel_manager = ExcelManager()
    usuarios = excel_manager.obtener_todos_usuarios()
    
    # Calcular estadísticas
    total_usuarios = len(usuarios)
    usuarios_completos = sum(1 for u in usuarios if u.get('datos_completos'))
    usuarios_pendientes = total_usuarios - usuarios_completos
    
    contexto = {
        'usuarios': usuarios,
        'total_usuarios': total_usuarios,
        'usuarios_completos': usuarios_completos,
        'usuarios_pendientes': usuarios_pendientes,
    }
    
    return render(request, 'bot_app/dashboard.html', contexto)


@require_http_methods(["POST"])
def editar_usuario(request, usuario_id):
    """
    Edita los datos de un usuario existente en el Excel
    
    Args:
        usuario_id: ID del usuario a editar
        
    Returns:
        JsonResponse con el resultado de la operación
    """
    try:
        excel_manager = ExcelManager()
        
        # Obtener datos del POST
        data = json.loads(request.body)
        
        # Buscar el usuario en Excel
        usuarios = excel_manager.obtener_todos_usuarios()
        usuario = next((u for u in usuarios if u['id'] == usuario_id), None)
        
        if not usuario:
            return JsonResponse({
                'success': False,
                'message': 'Usuario no encontrado'
            }, status=404)
        
        # Actualizar campos
        usuario['nombre'] = data.get('nombre', usuario['nombre'])
        usuario['apellidos'] = data.get('apellidos', usuario['apellidos'])
        usuario['telefono'] = data.get('telefono', usuario['telefono'])
        usuario['direccion'] = data.get('direccion', usuario['direccion'])
        usuario['email'] = data.get('email', usuario['email']) or None
        
        # Guardar en Excel
        excel_manager.agregar_usuario(usuario)
        
        return JsonResponse({
            'success': True,
            'message': 'Usuario actualizado correctamente',
            'usuario': usuario
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error al actualizar: {str(e)}'
        }, status=400)


@require_http_methods(["POST"])
def eliminar_usuario(request, usuario_id):
    """
    Elimina un usuario del Excel
    
    Args:
        usuario_id: ID del usuario a eliminar
        
    Returns:
        JsonResponse con el resultado
    """
    try:
        excel_manager = ExcelManager()
        
        # Buscar usuario para obtener su username antes de eliminarlo
        usuarios = excel_manager.obtener_todos_usuarios()
        usuario = next((u for u in usuarios if u['id'] == usuario_id), None)
        
        if not usuario:
            return JsonResponse({
                'success': False,
                'message': 'Usuario no encontrado'
            }, status=404)
        
        telegram_username = usuario.get('telegram_username', 'usuario')
        
        # Eliminar del Excel
        excel_manager.eliminar_usuario(usuario_id)
        
        return JsonResponse({
            'success': True,
            'message': f'Usuario @{telegram_username} eliminado correctamente'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Error al eliminar: {str(e)}'
        }, status=400)


def exportar_excel(request):
    """
    Descarga el archivo Excel con todos los usuarios
    """
    excel_manager = ExcelManager()
    
    # Leer el archivo y devolverlo como descarga
    with open(excel_manager.file_path, 'rb') as excel_file:
        response = HttpResponse(
            excel_file.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="usuarios_karma.xlsx"'
        return response


def obtener_usuario(request, usuario_id):
    """
    Obtiene los datos de un usuario en formato JSON
    Útil para cargar datos en modales de edición
    
    Args:
        usuario_id: ID del usuario
        
    Returns:
        JsonResponse con los datos del usuario
    """
    try:
        excel_manager = ExcelManager()
        usuarios = excel_manager.obtener_todos_usuarios()
        usuario = next((u for u in usuarios if u['id'] == usuario_id), None)
        
        if not usuario:
            return JsonResponse({
                'success': False,
                'message': 'Usuario no encontrado'
            }, status=404)
        
        return JsonResponse({
            'success': True,
            'usuario': usuario
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=404)