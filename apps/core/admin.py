from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Entidad, Perfil, Secuencia, Usuario


@admin.register(Entidad)
class EntidadAdmin(admin.ModelAdmin):
    list_display = ["codigo", "nombre", "tipo", "sector", "activa"]
    list_filter = ["tipo", "sector", "activa"]
    search_fields = ["codigo", "nombre"]


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ["name", "tipo_funcional"]
    list_filter = ["tipo_funcional"]
    filter_horizontal = ["permissions"]


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ["username", "first_name", "last_name", "entidad", "is_active"]
    list_filter = ["entidad", "is_active", "groups"]
    fieldsets = UserAdmin.fieldsets + (("Entidad", {"fields": ["entidad"]}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Entidad", {"fields": ["entidad"]}),)


@admin.register(Secuencia)
class SecuenciaAdmin(admin.ModelAdmin):
    list_display = ["entidad", "tipo", "prefijo", "largo", "siguiente"]
    list_filter = ["entidad", "tipo"]
