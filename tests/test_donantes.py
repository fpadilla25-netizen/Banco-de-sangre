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
