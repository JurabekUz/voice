from django.contrib import admin

from .models import DataModel

@admin.register(DataModel)
class DataModelAdmin(admin.ModelAdmin):
    list_display = ('title', 'description', 'created_at', 'updated_at', 'code')
    search_fields = ('title', 'description')
    ordering = ('-created_at',)


