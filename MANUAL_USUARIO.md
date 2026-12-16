# Manual breve de usuario — SGR La Serena (versión 3.2)

**Dirección:** http://184.194.243.125:8000 (Firefox, Edge o Chrome).

Al entrar se pide usuario (o el correo de la cuenta) y contraseña. Después de 5 intentos fallidos la cuenta se bloquea 15 minutos. Cada persona ve **solo lo que corresponde a su rol y a su delegación**. El número de versión aparece en el pie de cada página.

## Cuentas de demostración

| Usuario | Rol | Qué ve |
|---|---|---|
| `funcionario.rural` | Funcionario | Sus actividades, sus metas y la agenda de su delegación |
| `delegado.rural` | Delegado | Su delegación Rural y su equipo |
| `coordinador.sgr` | Coordinador | Todas las delegaciones |
| `admin.sgr` | Administrador | Todo el sistema |
| `verificador.sgr` | Verificador | Todo, solo lectura |

Todos los datos son ficticios, marcados "(ejemplo)". La contraseña de demostración la entrega el equipo.

**Equipo de ejemplo:**
- **Rural:** el Delegado C. Araya y los funcionarios F. Contreras y L. Tapia.
- **Centro:** el Delegado S. Pizarro y el funcionario J. Herrera.
- Las otras cuatro delegaciones parten sin equipo.

## Cómo se lee cada panel (versión 2.2)

Todos los paneles tienen el mismo orden, de arriba hacia abajo:

1. **Encabezado**: quién es usted, su delegación y el período. Arriba a la derecha puede elegir otro período.
2. **Indicadores**: cuatro números clave.
3. **Registrar y gestionar** (botones rojos): lo que usted puede hacer.
4. **Consultar información** (botones blancos): lo que usted puede revisar.
5. **Cumplimiento** (el círculo) y **Avisos**: se ven 4 avisos, y con "Ver más" aparecen los demás.
6. **Detalle**: metas, evidencias y tablas.

---

## 1. Funcionario

**Mi panel**
- Un círculo muestra el cumplimiento del período. La marca negra es lo esperado a la fecha.
- Las tarjetas muestran actividades registradas, validadas, esperando validación y sin evidencia.
- *Mis metas*: cada ítem con su avance (por ejemplo, 2/4) y su color de semáforo.
- *Mis compromisos abiertos* y *Últimas actividades*.
- *Alertas*: compromisos vencidos o por vencer, actividades rechazadas, días sin registrar y avance bajo lo esperado.
- El selector de arriba a la derecha permite **ver un período anterior**.

**Registrar actividad**
1. Elija la fecha. Solo se aceptan fechas de la semana en curso; el lunes también se acepta la semana anterior.
2. Elija el ítem o categoría y si es la **realización** de la acción o una **gestión previa**. La gestión previa no suma puntaje.
3. Indique quién solicita: vecino, organización o el propio Delegado. Si la pidió el Delegado, no suma.
4. Escriba el **nombre y teléfono del usuario**. Sin ellos la actividad no suma.
5. Adjunte la foto o el PDF de evidencia (de hasta 5 MB). También se puede subir después.
6. Guarde. El sistema asigna el código (por ejemplo, DI-0001) y la actividad queda *Pendiente* de validación.

Se pueden ingresar como máximo **7 actividades por día**. En la ficha de cada actividad se indica si **suma puntaje** y por qué.

**Agenda colectiva:** "Agenda" → "+ Nuevo compromiso". En la ficha del compromiso se actualiza su estado, siempre con una observación. Con "Registrar la actividad que lo cumple" el compromiso queda *Realizado*.

## 2. Delegado

**Mi delegación**
- Cumplimiento de la delegación, evidencias por validar y alertas.
- *Cumplimiento por funcionario*: cada uno con su último ingreso, sus registros y su promedio diario.

**Validar actividades**
1. Abra la actividad.
2. Revise la evidencia.
3. Elija **Aprobar** o **Rechazar**. Para rechazar hay que escribir una observación.

Solo las actividades aprobadas que suman puntaje cuentan para la meta. El Delegado no puede validar sus propias actividades.

**Menú "Mi equipo"**
- *Mis funcionarios*: crear funcionarios de su delegación. Al guardar se muestran el usuario y la contraseña temporal para entregárselos.
- *Metas*: asignar metas por funcionario, período e ítem. La suma de los ponderadores no puede superar 100 %.
- *Felicitaciones y reclamos*: con respaldo formal. Cada felicitación suma +10 (máximo 3) y cada reclamo resta −20.
- *Ausencias*: licencias, vacaciones y días administrativos o libres. Ajustan la meta esperada en el semáforo.
- *Organizaciones comunitarias*: juntas de vecinos y organizaciones funcionales de su territorio.

**Agenda**
- Ve los compromisos de toda la delegación, con filtros y el resumen por responsable.
- Puede **reasignar** un compromiso indicando el motivo.

## 3. Coordinador

- **Panel de coordinación**:
  - Cumplimiento promedio de la comuna y tabla por delegación (semáforo, compromisos vencidos, umbral colectivo de 80 %).
  - Alertas y botón **Exportar cumplimiento**.
- **Delegaciones**: crear, modificar, activar y desactivar.
- **Delegados**: crear al Delegado de cada delegación.
- **Más**:
  - Períodos de medición (abrir y cerrar; un período cerrado ya no se puede modificar).
  - Organizaciones comunitarias y **auditoría**.

## 4. Administrador y Verificador

- **Mantenedores**: todas las tablas maestras.
- **Auditoría**: quién cambió qué dato y cuándo, con el valor anterior y el nuevo. Es de solo lectura.
- El Verificador puede consultar todo, pero no puede modificar nada.

## 5. Exportar a Excel

En **Actividades**, **Agenda** y **Panel de coordinación** hay botones *Exportar (CSV)*.

- El archivo se abre con Excel.
- Respeta los filtros aplicados en pantalla.
- Indica la fecha de generación y el usuario que lo generó.

## 6. Colores del semáforo

| Color | Significado |
|---|---|
| 🟢 Verde | El avance alcanza lo esperado a la fecha |
| 🟡 Ámbar | El avance está entre el 60 % y el 100 % de lo esperado |
| 🔴 Rojo | El avance está bajo el 60 % de lo esperado |

En la agenda, el **amarillo** marca los compromisos que vencen en 3 días o menos, y el **rojo** los vencidos sin realizar.


## 7. Novedades de la versión 3.0

**Todos los roles**
- **Primer ingreso:** si le entregaron una contraseña temporal, el sistema le pide cambiarla antes de continuar.
- **¿Olvidó su contraseña?** En la pantalla de ingreso escriba su correo; recibirá un enlace que sirve una vez y vence en una hora.
- **Dashboard** (menú superior): indicadores, gráficos de cumplimiento, tendencia semanal, carga de trabajo, registros por ítem, gestiones sociales por tipo de atención, Tubo y cartas; detalle por funcionario (pendientes, último registro, compromisos vencidos) y, para el Coordinador, resumen por delegación. Use los filtros de trimestre, funcionario, verificación y fechas, y presione *Aplicar*.
- **Tubo** (menú): *Tubo de seguimiento* (compromisos) y *Tubo de cartas*. Escriba en el buscador y la lista se filtra mientras escribe (código, RUT o nombre), buscando en todos los registros. Las listas largas se muestran de a 50, con *Anterior* y *Siguiente* abajo.

**Funcionario**
- **Registrar → Gestión social:** busque al vecino por RUT o nombre (se completan su nombre y teléfono), elija el tipo y subtipo de atención y describa la atención. Marque *Ingresar también al Tubo* si necesita hacerle seguimiento y, si quiere, elija la *fecha comprometida* (si la deja vacía, son 7 días): el compromiso queda en el Tubo apenas guarda.
- Si el Delegado le pide **más antecedentes**, abra la ficha, lea la observación y suba lo que falta: el registro vuelve a "Pendiente".
- Un registro **aprobado** ya no se puede modificar.
- **Comunidad → Vecinos:** registre una vez a cada vecino (RUT, nombre y teléfono) para reutilizarlo.

**Delegado**
- Al revisar un registro puede **Aprobar**, **Rechazar** o **Solicitar más antecedentes** (las dos últimas con observación).
- **Comunidad:** territorios, vecinos, socios y dirigentes de las juntas de vecinos e hitos con su responsable.
- **Tubo de cartas:** solo el Delegado deja una carta *Aprobada* o *Finalizada*.

**Coordinador**
- **Comunidad → Territorios, Tipos y Subtipos de atención:** mantiene los catálogos comunales.
- En el **Dashboard** compara el cumplimiento de las delegaciones.


## 8. App móvil SGR (versión 3.2)

**Instalarla en el teléfono**
1. En el teléfono, abra Chrome (Android) o Safari (iPhone) y entre a la dirección del SGR seguida de `/movil/`.
2. Inicie sesión con su usuario y contraseña de siempre.
3. Android: toque **Instalar** (arriba a la derecha) o el menú ⋮ → *Agregar a la pantalla principal*. iPhone: botón Compartir → *Agregar a inicio*.
4. Queda el ícono **SGR Móvil**. La instalación completa (pantalla completa y aviso "Instalar") requiere que el sitio use HTTPS; mientras el servidor use HTTP, el acceso directo abre la app en el navegador y funciona igual.

**Usarla**
- **Mi Tubo**: sus compromisos. Toque los contadores (Abiertos, Vencidos, Por vencer, Realizados) para filtrar, o busque por código, vecino, RUT o sector.
- **Equipo**: el Tubo de toda su delegación.
- Toque un compromiso para ver su ficha:
  - **Adjuntar evidencia**: *Tomar foto* abre la cámara; *Galería o PDF* elige un archivo. Escriba una descripción (opcional) y toque *Subir evidencia*.
  - **Registrar avance**: elija el nuevo estado, escriba la observación y toque *Guardar avance*.
- **Nuevo**: registra un compromiso tomado en terreno.
- **Sitio web**: vuelve al SGR completo.

Solo el responsable del compromiso, su Delegado o el Administrador pueden adjuntar evidencias y cambiar el estado. Lo que se hace en la app se ve de inmediato en el sitio web (ficha del compromiso → *Evidencias* e *Historial*).

**Problemas frecuentes**
| Problema | Qué hacer |
|---|---|
| "El contenido del archivo no corresponde a una imagen" | El archivo no es una foto JPG/PNG ni un PDF real. Tome la foto de nuevo con *Tomar foto*. |
| "El archivo no puede superar los 5 MB" | Un PDF muy pesado: redúzcalo. Las fotos se achican solas. |
| Aparece "Sin conexión" | No hay internet. Espere señal y toque *Reintentar*; nada se pierde porque no se alcanzó a enviar. |
| No aparece el botón *Instalar* | El sitio aún usa HTTP: use *Agregar a la pantalla principal* del menú del navegador. |
| No veo el formulario de evidencia | No es el responsable del compromiso: pida al responsable o al Delegado que la suba. |
