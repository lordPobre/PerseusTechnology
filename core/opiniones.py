"""
Opiniones de clientes de Sentinel XO (/api/opiniones/).

Las manda el servidor de Sentinel cuando el cliente autorizó mostrarla y Perseus la aprobó, y las quita cuando el cliente
retira su permiso. Cada mensaje viene firmado con SENTINEL_REVIEWS_KEY (HMAC-SHA256 del cuerpo, en la cabecera X-Firma):
sin esa clave nadie puede publicar ni borrar nada. El otro lado es core/opinions.py del repositorio de Sentinel XO.
"""
import hashlib
import hmac
import json
import time
import uuid
from datetime import date

from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Opinion

VIGENCIA = 300            # segundos: un mensaje copiado no sirve después
MAX_CUERPO = 8192
EN_LA_PAGINA = 3


def para_mostrar():
    return list(Opinion.objects.all()[:EN_LA_PAGINA])


def _no(estado, motivo):
    return JsonResponse({'error': motivo}, status=estado)


@csrf_exempt                # no viene de un navegador: la firma hace de permiso
@require_POST
def recibir(request):
    clave = settings.SENTINEL_REVIEWS_KEY
    if not clave:
        return _no(503, 'Falta SENTINEL_REVIEWS_KEY.')
    if int(request.headers.get('Content-Length') or 0) > MAX_CUERPO:
        return _no(413, 'Mensaje demasiado largo.')
    cuerpo = request.body
    firma = hmac.new(clave.encode(), cuerpo, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(firma.encode(), request.headers.get('X-Firma', '').encode()):
        return _no(403, 'Firma inválida.')
    try:
        datos = json.loads(cuerpo)
        pk, accion, hora = uuid.UUID(str(datos['id'])), datos['accion'], int(datos['hora'])
        desde = date.fromisoformat(datos['desde']) if datos.get('desde') else None
    except (ValueError, KeyError, TypeError):
        return _no(400, 'Mensaje mal formado.')
    if abs(time.time() - hora) > VIGENCIA:
        return _no(403, 'Mensaje vencido.')
    if accion == 'quitar':
        Opinion.objects.filter(pk=pk).delete()
        return JsonResponse({'ok': True})
    texto, quien = str(datos.get('texto', '')).strip()[:400], str(datos.get('firma', '')).strip()[:300]
    if accion != 'mostrar' or not texto or not quien:
        return _no(400, 'Mensaje mal formado.')
    Opinion.objects.update_or_create(pk=pk, defaults={'texto': texto, 'firma': quien, 'desde': desde, 'mostrada': timezone.now()})
    return JsonResponse({'ok': True})
