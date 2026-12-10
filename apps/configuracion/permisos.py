from django.contrib.auth.mixins import AccessMixin

from apps.core.models import Perfil


def es_administrador(usuario):
    """Pueden configurar el superusuario y quienes tengan un perfil de tipo Administrador."""
    if not usuario.is_authenticated:
        return False
    if usuario.is_superuser:
        return True
    return Perfil.objects.filter(user=usuario, tipo_funcional=Perfil.TipoFuncional.ADMINISTRADOR).exists()


class SoloAdministrador(AccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not es_administrador(request.user):
            self.raise_exception = True
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)
