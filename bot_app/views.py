"""
Vistas del Dashboard Web
Muestra usuarios capturados desde Google Sheets
"""
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .sheets_manager import SheetsManager
import json


def dashboard(request):
    """Vista principal del dashboard"""
    sheets_manager = SheetsManager()
    usuarios = sheets_manager.obtener_todos_usuarios()
    
    # Calcular estadísticas
    total_usuarios = len(usuarios)
    usuarios_completos = sum(1 for u in usuarios if u.get('datos_completos'))
    usuarios_pendientes = total_usuarios - usuarios_completos
    
    # Obtener ID de la hoja para el botón de Google Sheets
    sheet_id = sheets_manager.sheet.id
    
    context = {
        'usuarios': usuarios,
        'total_usuarios': total_usuarios,
        'usuarios_completos': usuarios_completos,
        'usuarios_pendientes': usuarios_pendientes,
        'sheet_id': sheet_id,
    }
    
    return render(request, 'bot_app/dashboard.html', context)


@csrf_exempt
def editar_usuario(request):
    """Edita un usuario en Google Sheets"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            telegram_id = data.get('telegram_id')
            
            if not telegram_id:
                return JsonResponse({'success': False, 'error': 'telegram_id no proporcionado'})
            
            sheets_manager = SheetsManager()
            
            # Obtener usuario actual
            usuario = sheets_manager.obtener_usuario_por_telegram_id(telegram_id)
            
            if not usuario:
                return JsonResponse({'success': False, 'error': 'Usuario no encontrado'})
            
            # Actualizar datos (incluyendo el checkbox de datos_completos)
            usuario['nombre'] = data.get('nombre', '')
            usuario['apellidos'] = data.get('apellidos', '')
            usuario['telefono'] = data.get('telefono', '')
            usuario['direccion'] = data.get('direccion', '')
            usuario['email'] = data.get('email', '')
            usuario['datos_completos'] = data.get('datos_completos', False)
            
            # Guardar en Sheets
            success = sheets_manager.agregar_usuario(usuario)
            
            if success:
                return JsonResponse({'success': True})
            else:
                return JsonResponse({'success': False, 'error': 'Error al guardar en Google Sheets'})
                
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'JSON inválido'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})


@csrf_exempt
def eliminar_usuario(request):
    """Elimina un usuario de Google Sheets"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            usuario_id = data.get('usuario_id')
            
            if not usuario_id:
                return JsonResponse({'success': False, 'error': 'usuario_id no proporcionado'})
            
            sheets_manager = SheetsManager()
            success = sheets_manager.eliminar_usuario(usuario_id)
            
            if success:
                return JsonResponse({'success': True})
            else:
                return JsonResponse({'success': False, 'error': 'Usuario no encontrado'})
                
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'JSON inválido'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})