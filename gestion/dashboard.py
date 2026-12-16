"""v3.0 (Guía PI Ev. 3): dashboard con filtros y gráficos.

Muestra avance, cumplimiento y semáforo por funcionario y por delegación,
estado de los compromisos del Tubo, carga de trabajo y tendencia semanal.
v3.1: más información (observación de la Municipalidad): indicadores de
verificación, gestiones sociales y cartas; registros por ítem y por tipo de
atención; detalle por funcionario (último registro, pendientes, compromisos)
y por delegación; compromisos por vencer y últimos registros. Los conteos se
hacen con consultas agrupadas para que el tiempo no crezca con los datos.
Cada rol ve su ámbito: el Funcionario lo suyo, el Delegado su delegación y
el Coordinador, el Administrador y el Verificador todas.
"""
import datetime

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Max, Q
from django.db.models.functions import TruncWeek
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date

from cuentas.perfiles import (
    DELEGADO, FUNCIONARIO, filtrar_actividades, filtrar_compromisos, filtrar_por_delegacion, perfil_de, rol_de,
    ve_todo,
)
from delegaciones.models import Delegacion
from organizacion.models import Funcionario, Periodo

from .alertas import periodo_elegido
from .indicadores import cumplimiento_delegacion, cumplimiento_funcionario, porcentaje_esperado
from .models import Actividad, Carta, Compromiso

COLORES = {'verde': '#2B7A66', 'ambar': '#E0A93E', 'rojo': '#B42318', 'gris': '#9C8F94'}


@login_required
def dashboard(request):
    usuario = request.user
    rol, perfil = rol_de(usuario), perfil_de(usuario)
    periodo = periodo_elegido(request)
    filtros = {}

    # ----------------------------------------------------------- ámbito y filtros
    delegaciones = Delegacion.objects.filter(activa=True)
    if not ve_todo(usuario):
        delegaciones = delegaciones.filter(pk=perfil.delegacion_id) if perfil else delegaciones.none()
    valor = request.GET.get('delegacion', '')
    if valor.isdigit() and delegaciones.filter(pk=int(valor)).exists():
        delegaciones = delegaciones.filter(pk=int(valor))
        filtros['delegacion'] = valor

    funcionarios = Funcionario.objects.filter(activo=True, rol='Funcionario', delegacion__in=delegaciones)
    if rol == FUNCIONARIO and perfil:
        funcionarios = funcionarios.filter(pk=perfil.pk)
    valor = request.GET.get('funcionario', '')
    if valor.isdigit() and funcionarios.filter(pk=int(valor)).exists():
        funcionarios = funcionarios.filter(pk=int(valor))
        filtros['funcionario'] = valor
    funcionarios = list(funcionarios.select_related('cargo', 'delegacion').order_by('nombre'))

    desde = parse_date(request.GET.get('desde', '') or '') or (periodo.fecha_inicio if periodo else None)
    hasta = parse_date(request.GET.get('hasta', '') or '') or (periodo.fecha_fin if periodo else None)
    if request.GET.get('desde'):
        filtros['desde'] = desde.isoformat()
    if request.GET.get('hasta'):
        filtros['hasta'] = hasta.isoformat()

    registros = filtrar_actividades(usuario, Actividad.objects.all()).filter(
        delegacion__in=delegaciones, funcionario__in=funcionarios)
    if desde:
        registros = registros.filter(fecha__gte=desde)
    if hasta:
        registros = registros.filter(fecha__lte=hasta)
    estado = request.GET.get('validacion', '')
    if estado in Actividad.EstadoValidacion.values:
        registros = registros.filter(estado_validacion=estado)
        filtros['validacion'] = estado

    # --------------------------------------------------------------- cálculos
    resultados = [cumplimiento_funcionario(f, periodo) for f in funcionarios]
    por_funcionario = {
        'etiquetas': [r.funcionario.nombre for r in resultados],
        'valores': [r.cumplimiento for r in resultados],
        'colores': [COLORES.get(r.color, COLORES['gris']) for r in resultados],
        'esperado': porcentaje_esperado(periodo) if periodo else 0,
    }
    por_delegacion = {'etiquetas': [], 'valores': [], 'colores': []}
    if rol not in (FUNCIONARIO, DELEGADO):
        # v3.1: sin filtro de funcionario se reutilizan los resultados ya calculados.
        por_id = {}
        for r in resultados:
            por_id.setdefault(r.funcionario.delegacion_id, []).append(r)
        for d in delegaciones:
            reutilizar = por_id.get(d.pk, []) if 'funcionario' not in filtros else None
            porcentaje, color, _ = cumplimiento_delegacion(d, periodo, detalle=reutilizar)
            por_delegacion['etiquetas'].append(d.nombre)
            por_delegacion['valores'].append(porcentaje)
            por_delegacion['colores'].append(COLORES.get(color, COLORES['gris']))

    carga = list(registros.values('funcionario__nombre').annotate(
        actividades=Count('id', filter=Q(clase=Actividad.Clase.ACTIVIDAD)),
        sociales=Count('id', filter=Q(clase=Actividad.Clase.SOCIAL)),
    ).order_by('funcionario__nombre'))
    validacion = {e.label: n for e, n in zip(Actividad.EstadoValidacion,
                                             _contar(registros, 'estado_validacion', Actividad.EstadoValidacion))}

    semanas = list(registros.filter(estado_validacion=Actividad.EstadoValidacion.VALIDADA)
                   .annotate(semana=TruncWeek('fecha')).values('semana').annotate(total=Count('id')).order_by('semana'))
    todas = list(registros.annotate(semana=TruncWeek('fecha')).values('semana').annotate(total=Count('id'))
                 .order_by('semana'))
    etiquetas_semana = sorted({_fecha(s['semana']) for s in todas})
    aprobadas = {_fecha(s['semana']): s['total'] for s in semanas}
    ingresadas = {_fecha(s['semana']): s['total'] for s in todas}
    tendencia = {
        'etiquetas': [f'Sem. {d:%d/%m}' for d in etiquetas_semana],
        'ingresados': [ingresadas.get(d, 0) for d in etiquetas_semana],
        'aprobados': [aprobadas.get(d, 0) for d in etiquetas_semana],
    }

    compromisos = filtrar_compromisos(usuario, Compromiso.objects.filter(delegacion__in=delegaciones))
    if rol == FUNCIONARIO and perfil:
        compromisos = compromisos.filter(responsable=perfil)
    hoy = timezone.localdate()
    abiertos = compromisos.exclude(estado=Compromiso.Estado.REALIZADO)
    estados_compromiso = {e.label: n for e, n in zip(Compromiso.Estado, _contar(compromisos, 'estado', Compromiso.Estado))}
    vencidos = abiertos.filter(fecha_compromiso__lt=hoy).count()

    # v3.1: cartas de la delegación (todos los funcionarios las ven)
    cartas = filtrar_por_delegacion(usuario, Carta.objects.filter(delegacion__in=delegaciones))
    estados_carta = {e.label: n for e, n in zip(Carta.Estado, _contar(cartas, 'estado', Carta.Estado))}

    # v3.1: registros por ítem (categoría) y gestiones sociales por tipo de atención
    por_categoria = list(registros.values('categoria__nombre').annotate(
        total=Count('id'), aprobados=Count('id', filter=Q(estado_validacion=Actividad.EstadoValidacion.VALIDADA)))
        .order_by('-total', 'categoria__nombre')[:12])
    por_atencion = list(registros.filter(clase=Actividad.Clase.SOCIAL, subtipo_atencion__isnull=False)
                        .values('subtipo_atencion__tipo__nombre').annotate(total=Count('id'))
                        .order_by('-total', 'subtipo_atencion__tipo__nombre')[:12])

    # v3.1: detalle por funcionario (una consulta agrupada para todos)
    observados = Q(estado_validacion__in=[Actividad.EstadoValidacion.RECHAZADA, Actividad.EstadoValidacion.ANTECEDENTES])
    estadisticas = {e['funcionario_id']: e for e in registros.values('funcionario_id').annotate(
        total=Count('id'),
        aprobados=Count('id', filter=Q(estado_validacion=Actividad.EstadoValidacion.VALIDADA)),
        pendientes=Count('id', filter=Q(estado_validacion=Actividad.EstadoValidacion.PENDIENTE)),
        observados=Count('id', filter=observados),
        sociales=Count('id', filter=Q(clase=Actividad.Clase.SOCIAL)),
        ultimo=Max('fecha'))}
    tubo = {c['responsable_id']: c for c in abiertos.values('responsable_id').annotate(
        abiertos=Count('id'), vencidos=Count('id', filter=Q(fecha_compromiso__lt=hoy)))}
    detalle = []
    for r in resultados:
        e = estadisticas.get(r.funcionario.pk, {})
        t = tubo.get(r.funcionario.pk, {})
        ultimo = e.get('ultimo')
        detalle.append({
            'resultado': r, 'total': e.get('total', 0), 'aprobados': e.get('aprobados', 0),
            'pendientes': e.get('pendientes', 0), 'observados': e.get('observados', 0),
            'sociales': e.get('sociales', 0), 'ultimo': ultimo,
            'dias_sin_registro': (hoy - ultimo).days if ultimo else None,
            'abiertos': t.get('abiertos', 0), 'vencidos': t.get('vencidos', 0),
        })

    # v3.1: resumen por delegación (Coordinador, Administrador y Verificador)
    resumen_delegaciones = []
    if rol not in (FUNCIONARIO, DELEGADO):
        regs = {e['delegacion_id']: e for e in registros.values('delegacion_id').annotate(
            total=Count('id'), aprobados=Count('id', filter=Q(estado_validacion=Actividad.EstadoValidacion.VALIDADA)),
            pendientes=Count('id', filter=Q(estado_validacion=Actividad.EstadoValidacion.PENDIENTE)))}
        comp = {c['delegacion_id']: c for c in abiertos.values('delegacion_id').annotate(
            abiertos=Count('id'), vencidos=Count('id', filter=Q(fecha_compromiso__lt=hoy)))}
        equipo = {f['delegacion_id']: f['n'] for f in Funcionario.objects.filter(
            activo=True, rol='Funcionario', delegacion__in=delegaciones).values('delegacion_id').annotate(n=Count('id'))}
        for d, valor, color in zip(delegaciones, por_delegacion['valores'], por_delegacion['colores']):
            e, c = regs.get(d.pk, {}), comp.get(d.pk, {})
            resumen_delegaciones.append({
                'delegacion': d, 'funcionarios': equipo.get(d.pk, 0), 'total': e.get('total', 0),
                'aprobados': e.get('aprobados', 0), 'pendientes': e.get('pendientes', 0),
                'abiertos': c.get('abiertos', 0), 'vencidos': c.get('vencidos', 0), 'cumplimiento': valor,
                'color': next((k for k, v in COLORES.items() if v == color), 'gris'),
            })

    graficos = {
        'por_funcionario': por_funcionario, 'por_delegacion': por_delegacion,
        'carga': {'etiquetas': [c['funcionario__nombre'] for c in carga],
                  'actividades': [c['actividades'] for c in carga], 'sociales': [c['sociales'] for c in carga]},
        'validacion': {'etiquetas': list(validacion), 'valores': list(validacion.values())},
        'compromisos': {'etiquetas': list(estados_compromiso), 'valores': list(estados_compromiso.values())},
        'tendencia': tendencia,
        'categorias': {'etiquetas': [c['categoria__nombre'] or 'Sin ítem' for c in por_categoria],
                       'total': [c['total'] for c in por_categoria],
                       'aprobados': [c['aprobados'] for c in por_categoria]},
        'atencion': {'etiquetas': [c['subtipo_atencion__tipo__nombre'] for c in por_atencion],
                     'valores': [c['total'] for c in por_atencion]},
        'cartas': {'etiquetas': list(estados_carta), 'valores': list(estados_carta.values())},
    }
    total = registros.count()
    aprobados = validacion.get(Actividad.EstadoValidacion.VALIDADA.label, 0)
    con_metas = [r.cumplimiento for r in resultados if r.color != 'gris']
    contexto = {
        'titulo_pagina': 'Dashboard',
        'periodo': periodo, 'periodos': Periodo.objects.all(),
        'filtros': filtros, 'desde': desde, 'hasta': hasta,
        'opciones_delegacion': Delegacion.objects.filter(activa=True) if ve_todo(usuario) else None,
        'opciones_funcionario': (Funcionario.objects.filter(activo=True, rol='Funcionario',
                                                            delegacion__in=delegaciones).order_by('nombre')
                                 if rol != FUNCIONARIO else None),
        'estados_validacion': Actividad.EstadoValidacion.choices,
        'resultados': resultados, 'detalle': detalle, 'resumen_delegaciones': resumen_delegaciones,
        'indicadores': {
            'registros': total, 'aprobados': aprobados,
            'pct_aprobados': round(aprobados * 100 / total, 1) if total else 0,
            'pendientes': validacion.get(Actividad.EstadoValidacion.PENDIENTE.label, 0),
            'observados': (validacion.get(Actividad.EstadoValidacion.RECHAZADA.label, 0)
                           + validacion.get(Actividad.EstadoValidacion.ANTECEDENTES.label, 0)),
            'sociales': sum(c['sociales'] for c in carga),
            'compromisos_abiertos': abiertos.count(), 'vencidos': vencidos,
            'cartas_en_proceso': estados_carta.get(Carta.Estado.EN_PROCESO.label, 0),
            'promedio': round(sum(con_metas) / len(con_metas), 1) if con_metas else 0,
            'en_rojo': sum(1 for r in resultados if r.color == 'rojo'),
        },
        'por_vencer': list(abiertos.filter(fecha_compromiso__gte=hoy).select_related('responsable')
                           .order_by('fecha_compromiso', 'codigo')[:6]),
        'vencidos_lista': list(abiertos.filter(fecha_compromiso__lt=hoy).select_related('responsable')
                               .order_by('fecha_compromiso', 'codigo')[:6]),
        'ultimos': list(registros.select_related('funcionario', 'categoria').order_by('-fecha_registro')[:8]),
        'hoy': hoy,
        'graficos': graficos,
    }
    return render(request, 'gestion/dashboard.html', contexto)


def _contar(consulta, campo, opciones):
    """Cuenta por estado con una sola consulta (en el orden de las opciones)."""
    conteo = {f[campo]: f['n'] for f in consulta.order_by().values(campo).annotate(n=Count('id'))}
    return [conteo.get(o.value, 0) for o in opciones]


def _fecha(valor):
    return valor.date() if isinstance(valor, datetime.datetime) else valor
