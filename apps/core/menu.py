"""Menú del Estilo B: módulos en la barra superior y submenús horizontales por módulo.
Las opciones sin url aún no están construidas (se agregan en cada etapa)."""

MODULOS = [
    {"clave": "inicio", "titulo": "Inicio", "url": "inicio", "sub": []},
    {"clave": "contacto", "titulo": "Contacto", "sub": ["Campañas", "Colectas", "Citas", "Mensajes"]},
    {"clave": "donantes", "titulo": "Donantes", "sub": ["Registro", "Cuestionario", "Examen", "Extracción"]},
    {"clave": "analitica", "titulo": "Analítica", "sub": ["Inmunohematología", "Serologías", "Validación", "Reactivos"]},
    {"clave": "unidades", "titulo": "Unidades", "sub": ["Fraccionamiento", "Liberación", "Modificaciones", "Etiquetas"]},
    {"clave": "stock", "titulo": "Stock", "sub": ["Existencias", "Ubicaciones", "Temperaturas", "Inventario"]},
    {"clave": "distribucion", "titulo": "Distribución", "sub": ["Despachos", "Recepción", "Devoluciones"]},
    {"clave": "pacientes", "titulo": "Pacientes", "sub": ["Peticiones", "Muestras", "Compatibilidad", "Transfusión"]},
    {"clave": "datos", "titulo": "Datos", "sub": ["Listados", "Reportes", "REM"]},
    {
        "clave": "admin",
        "titulo": "Administración",
        "sub": [
            {"titulo": "Entidades", "url": "admin:core_entidad_changelist"},
            {"titulo": "Usuarios", "url": "admin:core_usuario_changelist"},
            {"titulo": "Perfiles", "url": "admin:core_perfil_changelist"},
            {"titulo": "Numeración", "url": "admin:core_secuencia_changelist"},
            {"titulo": "Auditoría", "url": "auditoria:lista"},
        ],
    },
]
