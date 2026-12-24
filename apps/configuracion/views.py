from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View

from apps.core.menu import modulos_con_acceso
from apps.core.models import Entidad, Perfil, Secuencia, Usuario

from . import forms
from .mapa import PROCESOS, TIPOS
from .models import Catalogo, ElementoCatalogo, Parametro
from .permisos import SoloAdministrador


def _ctx(**extra):
    return {"modulo": "admin", **extra}


class Panel(SoloAdministrador, View):
    def get(self, request):
        procesos = []
        for nombre, items in PROCESOS:
            filas = [
                {"titulo": t, "tipo": TIPOS[tipo], "etapa": etapa, "url": reverse(url) if url else None}
                for t, tipo, etapa, url in items
            ]
            procesos.append({"nombre": nombre, "items": filas, "listos": sum(1 for f in filas if f["url"])})
        return render(request, "configuracion/panel.html", _ctx(procesos=procesos))


class Lista(SoloAdministrador, View):
    """Lista y edición genérica de un modelo de configuración."""

    modelo = None
    form_class = None
    titulo = ""
    columnas = []  # (atributo, encabezado)
    nombre_url = ""
    por_entidad = False
    solo_superusuario_crea = False

    def queryset(self, request):
        qs = self.modelo.objects.all()
        if self.por_entidad and not request.user.is_superuser:
            qs = qs.filter(entidad_id=request.user.entidad_id)
        return qs

    def form(self, request, instancia=None):
        kwargs = {"instance": instancia, "data": request.POST or None, "files": request.FILES or None}
        if "editor" in self.form_class.__init__.__code__.co_varnames:
            kwargs["editor"] = request.user
        return self.form_class(**kwargs)

    def puede_crear(self, request):
        return request.user.is_superuser or not self.solo_superusuario_crea

    def get(self, request, pk=None, nuevo=False):
        if pk or nuevo:
            if nuevo and not self.puede_crear(request):
                messages.error(request, "Solo el superusuario puede crear este registro.")
                return redirect(self.nombre_url)
            instancia = get_object_or_404(self.queryset(request), pk=pk) if pk else None
            return render(request, "configuracion/formulario.html", _ctx(titulo=self.titulo, form=self.form(request, instancia), volver=reverse(self.nombre_url), instancia=instancia))
        filas = [
            {"pk": o.pk, "valores": [self._valor(o, c) for c, _ in self.columnas]}
            for o in self.queryset(request)
        ]
        return render(request, "configuracion/lista.html", _ctx(
            titulo=self.titulo, encabezados=[e for _, e in self.columnas], filas=filas,
            nombre_url=self.nombre_url, puede_crear=self.puede_crear(request),
        ))

    def post(self, request, pk=None, nuevo=False):
        instancia = get_object_or_404(self.queryset(request), pk=pk) if pk else None
        form = self.form(request, instancia)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, "Guardado. El cambio quedó registrado en la auditoría.")
            return redirect(self.nombre_url)
        return render(request, "configuracion/formulario.html", _ctx(titulo=self.titulo, form=form, volver=reverse(self.nombre_url), instancia=instancia))

    @staticmethod
    def _valor(obj, atributo):
        display = getattr(obj, f"get_{atributo}_display", None)
        valor = display() if display else getattr(obj, atributo)
        if isinstance(valor, bool):
            return "Sí" if valor else "No"
        return valor if valor not in (None, "") else "—"


class Entidades(Lista):
    modelo, form_class, titulo, nombre_url = Entidad, forms.EntidadForm, "Entidades", "configuracion:entidades"
    columnas = [("codigo", "Código"), ("nombre", "Nombre"), ("tipo", "Tipo"), ("sector", "Sector"), ("activa", "Activa")]
    solo_superusuario_crea = True

    def queryset(self, request):
        qs = Entidad.objects.all()
        return qs if request.user.is_superuser else qs.filter(pk=request.user.entidad_id)


class Usuarios(Lista):
    modelo, form_class, titulo, nombre_url = Usuario, forms.UsuarioForm, "Usuarios", "configuracion:usuarios"
    columnas = [("username", "Usuario"), ("first_name", "Nombre"), ("last_name", "Apellido"), ("entidad", "Entidad"), ("is_active", "Activo")]
    por_entidad = True

    def queryset(self, request):
        return super().queryset(request).filter(is_superuser=False)


class Perfiles(Lista):
    """Cada centro u hospital define sus perfiles: qué módulos ven y qué opciones usan."""

    modelo, form_class, titulo, nombre_url = Perfil, forms.PerfilForm, "Perfiles", "configuracion:perfiles"
    columnas = [("nombre", "Nombre"), ("entidad", "Centro u hospital"), ("tipo_funcional", "Función"),
                ("resumen_modulos", "Módulos que ve"), ("cantidad_usuarios", "Usuarios")]
    por_entidad = True

    def queryset(self, request):
        return super().queryset(request).select_related("entidad").order_by("entidad__codigo", "nombre")

    def _matriz(self, marcados):
        return [
            {**m, "marcado": m["clave"] in marcados,
             "opciones": [{**o, "marcado": o["clave"] in marcados} for o in m["opciones"]]}
            for m in modulos_con_acceso()
        ]

    def _pantalla(self, request, form, instancia, marcados):
        usuarios = instancia.user_set.order_by("username") if instancia else []
        return render(request, "configuracion/perfil.html", _ctx(
            titulo=self.titulo, form=form, instancia=instancia, matriz=self._matriz(marcados),
            usuarios=usuarios, volver=reverse(self.nombre_url),
        ))

    def get(self, request, pk=None, nuevo=False):
        if not (pk or nuevo):
            return super().get(request)
        instancia = get_object_or_404(self.queryset(request), pk=pk) if pk else None
        return self._pantalla(request, self.form(request, instancia), instancia, set(instancia.accesos if instancia else []))

    def post(self, request, pk=None, nuevo=False):
        instancia = get_object_or_404(self.queryset(request), pk=pk) if pk else None
        form = self.form(request, instancia)
        marcados = set(request.POST.getlist("acceso"))
        if form.is_valid():
            # Una opción solo vale si su módulo está visible.
            accesos = []
            for m in modulos_con_acceso():
                if m["clave"] in marcados:
                    accesos.append(m["clave"])
                    accesos += [o["clave"] for o in m["opciones"] if o["clave"] in marcados]
            with transaction.atomic():
                perfil = form.save(commit=False)
                perfil.accesos = accesos
                perfil.save()
            messages.success(request, "Perfil guardado. El cambio quedó registrado en la auditoría.")
            return redirect(self.nombre_url)
        return self._pantalla(request, form, instancia, marcados)


class Secuencias(Lista):
    modelo, form_class, titulo, nombre_url = Secuencia, forms.SecuenciaForm, "Numeración", "configuracion:secuencias"
    columnas = [("entidad", "Entidad"), ("tipo", "Tipo"), ("prefijo", "Prefijo"), ("largo", "Dígitos"), ("siguiente", "Siguiente número")]
    por_entidad = True


class Catalogos(Lista):
    modelo, form_class, titulo, nombre_url = Catalogo, forms.CatalogoForm, "Catálogos", "configuracion:catalogos"
    columnas = [("nombre", "Catálogo"), ("codigo", "Código"), ("descripcion", "Descripción")]


class Elementos(SoloAdministrador, View):
    def get(self, request, catalogo, pk=None, nuevo=False):
        cat = get_object_or_404(Catalogo, pk=catalogo)
        if pk or nuevo:
            instancia = get_object_or_404(cat.elementos, pk=pk) if pk else None
            form = forms.ElementoForm(instance=instancia, catalogo=cat)
            return render(request, "configuracion/formulario.html", _ctx(titulo=f"{cat.nombre}: elemento", form=form, volver=reverse("configuracion:elementos", args=[cat.pk]), instancia=instancia))
        return render(request, "configuracion/elementos.html", _ctx(catalogo=cat, elementos=cat.elementos.all()))

    def post(self, request, catalogo, pk=None, nuevo=False):
        cat = get_object_or_404(Catalogo, pk=catalogo)
        instancia = get_object_or_404(cat.elementos, pk=pk) if pk else ElementoCatalogo(catalogo=cat)
        form = forms.ElementoForm(request.POST, instance=instancia, catalogo=cat)
        if form.is_valid():
            form.save()
            messages.success(request, "Guardado. El cambio quedó registrado en la auditoría.")
            return redirect("configuracion:elementos", cat.pk)
        return render(request, "configuracion/formulario.html", _ctx(titulo=f"{cat.nombre}: elemento", form=form, volver=reverse("configuracion:elementos", args=[cat.pk]), instancia=instancia))


class Parametros(SoloAdministrador, View):
    def entidad(self, request):
        if request.user.is_superuser:
            pk = request.GET.get("entidad") or request.POST.get("entidad")
            return get_object_or_404(Entidad, pk=pk) if pk else Entidad.objects.first()
        return request.user.entidad

    def render(self, request, entidad, form):
        entidades = Entidad.objects.all() if request.user.is_superuser else [entidad]
        return render(request, "configuracion/parametros.html", _ctx(form=form, entidad=entidad, entidades=entidades))

    def get(self, request):
        entidad = self.entidad(request)
        valores = dict(Parametro.objects.filter(entidad=entidad).values_list("clave", "valor"))
        return self.render(request, entidad, forms.ParametrosForm(valores=valores))

    def post(self, request):
        entidad = self.entidad(request)
        form = forms.ParametrosForm(request.POST)
        if not form.is_valid():
            return self.render(request, entidad, form)
        with transaction.atomic():
            for clave, valor in form.valores().items():
                actual = Parametro.objects.filter(entidad=entidad, clave=clave).first()
                if actual is None:
                    if valor != form.fields[clave].initial:
                        Parametro.objects.create(entidad=entidad, clave=clave, valor=valor)
                elif actual.valor != valor:
                    actual.valor = valor
                    actual.save()
        messages.success(request, "Parámetros guardados. Cada cambio quedó registrado en la auditoría.")
        return redirect(f"{reverse('configuracion:parametros')}?entidad={entidad.pk}")
