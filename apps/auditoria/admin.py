from django.contrib import admin

from .models import RegistroAuditoria


@admin.register(RegistroAuditoria)
class RegistroAuditoriaAdmin(admin.ModelAdmin):
    list_display = ["fecha", "usuario_texto", "entidad", "accion", "modelo", "objeto"]
    list_filter = ["accion", "entidad"]
    search_fields = ["usuario_texto", "objeto", "modelo"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
