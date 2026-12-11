from datetime import date, timedelta

import pytest
from django.core.management import call_command
from django.utils import timezone

from apps.configuracion.models import ElementoCatalogo, Parametro
from apps.donantes import reglas
from apps.donantes.models import Asistencia, Donante
from apps.core.models import Entidad, Usuario


@pytest.fixture
def demo(db):
    call_command("crear_demo")
    return {"centro": Entidad.objects.get(codigo="CS01"), "u": Usuario.objects.get(username="centro")}


def el(cat, cod):
    return ElementoCatalogo.objects.get(catalogo__codigo=cat, codigo=cod)


def nuevo_donante(**extra):
    datos = dict(entidad_registro=Entidad.objects.get(codigo="CS01"), tipo_documento=el("tipo_documento", "RUN"),
                 numero_documento="11111111-1", nombres="Ana", apellido_paterno="Prueba", fecha_nacimiento=date(1990, 1, 1),
                 sexo="M", identidad_genero=el("identidad_genero", "M"), pueblo_originario=el("pueblo_originario", "NIN"),
                 pais_nacimiento=el("pais", "CL"))
    datos.update(extra)
    return Donante.objects.create(**datos)


def test_numero_de_donante_correlativo(demo):
    d = nuevo_donante()
    assert d.numero == f"DN{d.pk:06d}"


def test_sexo_de_referencia_trans_con_terapia_estable(demo):
    d = nuevo_donante(sexo="H", identidad_genero=el("identidad_genero", "MT"), terapia_hormonal="estable")
    assert d.sexo_referencia == "M"
    d.terapia_hormonal = "menos"
    assert d.sexo_referencia == "H"


def test_intervalo_y_rechazo_vigente(demo):
    juan = Donante.objects.get(numero_documento="12345678-5")  # donó hace 60 días (hombre: 90)
    motivos = reglas.elegibilidad(juan, demo["centro"])
    assert any("intervalo" in m for m in motivos)
    Parametro.objects.create(entidad=demo["centro"], clave="intervalo_st_hombre_dias", valor=30)
    assert reglas.elegibilidad(juan, demo["centro"]) == []


def test_edad_minima(demo):
    d = nuevo_donante(fecha_nacimiento=date.today() - timedelta(days=365 * 17))
    assert any("edad mínima" in m for m in reglas.elegibilidad(d, demo["centro"]))


def test_flujo_completo_apto_con_numero(client, demo):
    client.force_login(demo["u"])
    d = nuevo_donante()
    r = client.post(f"/donantes/registro/donante/{d.pk}/asistencia/", {
        "llegada": timezone.localtime().strftime("%Y-%m-%dT%H:%M"), "clase": "ST", "tipo": "altruista",
        "tipo_aferesis": el("tipo_aferesis", "PLQ").pk})
    a = Asistencia.objects.get(donante=d)
    assert r.status_code == 302 and a.estado == "en_curso" and a.tipo_aferesis is None  # sangre total ignora la aféresis
    client.post(f"/donantes/registro/asistencia/{a.pk}/", {"accion": "cuestionario", "consejeria_vih": "on", "cuestionario_ok": "on"})
    client.post(f"/donantes/registro/asistencia/{a.pk}/", {"accion": "examen", "peso": "60", "pas": "120", "pad": "80",
                                                           "pulso": "70", "temperatura": "36.5", "hemoglobina": "13.0"})
    a.refresh_from_db()
    assert a.estado == "apta" and a.numero_donacion is None
    extraccion = {"accion": "extraccion", "bolsa": el("tipo_bolsa", "Q-TB").pk, "lote_bolsa": "L1",
                  "inicio_extraccion": timezone.localtime().strftime("%Y-%m-%dT%H:%M"), "volumen_ml": "450", "brazo": "izq"}
    client.post(f"/donantes/registro/asistencia/{a.pk}/", extraccion)
    a.refresh_from_db()
    assert a.estado == "apta"  # sin número de donación no se graba
    client.post(f"/donantes/registro/asistencia/{a.pk}/", {"accion": "numero"})
    a.refresh_from_db()
    primero = a.numero_donacion
    assert primero.startswith("D")
    client.post(f"/donantes/registro/asistencia/{a.pk}/", {"accion": "numero"})
    a.refresh_from_db()
    assert a.numero_donacion == primero  # no se reasigna
    client.post(f"/donantes/registro/asistencia/{a.pk}/", extraccion)
    a.refresh_from_db()
    assert a.estado == "donada"
    assert reglas.elegibilidad(d, demo["centro"])


def test_reposicion_exige_paciente_y_lo_busca(client, demo):
    from apps.pacientes.models import Paciente

    client.force_login(demo["u"])
    d = nuevo_donante()
    base = {"llegada": timezone.localtime().strftime("%Y-%m-%dT%H:%M"), "clase": "ST", "tipo": "reposicion"}
    # La ventana de búsqueda no puede quedar dentro del formulario de asistencia (formularios anidados rompen el envío).
    html = client.get("/donantes/registro/", {"tipo_documento": d.tipo_documento.pk, "numero_documento": d.numero_documento}).content.decode()
    formulario = html.split('action="/donantes/registro/donante/', 1)[1].split("</form>", 1)[0]
    assert "<form" not in formulario and "ventana-paciente" in html
    r = client.post(f"/donantes/registro/donante/{d.pk}/asistencia/", base)
    assert r.status_code == 200 and not Asistencia.objects.filter(donante=d).exists()
    r = client.post("/donantes/registro/pacientes/nuevo/", {"tipo_documento": el("tipo_documento", "RUN").pk,
                                                            "numero_documento": "9876543-3", "nombres": "Rosa", "apellido_paterno": "Muñoz"})
    p = Paciente.objects.get(numero_documento="9876543-3")
    assert "Rosa" in client.get("/donantes/registro/pacientes/buscar/", {"nombre": "munoz"}).content.decode()
    assert "Rosa" in client.get("/donantes/registro/pacientes/buscar/", {"numero_documento": "9876543"}).content.decode()
    client.post(f"/donantes/registro/donante/{d.pk}/asistencia/", {**base, "paciente": p.pk})
    assert Asistencia.objects.get(donante=d).paciente == p


def test_hb_baja_no_queda_apto_ni_recibe_numero(client, demo):
    client.force_login(demo["u"])
    d = nuevo_donante()
    a = Asistencia.objects.create(entidad=demo["centro"], donante=d, llegada=timezone.now(), atendido_por=demo["u"], cuestionario_ok=True)
    client.post(f"/donantes/registro/asistencia/{a.pk}/", {"accion": "examen", "peso": "60", "pas": "120", "pad": "80",
                                                           "pulso": "70", "temperatura": "36.5", "hemoglobina": "11.0"})
    a.refresh_from_db()
    assert a.estado == "en_curso" and a.numero_donacion is None
    causa = el("causa_rechazo", "HB")
    client.post(f"/donantes/registro/asistencia/{a.pk}/", {"accion": "rechazar", "causa_rechazo": causa.pk,
                                                           "rechazo_hasta": (date.today() + timedelta(days=90)).isoformat()})
    a.refresh_from_db()
    assert a.estado == "rechazada"
    assert any("Rechazo vigente" in m for m in reglas.elegibilidad(d, demo["centro"]))


def test_busqueda_por_nombre_y_ficha(client, demo):
    client.force_login(demo["u"])
    r = client.get("/donantes/busqueda/", {"por": "nombre", "valor": "maria gonzalez"})  # sin tildes
    assert r.status_code == 302
    html = client.get(r.url).content.decode()
    assert "Concepción" in html and "Rechazada" in html and "Aceptada" in html


def test_umt_no_entra_a_donantes(client, demo):
    client.force_login(Usuario.objects.get(username="umt"))
    assert client.get("/donantes/registro/").status_code == 404
    assert client.get("/donantes/busqueda/").status_code == 404


def _datos_donante(**extra):
    datos = {"tipo_documento": el("tipo_documento", "RUN").pk, "numero_documento": "15911476-7", "nombres": "Felipe",
             "apellido_paterno": "Prueba", "fecha_nacimiento": "1985-03-25", "sexo": "H",
             "identidad_genero": el("identidad_genero", "H").pk, "terapia_hormonal": "no",
             "pueblo_originario": el("pueblo_originario", "NIN").pk, "pais_nacimiento": el("pais", "CL").pk,
             "direccion": "Santa Isabel 477", "comuna": "Santiago", "region": el("region", "RM").pk}
    datos.update(extra)
    return datos


def test_crear_donante_como_usuario_de_centro(client, demo):
    client.force_login(demo["u"])
    r = client.post("/donantes/registro/donante/nuevo/", _datos_donante())
    assert r.status_code == 302
    assert Donante.objects.get(numero_documento="15911476-7").entidad_registro == demo["centro"]


def test_superusuario_sin_centro_elige_el_centro(client, demo):
    client.force_login(Usuario.objects.get(username="admin"))
    r = client.post("/donantes/registro/donante/nuevo/", _datos_donante())
    assert r.status_code == 200 and "Centro que registra" in r.content.decode()
    assert not Donante.objects.filter(numero_documento="15911476-7").exists()
    r = client.post("/donantes/registro/donante/nuevo/", _datos_donante(centro=demo["centro"].pk))
    assert r.status_code == 302
    assert Donante.objects.get(numero_documento="15911476-7").entidad_registro == demo["centro"]


# ---------- RUN con dígito verificador ----------

def test_run_normaliza_y_valida_digito():
    from django.core.exceptions import ValidationError

    from apps.core.documentos import RUN, normalizar
    assert normalizar(RUN, "12.345.678-5") == "12345678-5"
    assert normalizar(RUN, "123456785") == "12345678-5"
    assert normalizar(RUN, "7654321-6") == "7654321-6"
    for malo in ["12345678-4", "12345678", "123-4", "ABCDEFGH-1"]:
        with pytest.raises(ValidationError):
            normalizar(RUN, malo)
    assert normalizar("libre", "ab-123") == "AB-123"


def test_registro_pide_digito_verificador_correcto(client, demo):
    client.force_login(demo["u"])
    run = el("tipo_documento", "RUN")
    assert run.formato == "run"
    r = client.get("/donantes/registro/", {"tipo_documento": run.pk, "numero_documento": "12345678", "numero_documento_dv": "4"})
    assert "debería ser 5" in r.content.decode()
    r = client.get("/donantes/registro/", {"tipo_documento": run.pk, "numero_documento": "12345678", "numero_documento_dv": "5"})
    assert "Juan Carlos" in r.content.decode()
    pas = el("tipo_documento", "PAS")
    r = client.get("/donantes/registro/", {"tipo_documento": pas.pk, "numero_documento": "X123"})
    assert "debería ser" not in r.content.decode() and "Crear ficha" in r.content.decode()


def test_ficha_nueva_rechaza_run_invalido(client, demo):
    from apps.donantes.forms import DonanteForm
    datos = {"tipo_documento": el("tipo_documento", "RUN").pk, "numero_documento": "22222222", "numero_documento_dv": "1"}
    f = DonanteForm(datos)
    f.is_valid()
    assert "numero_documento" in f.errors


# ---------- Pasos navegables, correcciones, número y etiquetas ----------

def _hasta_apto(client, d):
    client.post(f"/donantes/registro/donante/{d.pk}/asistencia/", {
        "llegada": timezone.localtime().strftime("%Y-%m-%dT%H:%M"), "clase": "ST", "tipo": "altruista"})
    a = Asistencia.objects.get(donante=d)
    url = f"/donantes/registro/asistencia/{a.pk}/"
    client.post(url, {"accion": "cuestionario", "consejeria_vih": "on", "cuestionario_ok": "on"})
    client.post(url, {"accion": "examen", "peso": "60", "pas": "120", "pad": "80", "pulso": "70", "temperatura": "36.5", "hemoglobina": "13.0"})
    a.refresh_from_db()
    return a, url


def test_numero_se_asigna_en_examen_e_imprime_etiquetas(client, demo):
    client.force_login(demo["u"])
    a, url = _hasta_apto(client, nuevo_donante())
    assert a.estado == "apta" and a.paso == "examen"
    assert "Asignar número de donación" in client.get(url).content.decode()
    r = client.post(url, {"accion": "numero"})
    assert r.status_code == 302 and "ver=examen" in r["Location"] and "imprimir=1" not in r["Location"]
    a.refresh_from_db()
    assert a.paso == "extraccion"
    html = client.get(r["Location"]).content.decode()
    assert "Imprimir etiquetas" in html and a.numero_donacion in html
    hoja = client.get(f"{url}etiquetas/").content.decode()
    assert hoja.count('class="etiqueta"') == 6 and "<svg" in hoja
    a.refresh_from_db()
    assert a.etiquetas_impresas == 1


def test_impresion_automatica_al_asignar(client, demo):
    Parametro.objects.create(entidad=demo["centro"], clave="imprimir_etiquetas_al_asignar", valor=True)
    client.force_login(demo["u"])
    a, url = _hasta_apto(client, nuevo_donante())
    r = client.post(url, {"accion": "numero"})
    assert "imprimir=1" in r["Location"]
    assert "etiquetas/?auto=1" in client.get(r["Location"]).content.decode()


def test_pasos_hechos_se_ven_y_se_corrigen_con_auditoria(client, demo):
    from apps.auditoria.models import RegistroAuditoria
    client.force_login(demo["u"])
    a, url = _hasta_apto(client, nuevo_donante())
    client.post(url, {"accion": "numero"})
    client.post(url, {"accion": "extraccion", "bolsa": el("tipo_bolsa", "Q-TB").pk, "lote_bolsa": "L1",
                      "inicio_extraccion": timezone.localtime().strftime("%Y-%m-%dT%H:%M"), "volumen_ml": "450", "brazo": "izq"})
    a.refresh_from_db()
    assert a.estado == "donada"
    for paso in ["asistencia", "cuestionario", "examen", "extraccion"]:
        html = client.get(url, {"ver": paso}).content.decode()
        assert f"?ver={paso}&editar=1" in html
    assert 'name="accion" value="editar_examen"' in client.get(url, {"ver": "examen", "editar": "1"}).content.decode()
    examen = {"accion": "editar_examen", "ver": "examen", "peso": "60", "pas": "120", "pad": "80", "pulso": "70", "temperatura": "36.5"}
    # Con Hb fuera de rango no se guarda la corrección.
    r = client.post(url, {**examen, "hemoglobina": "10.0"})
    assert "no habría quedado apto" in r.content.decode()
    a.refresh_from_db()
    assert str(a.hemoglobina) == "13.0"
    r = client.post(url, {**examen, "hemoglobina": "13.4"})
    assert r.status_code == 302
    a.refresh_from_db()
    assert str(a.hemoglobina) == "13.4"
    assert RegistroAuditoria.objects.filter(modelo__icontains="asistencia", objeto_id=str(a.pk), accion="modificar").exists()
    # Corregir la extracción.
    r = client.post(url, {"accion": "editar_extraccion", "ver": "extraccion", "bolsa": el("tipo_bolsa", "Q-TB").pk, "lote_bolsa": "L2",
                          "inicio_extraccion": timezone.localtime().strftime("%Y-%m-%dT%H:%M"), "volumen_ml": "440", "brazo": "der"})
    a.refresh_from_db()
    assert a.lote_bolsa == "L2" and a.volumen_ml == 440 and a.estado == "donada"


def test_codigo_de_barras_code128():
    from apps.core.codigos import code128_svg
    svg = code128_svg("D0000001")
    assert svg.startswith("<svg") and svg.count("<rect") == 10 * 3 + 4  # (inicio + 8 caracteres + control) × 3 barras + stop con 4


# ---------- Datos incorporados del video (ficha, examen, extracción, contadores) ----------

def test_tipo_de_donante_y_contadores(demo):
    d = nuevo_donante()
    assert d.tipo_donante == "nuevo" and d.total_donaciones == 0
    ahora = timezone.now()

    def donacion(dias, clase="ST"):
        return Asistencia.objects.create(donante=d, entidad=demo["centro"], llegada=ahora - timedelta(days=dias), clase=clase,
                                         estado="donada", inicio_extraccion=ahora - timedelta(days=dias), atendido_por=demo["u"])
    donacion(400)
    assert d.tipo_donante == "repetido"
    donacion(200)
    donacion(30, "AF")
    Asistencia.objects.create(donante=d, entidad=demo["centro"], llegada=ahora, estado="rechazada", atendido_por=demo["u"])
    assert d.tipo_donante == "habitual" and d.tipo_donante_texto == "Donante habitual"
    assert d.total_donaciones == 3 and d.total_ofrecimientos == 4
    assert d.donaciones_12m_sangre_total == 1 and d.donaciones_12m_aferesis == 1
    assert d.ultima_donacion.date() == (ahora - timedelta(days=30)).date()
    assert d.ultimo_contacto == ahora
    Parametro.objects.create(entidad=demo["centro"], clave="donaciones_donante_habitual", valor=5)
    assert d.tipo_donante == "repetido"


def test_nombre_social_se_muestra_y_se_busca(client, demo):
    d = nuevo_donante(nombres="Juan Andrés", nombre_social="Antonia")
    assert str(d).startswith("Antonia")
    client.force_login(demo["u"])
    r = client.get("/donantes/busqueda/", {"por": "nombre", "valor": "antonia"})
    assert r.status_code == 302 and f"/{d.pk}/" in r["Location"]


def test_buscar_por_numero_de_donante_en_registro(client, demo):
    client.force_login(demo["u"])
    juan = Donante.objects.get(numero_documento="12345678-5")
    r = client.get("/donantes/registro/", {"tipo_documento": el("tipo_documento", "RUN").pk, "numero_documento": juan.numero.lower()})
    assert "Juan Carlos" in r.content.decode()


def test_examen_y_extraccion_con_datos_nuevos_kit_solo_aferesis(client, demo):
    from apps.donantes.forms import ExtraccionForm
    client.force_login(demo["u"])
    d = nuevo_donante()
    a, url = _hasta_apto(client, d)
    assert a.lugar_colecta.codigo == "SEDE"
    assert "vencimiento_kit" not in ExtraccionForm(instance=a).fields  # sangre total: sin kit
    assert ExtraccionForm(instance=a).fields["bolsa"].queryset.filter(codigo__istartswith="KIT").count() == 0
    af = Asistencia(clase="AF")
    assert ExtraccionForm(instance=af).fields["vencimiento_kit"].required
    examen = {"accion": "editar_examen", "ver": "examen", "peso": "60", "pas": "120", "pad": "80", "pulso": "70", "temperatura": "36.5",
              "hemoglobina": "13.0", "altura_cm": "165", "hematocrito": "41.5", "medicacion": "Aspirina",
              "restriccion_productos": [el("restriccion_producto", "NO-PLQ").pk]}
    client.post(url, examen)
    a.refresh_from_db()
    assert a.altura_cm == 165 and list(a.restriccion_productos.values_list("codigo", flat=True)) == ["NO-PLQ"]
    client.post(url, {"accion": "numero"})
    client.post(url, {"accion": "extraccion", "bolsa": el("tipo_bolsa", "Q-TB").pk, "lote_bolsa": "L1", "serie_bolsa": "S9",
                      "equipo_balanza": el("equipo_balanza", "BA-01").pk, "duracion_min": "9", "pas_extraccion": "115",
                      "pad_extraccion": "75", "pulso_extraccion": "80", "retiro_donante": "10:45",
                      "incidentes": [el("incidente_extraccion", "FLUJO").pk, el("incidente_extraccion", "HEMA").pk],
                      "inicio_extraccion": timezone.localtime().strftime("%Y-%m-%dT%H:%M"), "volumen_ml": "450", "brazo": "izq"})
    a.refresh_from_db()
    assert a.estado == "donada" and a.duracion_min == 9 and a.equipo_balanza.codigo == "BA-01" and a.incidentes.count() == 2
