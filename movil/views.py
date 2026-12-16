"""
SGR Móvil (v3.2, Guía PI Ev. 4): registro y seguimiento de compromisos del
Tubo y carga de evidencias desde el teléfono.

Reglas (las mismas del sitio web, se reutilizan sus funciones):
- Funcionario y Delegado ven el Tubo de su delegación; Coordinador,
  Administrador y Verificador ven todos (filtrar_compromisos).
- Cambian el estado y adjuntan evidencias el responsable, el Delegado de la
  delegación o el Administrador (_puede_actualizar).
- Cada cambio y cada evidencia queda en el historial del compromiso.
"""
import datetime

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q, Value
from django.db.models.functions import Replace
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import cache_control

from comun.vistas import paginar
from cuentas.perfiles import ADMINISTRADOR, filtrar_compromisos, perfil_de, rol_de
from gestion.forms import CambioEstadoCompromisoForm, CompromisoForm, EvidenciaCompromisoForm
from gestion.models import Compromiso, EvidenciaCompromiso
from gestion.services import adjuntar_evidencia_compromiso
from gestion.views_agenda import _compromiso_visible, _es_jefe, _puede_actualizar

FILTROS = [
    ('abiertos', 'Abiertos'),
    ('vencidos', 'Vencidos'),
    ('proximos', 'Por vencer'),
    ('realizados', 'Realizados'),
]


def _filtrar(consulta, situacion, hoy):
    abiertos = consulta.exclude(estado=Compromiso.Estado.REALIZADO)
    if situacion == 'vencidos':
        return abiertos.filter(fecha_compromiso__lt=hoy)
    if situacion == 'proximos':
        dias = getattr(settings, 'SGR_DIAS_AVISO_COMPROMISO', 3)
        return abiertos.filter(fecha_compromiso__range=(hoy, hoy + datetime.timedelta(days=dias)))
    if situacion == 'realizados':
        return consulta.filter(estado=Compromiso.Estado.REALIZADO).order_by('-fecha_cierre', '-codigo')
    return abiertos


@permission_required('gestion.view_compromiso', raise_exception=True)
def inicio(request):
    """Lista de compromisos: los míos (por defecto) o los de todo el equipo."""
    perfil = perfil_de(request.user)
    hoy = timezone.localdate()
    base = filtrar_compromisos(request.user, Compromiso.objects.select_related('responsable', 'delegacion'))
    ver = request.GET.get('ver', 'mios' if perfil else 'equipo')
    if ver == 'mios' and perfil is not None:
        base = base.filter(responsable=perfil)
    else:
        ver = 'equipo'
    situacion = request.GET.get('situacion', 'abiertos')
    if situacion not in dict(FILTROS):
        situacion = 'abiertos'
    compromisos = _filtrar(base, situacion, hoy)
    texto = request.GET.get('q', '').strip()
    if texto:
        compromisos = compromisos.annotate(rut_plano=Replace('rut_solicitante', Value('.'), Value(''))).filter(
            Q(codigo__icontains=texto) | Q(solicitante__icontains=texto) | Q(descripcion__icontains=texto)
            | Q(territorio__icontains=texto) | Q(rut_plano__icontains=texto.replace('.', '')))
    pagina, parametros = paginar(request, compromisos, por_pagina=20)
    filtros = [(clave, nombre, _filtrar(base, clave, hoy).count()) for clave, nombre in FILTROS]
    return render(request, 'movil/inicio.html', {
        'compromisos': pagina.object_list, 'pagina': pagina, 'parametros': parametros,
        'ver': ver, 'seccion': ver, 'situacion': situacion, 'texto': texto, 'filtros': filtros,
        'tiene_perfil': perfil is not None,
        'puede_crear': request.user.has_perm('gestion.add_compromiso')
        and (perfil is not None or rol_de(request.user) == ADMINISTRADOR),
    })


@permission_required('gestion.view_compromiso', raise_exception=True)
def compromiso(request, pk):
    """Ficha del compromiso: seguimiento (cambio de estado con observación),
    evidencias (cámara o galería) e historial."""
    compromiso = _compromiso_visible(request, pk)
    puede_actualizar = _puede_actualizar(request.user, compromiso)
    es_jefe = _es_jefe(request.user, compromiso)
    estado_form = None
    if puede_actualizar and compromiso.estados_siguientes(es_jefe):
        estado_form = CambioEstadoCompromisoForm(compromiso=compromiso, puede_reabrir=es_jefe)
    evidencia_form = EvidenciaCompromisoForm() if puede_actualizar else None

    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'estado' and estado_form is not None:
            estado_form = CambioEstadoCompromisoForm(request.POST, compromiso=compromiso, puede_reabrir=es_jefe)
            if estado_form.is_valid():
                try:
                    compromiso.cambiar_estado(estado_form.cleaned_data['estado'], request.user,
                                              estado_form.cleaned_data['observacion'], puede_reabrir=es_jefe)
                except ValidationError as error:
                    messages.error(request, ' '.join(error.messages))
                else:
                    messages.success(request, f'{compromiso.codigo} pasó a "{compromiso.estado}".')
                    return redirect('movil:compromiso', pk=compromiso.pk)
        elif accion == 'evidencia' and evidencia_form is not None:
            evidencia_form = EvidenciaCompromisoForm(request.POST, request.FILES)
            if evidencia_form.is_valid():
                try:
                    adjuntar_evidencia_compromiso(compromiso, evidencia_form.cleaned_data['archivo'], request.user,
                                                  evidencia_form.cleaned_data['descripcion'],
                                                  origen=EvidenciaCompromiso.Origen.MOVIL)
                except ValidationError as error:
                    evidencia_form.add_error('archivo', ' '.join(error.messages))
                else:
                    messages.success(request, 'Evidencia adjunta. Ya la ve todo el equipo.')
                    return redirect('movil:compromiso', pk=compromiso.pk)
        else:
            raise PermissionDenied('No tiene permiso para esta acción.')

    return render(request, 'movil/compromiso.html', {
        'compromiso': compromiso, 'seccion': 'detalle',
        'estado_form': estado_form,
        'evidencia_form': evidencia_form,
        'evidencias': compromiso.evidencias.select_related('subida_por'),
        'cambios': compromiso.cambios.select_related('autor')[:20],
        'max_mb': getattr(settings, 'SGR_EVIDENCIA_MAX_MB', 5),
    })


@permission_required('gestion.add_compromiso', raise_exception=True)
def compromiso_nuevo(request):
    """Registro de un compromiso en terreno (mismo formulario del sitio web)."""
    perfil = perfil_de(request.user)
    if perfil is None and rol_de(request.user) != ADMINISTRADOR:
        raise PermissionDenied('Su cuenta no está asociada a una delegación.')
    delegacion = perfil.delegacion if perfil else None
    if request.method == 'POST':
        form = CompromisoForm(request.POST, delegacion=delegacion)
        if form.is_valid():
            nuevo = form.save(commit=False)
            nuevo.creado_por = request.user
            nuevo.save()
            messages.success(request, f'Compromiso {nuevo.codigo} agregado al Tubo.')
            return redirect('movil:compromiso', pk=nuevo.pk)
    else:
        form = CompromisoForm(delegacion=delegacion, initial={
            'responsable': perfil.pk if perfil else None,
            'fecha_compromiso': timezone.localdate() + datetime.timedelta(days=7)})
    return render(request, 'movil/compromiso_nuevo.html', {'form': form, 'seccion': 'nuevo'})


# ---------------------------------------------------------------------------
# Aplicación instalable (PWA)
# ---------------------------------------------------------------------------
@cache_control(max_age=3600, public=True)
def manifest(request):
    datos = {
        'name': 'SGR Móvil · Municipalidad de La Serena',
        'short_name': 'SGR Móvil',
        'description': 'Tubo de compromisos y evidencias del Sistema de Gestión de Resultados.',
        'id': reverse('movil:inicio'),
        'start_url': reverse('movil:inicio') + '?origen=app',
        'scope': reverse('movil:inicio'),
        'display': 'standalone',
        'orientation': 'portrait',
        'lang': 'es-CL',
        'background_color': '#ffffff',
        'theme_color': '#920000',
        'icons': [
            {'src': static('movil/icono-192.png'), 'sizes': '192x192', 'type': 'image/png'},
            {'src': static('movil/icono-512.png'), 'sizes': '512x512', 'type': 'image/png'},
            {'src': static('movil/icono-maskable-512.png'), 'sizes': '512x512', 'type': 'image/png',
             'purpose': 'maskable'},
        ],
    }
    return JsonResponse(datos, content_type='application/manifest+json', json_dumps_params={'ensure_ascii': False})


def service_worker(request):
    """El service worker se entrega desde /movil/ para que su alcance sea la
    aplicación móvil. Guarda en el teléfono solo archivos estáticos y la
    pantalla "sin conexión"; las páginas con datos no se guardan."""
    archivos = [reverse('movil:sin_conexion'), static('css/bootstrap.min.css'), static('movil/movil.css'),
                static('movil/movil.js'), static('movil/icono-192.png')]
    contenido = render(request, 'movil/sw.js', {
        'version': settings.SGR_VERSION, 'archivos': archivos,
        'sin_conexion': reverse('movil:sin_conexion'), 'estaticos': '/' + settings.STATIC_URL.lstrip('/'),
    }).content
    respuesta = HttpResponse(contenido, content_type='application/javascript; charset=utf-8')
    respuesta['Cache-Control'] = 'no-cache'
    respuesta['Service-Worker-Allowed'] = reverse('movil:inicio')
    return respuesta


@cache_control(max_age=3600, public=True)
def sin_conexion(request):
    return render(request, 'movil/sin_conexion.html')
