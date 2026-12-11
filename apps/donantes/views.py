import json

from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.core.accesos import exige_opcion
from apps.core.models import Entidad, Secuencia

from . import forms, reglas
from .models import Asistencia, Donante

REGISTRO = exige_opcion("donantes", "Registro de donación")
BUSQUEDA = exige_opcion("donantes", "Búsqueda de información")

PASOS = [("asistencia", "Asistencia"), ("cuestionario", "Cuestionario"), ("examen", "Examen médico"),
         ("extraccion", "Extracción"), ("fin", "Reacciones y cierre")]


def _ctx(**extra):
    return {"modulo": "donantes", **extra}


def _tipos_documento():
    from apps.configuracion.models import ElementoCatalogo
    return ElementoCatalogo.objects.filter(catalogo__codigo="tipo_documento", activo=True)


def _paciente_elegido(form):
    from apps.pacientes.models import Paciente
    pk = form.data.get("paciente") if form.is_bound else None
    p = Paciente.objects.filter(pk=pk).select_related("tipo_documento").first() if pk else None
    return f"{p} · {p.tipo_documento.codigo} {p.numero_documento}" if p else ""


def _historial(donante):
    return donante.asistencias.select_related("entidad", "causa_rechazo").order_by("-llegada")


# ---------- Registro de donación ----------

@REGISTRO
def registro(request):
    form = forms.BuscarDocumentoForm(request.GET or None)
    donante, motivos, nueva = None, [], None
    if form.is_valid():
        donante = Donante.objects.filter(
            tipo_documento=form.cleaned_data["tipo_documento"],
            numero_documento=form.cleaned_data["numero_documento"].strip().upper(),
        ).first()
        if donante and request.user.entidad_id:
            motivos = reglas.elegibilidad(donante, request.user.entidad)
            nueva = forms.NuevaAsistenciaForm()
    abiertas = Asistencia.objects.para_usuario(request.user).filter(
        estado__in=[Asistencia.Estado.EN_CURSO, Asistencia.Estado.APTA]).select_related("donante")
    return render(request, "donantes/registro.html", _ctx(
        form=form, donante=donante, motivos=motivos, nueva=nueva, abiertas=abiertas, buscado=form.is_valid(),
        tipos_documento=_tipos_documento()))


@REGISTRO
def nueva_asistencia(request, donante):
    donante = get_object_or_404(Donante, pk=donante)
    if not request.user.entidad_id:
        messages.error(request, "Para atender una donación entra con un usuario de un centro (por ejemplo, «centro»). El superusuario no pertenece a ninguno.")
        return redirect("donantes:registro")
    form = forms.NuevaAsistenciaForm(request.POST or None)
    motivos = reglas.elegibilidad(donante, request.user.entidad, request.POST.get("clase") or Asistencia.Clase.SANGRE_TOTAL)
    if request.method == "POST" and not motivos and form.is_valid():
        a = form.save(commit=False)
        a.donante, a.entidad, a.atendido_por = donante, request.user.entidad, request.user
        a.save()
        messages.success(request, "Asistencia registrada. Sigue con el cuestionario.")
        return redirect("donantes:asistencia", a.pk)
    return render(request, "donantes/registro.html", _ctx(
        form=forms.BuscarDocumentoForm(initial={"tipo_documento": donante.tipo_documento_id, "numero_documento": donante.numero_documento}),
        donante=donante, motivos=motivos, nueva=form, abiertas=[], buscado=True, tipos_documento=_tipos_documento(),
        paciente_elegido=_paciente_elegido(form)))


@REGISTRO
def asistencia(request, pk):
    a = get_object_or_404(Asistencia.objects.para_usuario(request.user).select_related("donante"), pk=pk)
    accion = request.POST.get("accion")
    cuestionario = forms.CuestionarioForm(instance=a)
    examen = forms.ExamenForm(instance=a)
    rechazo = forms.RechazoForm(instance=a)
    extraccion = forms.ExtraccionForm(instance=a, initial=None if a.inicio_extraccion else {"inicio_extraccion": timezone.localtime().strftime("%Y-%m-%dT%H:%M")})
    reaccion = forms.ReaccionForm()
    fuera = reglas.evaluar_examen(a) if a.peso is not None else []

    if request.method == "POST":
        if accion == "cuestionario" and a.estado == Asistencia.Estado.EN_CURSO:
            cuestionario = forms.CuestionarioForm(request.POST, instance=a)
            if cuestionario.is_valid():
                cuestionario.save()
                return redirect("donantes:asistencia", a.pk)
        elif accion == "examen" and a.estado == Asistencia.Estado.EN_CURSO and a.cuestionario_ok:
            examen = forms.ExamenForm(request.POST, instance=a)
            if examen.is_valid():
                a = examen.save(commit=False)
                a.examinado_por = request.user
                fuera = reglas.evaluar_examen(a)
                if fuera:
                    a.save()
                    messages.error(request, "Hay valores fuera de rango: el donante no puede quedar apto. Registra el rechazo.")
                    return redirect("donantes:asistencia", a.pk)
                a.estado = Asistencia.Estado.APTA
                a.save()
                messages.success(request, "Apto. Sigue con la extracción y genera el número de donación.")
                return redirect("donantes:asistencia", a.pk)
        elif accion == "rechazar" and a.estado == Asistencia.Estado.EN_CURSO:
            rechazo = forms.RechazoForm(request.POST, instance=a)
            if rechazo.is_valid():
                a = rechazo.save(commit=False)
                a.estado = Asistencia.Estado.RECHAZADA
                a.examinado_por = a.examinado_por or request.user
                a.save()
                messages.success(request, "Rechazo registrado. No se asignó número de donación.")
                return redirect("donantes:asistencia", a.pk)
        elif accion == "numero" and a.estado == Asistencia.Estado.APTA and not a.numero_donacion:
            if not Secuencia.objects.filter(entidad=a.entidad, tipo=Secuencia.Tipo.DONACION).exists():
                messages.error(request, "Tu centro no tiene numeración de donaciones. Configúrala en Administración › Numeración.")
            else:
                with transaction.atomic():
                    a.numero_donacion = Secuencia.tomar_numero(a.entidad, Secuencia.Tipo.DONACION)
                    a.save(update_fields=["numero_donacion"])
                messages.success(request, f"Número de donación {a.numero_donacion}. Rotula la bolsa y los tubos con este número.")
            return redirect("donantes:asistencia", a.pk)
        elif accion == "extraccion" and a.estado == Asistencia.Estado.APTA:
            extraccion = forms.ExtraccionForm(request.POST, instance=a)
            if not a.numero_donacion:
                extraccion.is_valid()
                extraccion.add_error(None, "Primero genera el número de donación.")
            elif extraccion.is_valid():
                a = extraccion.save(commit=False)
                a.extraido_por = request.user
                a.estado = Asistencia.Estado.NO_TERMINADA if extraccion.cleaned_data["no_terminada"] else Asistencia.Estado.DONADA
                a.save()
                messages.success(request, "Extracción registrada.")
                return redirect("donantes:asistencia", a.pk)
        elif accion == "reaccion":
            reaccion = forms.ReaccionForm(request.POST)
            if reaccion.is_valid():
                r = reaccion.save(commit=False)
                r.asistencia, r.registrado_por = a, request.user
                r.save()
                messages.success(request, "Reacción registrada.")
                return redirect("donantes:asistencia", a.pk)

    if a.estado == Asistencia.Estado.EN_CURSO and not request.POST.get("accion") == "rechazar":
        sugerida = next((c for _, c in fuera), None)
        if sugerida:
            from apps.configuracion.models import ElementoCatalogo
            causa = ElementoCatalogo.objects.filter(catalogo__codigo="causa_rechazo", codigo=sugerida).first()
            if causa:
                rechazo = forms.RechazoForm(instance=a, initial={
                    "causa_rechazo": causa.pk, "rechazo_hasta": reglas.hasta_por_causa(causa),
                    "rechazo_detalle": "; ".join(t for t, _ in fuera)})
    duraciones = json.dumps({str(c.pk): c.duracion_dias for c in rechazo.fields["causa_rechazo"].queryset})
    paso = a.paso
    indice = [p for p, _ in PASOS].index(paso)
    return render(request, "donantes/asistencia.html", _ctx(
        a=a, d=a.donante, paso=paso, pasos=[(t, i < indice, i == indice) for i, (_, t) in enumerate(PASOS)],
        cuestionario=cuestionario, examen=examen, rechazo=rechazo, extraccion=extraccion, reaccion=reaccion,
        fuera=fuera, duraciones=duraciones, hoy=timezone.localdate(),
    ))


# ---------- Ficha del donante ----------

@REGISTRO
def donante_nuevo(request):
    inicial = {k: request.GET[k] for k in ("tipo_documento", "numero_documento") if request.GET.get(k)}
    from apps.configuracion.models import ElementoCatalogo
    chile = ElementoCatalogo.objects.filter(catalogo__codigo="pais", codigo="CL").first()
    if chile:
        inicial.setdefault("pais_nacimiento", chile.pk)
    form = forms.DonanteForm(request.POST or None, initial=inicial, editor=request.user)
    if request.method == "POST" and form.is_valid():
        d = form.save(commit=False)
        d.entidad_registro = request.user.entidad if request.user.entidad_id else form.cleaned_data["centro"]
        d.save()
        messages.success(request, f"Donante {d.numero} registrado.")
        destino = "donantes:registro" if request.user.entidad_id else "donantes:ficha"
        if destino == "donantes:ficha":
            return redirect(destino, d.pk)
        return redirect(f"{_url(destino)}?tipo_documento={d.tipo_documento_id}&numero_documento={d.numero_documento}")
    return render(request, "donantes/donante_form.html", _ctx(form=form, titulo="Nueva ficha de donante"))


@BUSQUEDA
def donante_editar(request, pk):
    d = get_object_or_404(Donante, pk=pk)
    form = forms.DonanteForm(request.POST or None, instance=d)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Ficha actualizada. El cambio quedó registrado en la auditoría.")
        return redirect("donantes:ficha", d.pk)
    return render(request, "donantes/donante_form.html", _ctx(form=form, titulo=f"Editar ficha · {d}", donante=d))


def _url(nombre, *args):
    from django.urls import reverse
    return reverse(nombre, args=args)


# ---------- Búsqueda de información ----------

@BUSQUEDA
def busqueda(request):
    por = request.GET.get("por", "documento")
    valor = (request.GET.get("valor") or "").strip()
    resultados = None
    if valor:
        qs = Donante.objects.select_related("tipo_documento")
        if por == "documento":
            qs = qs.filter(numero_documento__icontains=valor.upper().replace(".", ""))
        elif por == "nombre":
            for parte in valor.split():
                qs = qs.filter(Q(nombres__unaccent__icontains=parte) | Q(apellido_paterno__unaccent__icontains=parte)
                               | Q(apellido_materno__unaccent__icontains=parte))
        elif por == "donante":
            qs = qs.filter(numero__iexact=valor)
        elif por == "donacion":
            qs = qs.filter(asistencias__numero_donacion__iexact=valor)
        resultados = list(qs.distinct()[:50])
        if len(resultados) == 1:
            return redirect("donantes:ficha", resultados[0].pk)
    return render(request, "donantes/busqueda.html", _ctx(por=por, valor=valor, resultados=resultados))


@BUSQUEDA
def ficha(request, pk):
    d = get_object_or_404(Donante.objects.select_related(
        "tipo_documento", "identidad_genero", "pueblo_originario", "pais_nacimiento", "region", "entidad_registro"), pk=pk)
    vigente = reglas.rechazo_vigente(d)
    proxima = reglas.proxima_fecha(d, request.user.entidad) if request.user.entidad_id else None
    return render(request, "donantes/ficha.html", _ctx(
        d=d, historial=_historial(d), vigente=vigente, proxima=proxima, hoy=timezone.localdate()))


# ---------- Paciente por el que dona (reposición) ----------

@REGISTRO
def buscar_paciente(request):
    from apps.pacientes.models import Paciente

    qs = Paciente.objects.select_related("tipo_documento")
    nombre = (request.GET.get("nombre") or "").strip()
    numero = (request.GET.get("numero_documento") or "").strip().upper()
    if numero:
        qs = qs.filter(numero_documento__icontains=numero)
        if request.GET.get("tipo_documento"):
            qs = qs.filter(tipo_documento_id=request.GET["tipo_documento"])
    elif nombre:
        for parte in nombre.split():
            qs = qs.filter(Q(nombres__unaccent__icontains=parte) | Q(apellido_paterno__unaccent__icontains=parte)
                           | Q(apellido_materno__unaccent__icontains=parte))
    else:
        qs = qs.none()
    return render(request, "donantes/_pacientes.html", {"pacientes": qs[:20], "buscado": bool(nombre or numero)})


@REGISTRO
def nuevo_paciente(request):
    form = forms.PacienteRapidoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        p = form.save(commit=False)
        p.entidad_registro = request.user.entidad or Entidad.objects.first()
        p.save()
        return render(request, "donantes/_pacientes.html", {"pacientes": [p], "buscado": True, "recien": p})
    return render(request, "donantes/_paciente_nuevo.html", {"form": form})
