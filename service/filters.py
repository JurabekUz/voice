import django_filters
from .models import PredictHistory

class PredictHistoryFilter(django_filters.FilterSet):
    min_confidence = django_filters.NumberFilter(
        field_name="confidence", lookup_expr="gte"
    )
    max_confidence = django_filters.NumberFilter(
        field_name="confidence", lookup_expr="lte"
    )
    created_from = django_filters.DateTimeFilter(
        field_name="created_at", lookup_expr="gte"
    )
    created_to = django_filters.DateTimeFilter(
        field_name="created_at", lookup_expr="lte"
    )

    class Meta:
        model = PredictHistory
        fields = [
            "voice",
            "data_model",
            "predicted_class",
        ]
