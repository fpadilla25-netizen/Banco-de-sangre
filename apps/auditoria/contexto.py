"""Usuario e IP de la petición en curso, para que la auditoría sepa quién hizo cada cambio."""
from contextvars import ContextVar

usuario_actual = ContextVar("usuario_actual", default=None)
ip_actual = ContextVar("ip_actual", default=None)
