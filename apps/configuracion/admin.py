from django.contrib import admin

from .models import Catalogo, ElementoCatalogo, Parametro

admin.site.register([Catalogo, ElementoCatalogo, Parametro])
