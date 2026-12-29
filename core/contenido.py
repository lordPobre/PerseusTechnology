"""Textos de las páginas de servicio y producto. Se pasan a las plantillas desde views.py."""
from django.utils.translation import gettext_lazy as _

FINTORA_URL = 'https://www.fintora.cl'
# Correo para solicitudes de privacidad (derechos ARCO). CÁMBIALO por uno que exista y revises.
PRIVACIDAD_EMAIL = 'privacidad@perseustechnology.dev'
# Logos del stack: archivos locales en core/static/core/img/tech/ (antes devicon@latest desde
# jsDelivr: un tercero que podía cambiar los archivos sin aviso). La plantilla aplica {% static %}.
_TECH_LOCAL = {'amazonwebservices': 'aws'}


def _stack(*items):
    return [(n, 'core/img/tech/%s.svg' % _TECH_LOCAL.get(p.split('/')[0], p.split('/')[0])) for n, p in items]

# Planes de Sentinel XO (/sentinel-xo/ y /precios/). ESTE ES EL ÚNICO LUGAR DONDE SE CAMBIAN LOS PRECIOS:
# las tarjetas, los totales, el «desde», Consultoría TI y los datos para Google salen de aquí.
# Montos en pesos, sin puntos. Personas: IVA incluido. Empresas: por equipo y sin IVA.
SENTINEL = {
    'personas': {
        'nombre': _('Para ti'),
        'instalacion': 25000,      # una sola vez
        'equipo_extra': 5000,      # cada computador adicional, al mes
        'planes': [
            {'id': 'basico', 'nombre': _('Básico'), 'precio': 9990,
             'para': _('Para saber a tiempo si algo anda mal.'),
             'incluye': [
                 _('Revisa el disco, el antivirus, la batería y Windows'),
                 _('Te avisa por correo cuando algo necesita atención'),
                 _('Panel web para ver tu computador cuando quieras'),
                 _('Resumen semanal y reporte mensual'),
             ],
             'no_incluye': _('Sin horas de ayuda: se cotizan aparte'),
             'asunto': _('Cotización: Sentinel XO, soporte para personas, plan Básico')},
            {'id': 'profesional', 'nombre': _('Profesional'), 'precio': 19990, 'destacado': True,
             'para': _('Para tener a quién escribirle cuando pasa algo.'),
             'incluye': [
                 _('Todo lo del plan Básico'),
                 _('1 hora de ayuda remota al mes'),
                 _('Revisamos contigo cada alerta importante'),
                 _('Vigila que tu respaldo se esté haciendo'),
             ],
             'asunto': _('Cotización: Sentinel XO, soporte para personas, plan Profesional')},
        ],
    },
    'empresas': {
        'nombre': _('Para tu empresa'),
        'minimo': 3,
        'planes': [
            {'id': 'basico', 'nombre': _('Básico'), 'precio': 9990,
             'para': _('Para ver el estado de todos los equipos en un solo lugar.'),
             'incluye': [
                 _('Revisa disco, antivirus, batería y Windows de cada equipo'),
                 _('Avisos por correo cuando algo necesita atención'),
                 _('Panel web, inventario de equipos y programas'),
                 _('Resumen semanal y reporte mensual'),
             ],
             'no_incluye': _('Sin horas de ayuda: se cotizan aparte'),
             'asunto': _('Cotización: Sentinel XO, soporte para empresas, plan Básico')},
            {'id': 'profesional', 'nombre': _('Profesional'), 'precio': 24990, 'destacado': True,
             'para': _('Para una oficina que no tiene a alguien de informática.'),
             'incluye': [
                 _('Todo lo del plan Básico'),
                 _('30 minutos de ayuda remota al mes por equipo'),
                 _('Vigila que tus respaldos se estén haciendo'),
                 _('Vigila tu dominio, tu sitio web y tu correo'),
                 _('Microsoft 365: licencias, cuentas y seguridad'),
             ],
             'asunto': _('Cotización: Sentinel XO, soporte para empresas, plan Profesional')},
            {'id': 'corporativo', 'nombre': _('Corporativo'), 'precio': None,
             'para': _('Para una empresa con servidores o varias sucursales.'),
             'incluye': [
                 _('Todo lo del plan Profesional'),
                 _('Servidores y sus servicios de Windows'),
                 _('Equipos de red: router, discos de red y cámaras'),
                 _('Una visita al mes'),
             ],
             'asunto': _('Cotización: Sentinel XO, soporte para empresas, plan Corporativo')},
        ],
    },
    # Ejemplo del inicio de /sentinel-xo/: datos inventados, los mismos tres estados que usa el sistema.
    'ejemplo': [
        {'estado': 'calma', 'boton': _('En orden'), 'titulo': _('Todo en orden'),
         'texto': _('No tienes que hacer nada.'),
         'filas': [(_('Disco'), _('Sano'), 'ok'), (_('Antivirus'), _('Activo'), 'ok'), ('Windows', _('Al día'), 'ok')]},
        {'estado': 'atencion', 'boton': _('Conviene mirarlo'), 'titulo': _('El disco C: está casi lleno'),
         'texto': _('Quedan 22 GB libres. Conviene vaciar la papelera y borrar o mover lo que ya no uses.'),
         'filas': [(_('Disco'), _('91 % lleno'), 'warn'), (_('Antivirus'), _('Activo'), 'ok'), ('Windows', _('Al día'), 'ok')]},
        {'estado': 'critico', 'boton': _('Urgente'), 'titulo': _('El disco está fallando'),
         'texto': _('Respalda hoy tus archivos y escríbenos: hay que cambiarlo antes de que deje de funcionar.'),
         'filas': [(_('Disco'), _('Con fallas'), 'crit'), (_('Antivirus'), _('Activo'), 'ok'), ('Windows', _('Al día'), 'ok')]},
    ],
    'hace': [
        (_('Revisa el computador todo el día'), _('Disco, antivirus, batería, temperatura, memoria y actualizaciones de Windows, mientras esté encendido y con internet.')),
        (_('Te avisa en palabras simples'), _('El correo dice qué pasa y qué conviene hacer, sin códigos ni términos técnicos.')),
        (_('Te cuenta cómo va'), _('Un resumen cada semana y un reporte cada mes, para decidir si conviene reparar o cambiar un equipo.')),
    ],
    'no_hace': [
        (_('No ve tus archivos'), _('No lee documentos, correos, claves, páginas visitadas ni lo que escribes. Tampoco usa la cámara.')),
        (_('No reemplaza al antivirus ni a los respaldos'), _('Avisa si faltan o si dejaron de funcionar, pero no hace su trabajo.')),
        (_('No evita todas las fallas'), _('Algunos discos se rompen sin dar señales. Por eso conviene tener siempre un respaldo.')),
    ],
    'pasos': [
        (_('Nos escribes'), _('Nos cuentas cuántos computadores tienes y para qué los usas.')),
        (_('Lo instalamos'), _('Antes te enviamos los términos, con el detalle de los datos que se leen. Sin tu aceptación no se instala nada.')),
        (_('Recibes tu acceso'), _('Te llega un correo para crear tu clave y entrar al panel. Desde ahí, Sentinel XO te avisa.')),
    ],
    'faq': [
        (_('¿Pueden ver mis archivos o lo que hago?'), _('No. Sentinel XO lee el estado técnico del equipo: disco, memoria, antivirus, programas instalados y actualizaciones. No lee documentos, correos, claves ni páginas visitadas.')),
        (_('¿El computador se pondrá más lento?'), _('No debería notarse: es un programa pequeño que toma lecturas cortas. Si notas algo raro, avísanos y lo revisamos.')),
        (_('¿Sirve para Mac o celulares?'), _('Por ahora solo para computadores con Windows 10 y Windows 11.')),
        (_('¿Es un servicio de 24 horas?'), _('La vigilancia es automática y funciona todo el día. La ayuda la da una persona y se coordina contigo.')),
        (_('¿Qué pasa si quiero terminar el servicio?'), _('Avisas con 30 días de anticipación, desinstalamos el programa y eliminamos tus datos, o te los entregamos si los pides.')),
    ],
}
# Página /sentinel-xo/seguridad/. TODO lo que dice aquí es una promesa: tiene que calzar con los términos de uso
# (sentinel.perseustechnology.dev/terminos/) y con lo que hace el agente. Si cambia uno, se cambian los tres.
SENTINEL_TERMINOS = 'https://sentinel.perseustechnology.dev/terminos/'
SENTINEL_DATOS = {
    'fecha': _('28 de diciembre de 2026'),
    # Datos inventados. Son los campos que manda el agente en cada lectura.
    'lectura': [
        (_('Nombre del equipo'), 'PC-OFICINA'), ('Windows', '11'), (_('Procesador'), '14 %'), (_('Memoria'), _('61 % de 16 GB')),
        (_('Disco C:'), _('84 % lleno')), (_('Temperatura'), '54 °C'), (_('Dirección en tu red'), '192.168.1.14'), (_('Encendido hace'), '6 h 12 min'),
    ],
    'nunca': [
        (_('Tus archivos'), _('No abre documentos, fotos ni planillas. De una carpeta de respaldo solo mira la fecha, el tamaño y cuántos archivos hay.')),
        (_('Tus correos y chats'), _('No lee lo que escribes ni lo que te escriben.')),
        (_('Tus claves'), _('No registra el teclado ni guarda contraseñas.')),
        (_('Tu pantalla'), _('No toma capturas ni la graba.')),
        (_('Tu cámara y micrófono'), _('No los enciende ni los escucha.')),
        (_('Lo que visitas'), _('No mira tu historial ni tu tráfico de internet.')),
    ],
    'frecuencias': [
        (_('5 segundos'), _('Uso de procesador, memoria, discos, tarjeta de video y red. Temperaturas, tiempo encendido y direcciones del equipo en la red.')),
        (_('30 segundos'), _('Nombre y consumo de los programas que usan muchos recursos de forma continua. Se puede desactivar.')),
        (_('1 minuto'), _('Si responde el router y si el equipo va por cable o Wi-Fi. Servicios y equipos de red, solo si se acuerda vigilarlos.')),
        (_('2 minutos'), _('Impresoras: estado, tinta o tóner y cantidad de páginas. No lee qué se imprime ni quién.')),
        (_('5 minutos'), _('Cuentas con permiso de administrador, programas que parten solos, tareas programadas, firewall, y nombre y seguridad del Wi-Fi.')),
        (_('1 hora'), _('Salud de los discos y la batería, antivirus, actualizaciones de Windows y cifrado del disco. La fecha del último respaldo, si se vigila.')),
        (_('6 horas'), _('Programas instalados, con su versión y fabricante.')),
        (_('24 horas'), _('Marca, modelo, número de serie y componentes.')),
    ],
    'a_pedido': (_('Cuando se pide'), _('La velocidad de internet. Baja y sube datos de prueba durante unos 15 segundos. Puede quedar diaria o semanal si lo acuerdas.')),
    'personas': [
        (_('Cuentas de Windows'), _('El nombre aparece en la lista de administradores, en los programas que alguien instaló solo para sí y cuando confirma un mensaje nuestro.')),
        (_('Horas de encendido'), _('Son del equipo. No miden el trabajo de nadie y no deben usarse para eso.')),
        (_('Quien entra al panel'), _('Nombre, correo y lo que hace dentro.')),
        (_('El responsable de cada equipo'), _('Un nombre para el inventario, si decides anotarlo.')),
        (_('Microsoft 365, si lo conectas'), _('Usuarios, licencias e inicios de sesión, con fecha, dirección y país, para avisar de un acceso extraño.')),
        (_('Aparatos en la red, si lo autorizas'), _('Nombre, marca y dirección de cada uno. No qué hacen ni qué visitan. Viene apagado.')),
    ],
    'cuidado': [
        (_('Cada equipo tiene su llave'), _('Si un computador se pierde, se anula la suya sin afectar a los demás.')),
        (_('Cada cliente ve solo lo suyo'), _('Todo está cerrado por defecto y se comprueba en cada página.')),
        (_('Entrada en dos pasos'), _('Obligatoria para nuestros técnicos. Tú la activas cuando quieras.')),
        (_('Respaldos cifrados'), _('Con AES-256, antes de salir del servidor.')),
        (_('Actualizaciones firmadas'), _('El programa rechaza cualquier versión que no venga firmada por nosotros.')),
        (_('Todo queda anotado'), _('Quién entró al panel, cuándo y qué cambió.')),
    ],
    'plazos': [
        (_('30 días'), _('Las lecturas detalladas.')),
        (_('90 días'), _('Los programas de alto consumo, los movimientos de la red y las mediciones de velocidad.')),
        (_('13 meses'), _('Un resumen por día de cada equipo, para comparar un mes con el del año anterior.')),
        (_('Mientras seas cliente'), _('Incidentes, reportes e inventario.')),
        (_('Al terminar'), _('Eliminamos tus datos, o te los entregamos, dentro de 30 días.')),
    ],
    'terceros': [
        ('Cloudflare', _('La conexión segura entre tu computador, el panel y nuestro servidor, y el punto donde se mide la velocidad.')),
        ('Resend', _('El envío de los correos.')),
        ('OneDrive, Google Drive', _('Copias de respaldo. Van cifradas y esas empresas no pueden abrirlas.')),
        ('Anthropic', _('Inteligencia artificial que explica los problemas. Puedes pedir que no se use con tus datos.')),
        ('Telegram', _('Avisos urgentes a nuestro equipo: qué cliente, qué equipo y qué pasa.')),
        ('Sentry, Healthchecks.io', _('Nos avisan si el propio sistema falla. Sin correos, claves ni enlaces de acceso.')),
        ('Microsoft 365', _('Solo si conectas tu cuenta.')),
    ],
    'requisitos': [
        (_('Sistema'), _('Windows 10 u 11. Un servidor lo revisamos antes contigo. No hay versión para Mac ni celulares.')),
        (_('Permisos'), _('Administrador del equipo, solo para instalar y desinstalar.')),
        (_('Red'), _('Salida HTTPS, puerto TCP 443, a sentinel.perseustechnology.dev. Para medir la velocidad, también a speed.cloudflare.com y a velocidad.perseustechnology.dev. No hay que abrir nada en el router.')),
        (_('Para retirarlo'), _('Se desinstala desde Configuración de Windows, como cualquier programa.')),
    ],
}

SENTINEL_DESDE = min(p['precio'] for g in ('personas', 'empresas') for p in SENTINEL[g]['planes'] if p['precio'])

DIVISIONES = {
    'web': {
        'n': '01', 'nombre': _('Desarrollo Web'), 'url': 'web',
        'demo': 'perseus-code', 'demo_label': _('Un e-commerce en Django, línea por línea. Pasa el cursor por el sitio.'),
        'stack': _stack(('Django', 'django/django-plain'), ('Next.js', 'nextjs/nextjs-original'), ('Python', 'python/python-original'), ('Tailwind CSS', 'tailwindcss/tailwindcss-original'), ('PostgreSQL', 'postgresql/postgresql-original')),
        'h1': _('Plataformas web'), 'h1_acento': _('hechas para vender.'),
        'sub': _('Sitios corporativos, e-commerce y sistemas internos sobre Python, Django y Next.js. Arquitectura limpia, carga en milisegundos y SEO técnico desde el primer commit.'),
        'cta': _('Cotizar desarrollo'),
        'caps_titulo': _('Lo que construimos.'),
        'caps_intro': _('Cada proyecto parte con la arquitectura de datos y termina con métricas de rendimiento verificables. Sin plantillas genéricas.'),
        'caps': [
            (_('Sistemas web a medida'), _('CRMs, portales y herramientas internas en Django, con bases de datos preparadas para miles de transacciones por segundo.')),
            (_('Landings de alta conversión'), _('Páginas livianas con UX persuasiva, pensadas para transformar visitas en oportunidades comerciales.')),
            (_('Tiendas online'), _('Catálogos autoadministrables con carrito e integración con pasarelas de pago chilenas e internacionales.')),
            (_('Integración de APIs'), _('Conexión con ERP, facturación electrónica y CRM para que la información fluya sin digitación manual.')),
            (_('SEO y performance técnico'), _('Puntajes Lighthouse altos, datos estructurados y una arquitectura indexable para crecer en búsqueda orgánica.')),
        ],
        'precio': {'etiqueta': _('Pago único desde'), 'monto': '$150.000', 'unidad': 'CLP',
                   'nota': _('Las mantenciones y cambios estructurales posteriores a la entrega se cotizan como servicios adicionales.')},
        'tipo_casos': 'web',
        'cierre': _('Cotiza tu desarrollo.'),
    },
    'apps': {
        'n': '02', 'nombre': _('Apps Corporativas'), 'url': 'apps',
        'demo': 'perseus-dash', 'demo_label': _('Panel de flujo de caja con datos de ejemplo. Recorre el gráfico.'),
        'stack': _stack(('Python', 'python/python-original'), ('Django', 'django/django-plain'), ('React', 'react/react-original'), ('PostgreSQL', 'postgresql/postgresql-original'), ('Docker', 'docker/docker-original')),
        'h1': _('Herramientas internas'), 'h1_acento': _('que reemplazan planillas.'),
        'sub': _('Aplicaciones a medida que reemplazan planillas y procesos manuales, construidas sobre la misma base que Fintora, nuestra app de finanzas personales.'),
        'cta': _('Cotizar una app'),
        'caps_titulo': _('Lo que construimos.'),
        'caps_intro': _('Partimos por el proceso que hoy vive en planillas y lo convertimos en una app con roles, historial y reportes.'),
        'caps': [
            ('Fintora', _('Nuestra app propia y gratuita de finanzas personales: ordena tus ingresos y gastos y proyecta tu saldo.'), 'fintora'),
            (_('Apps a medida'), _('Si tu proceso no calza con un producto existente, lo construimos sobre la misma base.'), None),
        ],
        'precio': None,
        'tipo_casos': 'apps',
        'cierre': _('Automatiza tu operación.'),
    },
    'consultoria': {
        'n': '03', 'nombre': _('Consultoría TI'), 'url': 'consultoria',
        'demo': 'perseus-infra', 'demo_label': _('Monitor de infraestructura. Haz clic en un nodo para simular una falla.'),
        'stack': _stack(('AWS', 'amazonwebservices/amazonwebservices-original-wordmark'), ('Azure', 'azure/azure-original'), ('Linux', 'linux/linux-original'), ('Docker', 'docker/docker-original'), ('PostgreSQL', 'postgresql/postgresql-original')),
        'h1': _('Infraestructura TI'), 'h1_acento': _('que no se detiene.'),
        'sub': _('Estrategia cloud, administración de Microsoft 365, bases de datos y seguridad de la información. Diseñamos, migramos y operamos tu infraestructura, con monitoreo todo el día y soporte coordinado contigo.'),
        'cta': _('Agendar diagnóstico'),
        'caps_titulo': _('Lo que administramos.'),
        'caps_intro': _('Partimos con un diagnóstico de lo que ya tienes y entregamos un plan priorizado por riesgo y costo.'),
        'caps': [
            (_('Estrategia cloud'), _('Arquitectura y migración a la nube con costos previsibles y alta disponibilidad.')),
            (_('Microsoft 365'), _('Administración de cuentas, licencias, correo y colaboración con políticas de seguridad claras.')),
            (_('Bases de datos'), _('Diseño, respaldo y optimización para que tus sistemas respondan bajo carga.')),
            (_('Buenas prácticas de seguridad'), _('Accesos por persona, verificación en dos pasos y respaldos para proteger la información de tu empresa.')),
            (_('Monitoreo y soporte'), _('La vigilancia es automática y funciona todo el día. La ayuda la da una persona y se coordina contigo.')),
        ],
        'precio': {'etiqueta': _('Monitoreo con Sentinel XO desde'), 'pesos': SENTINEL_DESDE, 'unidad': _('CLP / mes'),
                   'nota': _('Vigilamos tus computadores y te avisamos cuando algo empieza a fallar. La administración de Microsoft 365, los respaldos y la mantención de hardware se cotizan según lo que necesites.')},
        'tipo_casos': 'consultoria',
        'cierre': _('Ordena tu infraestructura.'),
    },
}

# Cotizador de /precios/. VALORES DE EJEMPLO: ajústalos a tus precios reales.
COTIZADOR = {
    'base': [
        {'id': 'landing', 't': _('Landing page'), 'd': _('Una página de alta conversión para una campaña o producto.'), 'p': 150000, 'pages': 1, 'weeks': 2},
        {'id': 'corp', 't': _('Sitio corporativo'), 'd': _('Secciones autoadministrables, blog y formulario de contacto.'), 'p': 350000, 'pages': 5, 'weeks': 4},
        {'id': 'shop', 't': _('E-commerce'), 'd': _('Catálogo, carrito, stock y pagos integrados.'), 'p': 650000, 'pages': 5, 'weeks': 6},
        {'id': 'app', 't': _('Sistema a medida'), 'd': _('Herramienta interna con roles, historial y reportes.'), 'p': 1200000, 'pages': 0, 'weeks': 10},
    ],
    'page_price': 40000,
    'max_pages': 20,
    'extras': [
        {'id': 'seo', 't': _('SEO técnico avanzado'), 'p': 120000, 'weeks': 0.5},
        {'id': 'blog', 't': _('Blog autoadministrable'), 'p': 90000, 'weeks': 0.5},
        {'id': 'en', 't': _('Versión en inglés'), 'p': 150000, 'weeks': 1},
        {'id': 'api', 't': _('Integración con ERP o facturación'), 'p': 250000, 'weeks': 2},
        {'id': 'pay', 't': _('Pasarela de pago'), 'p': 120000, 'weeks': 1, 'hide': ['shop']},
    ],
    'support': [
        {'t': _('Sin plan'), 'p': 0},
        {'t': _('Soporte del sitio'), 'p': 25000},
        {'t': _('Soporte y mejoras'), 'p': 60000},
    ],
}

PRODUCTOS = {
    'fintora': {
        'nombre': 'Fintora', 'url': 'fintora', 'imagen': 'producto-fintora',
        'imagen_static': 'core/img/dashboard-finapp.png', 'sello': _('App propia · Gratis'),
        'sub': _('Tus finanzas personales bajo control.'),
        'monto': '$0', 'unidad': _('CLP · software gratuito'),
        'cta': _('Crear cuenta'), 'cta_url': FINTORA_URL,
        'features': [
            (_('Dashboard de ingresos y egresos'), _('Ve en un solo panel cuánto entra, cuánto sale y cómo cambia tu saldo mes a mes.')),
            (_('Categorización de movimientos'), _('Agrupa cada ingreso y egreso por categoría para saber dónde se va el dinero.')),
            (_('Acceso seguro en la nube'), _('Disponible a cualquier hora desde el navegador, sin instalar nada.')),
        ],
        'pasos': [
            (_('Crea tu cuenta'), _('Regístrate gratis en fintora.cl con tu correo.')),
            (_('Registra tus movimientos'), _('Anota ingresos y egresos y asígnales una categoría.')),
            (_('Revisa tu flujo'), _('El panel muestra tu saldo y la proyección del flujo de caja.')),
        ],
        'faq': [
            (_('¿Fintora es gratis?'), _('Sí. Fintora es un software gratuito desarrollado por Perseus Technology.')),
            (_('¿Sirve para empresas?'), _('No. Fintora está pensada para finanzas personales: tus ingresos, gastos y ahorro. Para una empresa construimos una app a medida.')),
            (_('¿Necesito instalar algo?'), _('No. Funciona en la nube y entras desde el navegador.')),
            (_('¿Pueden adaptarlo a mi empresa?'), _('Sí. Construimos apps a medida sobre la misma base. Escríbenos y lo evaluamos.')),
        ],
    },
}
