from django.contrib import admin

from service.models import PredictHistory

@admin.register(PredictHistory)
class PredictHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'data_model', 'predicted_class', 'confidence', 'created_at')
