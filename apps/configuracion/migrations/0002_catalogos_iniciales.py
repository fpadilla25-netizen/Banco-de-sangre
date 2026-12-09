from django.db import migrations

CATALOGOS = {
    ("tipo_documento", "Tipos de documento", "Identificación de donantes y pacientes; único en todo el sistema."): [
        ("RUN", "RUN"), ("PAS", "Pasaporte"), ("NIP", "NIP (número de identificación provisorio)"),
        ("IPE", "IPE (identificador provisorio de extranjero)"), ("RUNM", "RUN materno + correlativo (recién nacido)"),
        ("NN", "NN provisorio"), ("OTRO", "Otro documento"),
    ],
    ("identidad_genero", "Identidad de género", "Ley 21.120; alimenta el REM."): [
        ("H", "Hombre"), ("M", "Mujer"), ("HT", "Hombre trans"), ("MT", "Mujer trans"),
        ("NB", "No binario"), ("NI", "No informa"),
    ],
    ("pueblo_originario", "Pueblos originarios", "Reconocidos por ley (Ley 19.253, Ley 21.273 y Ley 21.606)."): [
        ("AIM", "Aymara"), ("ATA", "Atacameño (Lickanantay)"), ("CHA", "Chango"), ("COL", "Colla"),
        ("DIA", "Diaguita"), ("KAW", "Kawésqar"), ("MAP", "Mapuche"), ("QUE", "Quechua"),
        ("RAP", "Rapa Nui"), ("SEL", "Selk'nam"), ("YAG", "Yagán"), ("NIN", "Ninguno"), ("NI", "No informa"),
    ],
    ("pais", "Países", "País de nacimiento. Lista inicial; agrega los que necesites."): [
        ("CL", "Chile"), ("AR", "Argentina"), ("BO", "Bolivia"), ("BR", "Brasil"), ("CO", "Colombia"),
        ("CU", "Cuba"), ("EC", "Ecuador"), ("ES", "España"), ("HT", "Haití"), ("MX", "México"),
        ("PE", "Perú"), ("PY", "Paraguay"), ("DO", "República Dominicana"), ("UY", "Uruguay"),
        ("VE", "Venezuela"), ("US", "Estados Unidos"), ("CN", "China"), ("XX", "Otro"),
    ],
    ("prevision", "Previsión", "Ficha del paciente; define si es beneficiario (REM A17)."): [
        ("FA", "FONASA A"), ("FB", "FONASA B"), ("FC", "FONASA C"), ("FD", "FONASA D"), ("ISA", "ISAPRE"),
        ("CAP", "Capredena"), ("DIP", "Dipreca"), ("PAR", "Particular"), ("OTR", "Otra"),
    ],
    ("tipo_atencion", "Tipos de atención", "Cada petición; REM A17."): [
        ("CER", "Cerrada (hospitalizado)"), ("ABI", "Abierta (ambulatorio)"), ("URG", "Urgencia"),
    ],
}


def crear(apps, schema_editor):
    Catalogo = apps.get_model("configuracion", "Catalogo")
    Elemento = apps.get_model("configuracion", "ElementoCatalogo")
    for (codigo, nombre, descripcion), elementos in CATALOGOS.items():
        cat, _ = Catalogo.objects.get_or_create(codigo=codigo, defaults={"nombre": nombre, "descripcion": descripcion})
        for orden, (cod, nom) in enumerate(elementos, start=1):
            Elemento.objects.get_or_create(catalogo=cat, codigo=cod, defaults={"nombre": nom, "orden": orden})


class Migration(migrations.Migration):
    dependencies = [("configuracion", "0001_initial")]
    operations = [migrations.RunPython(crear, migrations.RunPython.noop)]
