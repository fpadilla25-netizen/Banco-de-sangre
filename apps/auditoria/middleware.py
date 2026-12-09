from .contexto import ip_actual, usuario_actual


class UsuarioActualMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario = request.user if request.user.is_authenticated else None
        t_usuario = usuario_actual.set(usuario)
        t_ip = ip_actual.set(request.META.get("REMOTE_ADDR"))
        try:
            return self.get_response(request)
        finally:
            usuario_actual.reset(t_usuario)
            ip_actual.reset(t_ip)
