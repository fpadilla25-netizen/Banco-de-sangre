import hashlib

from django.conf import settings
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.db.models.signals import m2m_changed, post_delete, post_save, pre_save
from django.dispatch import receiver

from .contexto import ip_actual, usuario_actual
from .models import RegistroAuditoria

CAMPOS_OCULTOS = {"password", "last_login"}
# Imágenes: en la auditoría se guarda su huella (sha256), no la imagen completa.
CAMPOS_IMAGEN = {"firma"}


def _auditable(sender):
    return sender._meta.app_label in getattr(settings, "AUDITORIA_APPS", ()) and sender is not RegistroAuditoria


def _valores(instancia):
    datos = {}
    for campo in instancia._meta.concrete_fields:
        if campo.name in CAMPOS_OCULTOS:
            continue
        valor = getattr(instancia, campo.attname)
        if campo.name in CAMPOS_IMAGEN and valor:
            valor = "imagen sha256:" + hashlib.sha256(valor.encode()).hexdigest()[:16]
        datos[campo.name] = valor if isinstance(valor, (int, float, bool, type(None))) else str(valor)
    return datos


def _entidad_de(instancia, usuario):
    if getattr(instancia, "entidad_id", None):
        return instancia.entidad_id
    if instancia._meta.model_name == "entidad":
        return instancia.pk
    return getattr(usuario, "entidad_id", None)


def registrar(accion, instancia=None, cambios=None, usuario=None):
    usuario = usuario or usuario_actual.get()
    RegistroAuditoria.objects.create(
        usuario=usuario,
        usuario_texto=getattr(usuario, "username", "") or "sistema",
        entidad_id=_entidad_de(instancia, usuario) if instancia is not None else getattr(usuario, "entidad_id", None),
        accion=accion,
        modelo=instancia._meta.label if instancia is not None else "",
        objeto_id=str(instancia.pk) if instancia is not None else "",
        objeto=str(instancia)[:255] if instancia is not None else "",
        cambios=cambios or {},
        ip=ip_actual.get(),
    )


@receiver(pre_save)
def _antes_de_guardar(sender, instance, **kwargs):
    if not _auditable(sender) or not instance.pk:
        return
    previo = sender._default_manager.filter(pk=instance.pk).first()
    instance._auditoria_previo = _valores(previo) if previo else None


@receiver(post_save)
def _despues_de_guardar(sender, instance, created, **kwargs):
    if not _auditable(sender) or kwargs.get("raw"):
        return
    nuevo = _valores(instance)
    if created:
        registrar(RegistroAuditoria.Accion.CREAR, instance, {k: [None, v] for k, v in nuevo.items()})
        return
    previo = getattr(instance, "_auditoria_previo", None) or {}
    cambios = {k: [previo.get(k), v] for k, v in nuevo.items() if previo.get(k) != v}
    if cambios:
        registrar(RegistroAuditoria.Accion.MODIFICAR, instance, cambios)


@receiver(post_delete)
def _despues_de_eliminar(sender, instance, **kwargs):
    if _auditable(sender):
        registrar(RegistroAuditoria.Accion.ELIMINAR, instance, {k: [v, None] for k, v in _valores(instance).items()})


@receiver(m2m_changed)
def _relacion_cambiada(sender, instance, action, pk_set, **kwargs):
    if action not in ("post_add", "post_remove", "post_clear") or not _auditable(type(instance)):
        return
    relacion = sender._meta.model_name
    registrar(RegistroAuditoria.Accion.MODIFICAR, instance, {relacion: [action.removeprefix("post_"), sorted(pk_set or [])]})


@receiver(user_logged_in)
def _ingreso(sender, request, user, **kwargs):
    registrar(RegistroAuditoria.Accion.INGRESO, usuario=user)


@receiver(user_logged_out)
def _salida(sender, request, user, **kwargs):
    if user:
        registrar(RegistroAuditoria.Accion.SALIDA, usuario=user)


@receiver(user_login_failed)
def _ingreso_fallido(sender, credentials, request=None, **kwargs):
    RegistroAuditoria.objects.create(
        usuario_texto=str(credentials.get("username", ""))[:150],
        accion=RegistroAuditoria.Accion.INGRESO_FALLIDO,
        ip=request.META.get("REMOTE_ADDR") if request else None,
    )
