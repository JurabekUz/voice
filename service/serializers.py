from rest_framework import serializers
from .models import PredictHistory


class PredictHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PredictHistory
        fields = [
            "id",
            "voice",
            "audio_file",
            "predicted_class",
            "confidence",
            "created_at",
        ]
        read_only_fields = [
            "predicted_class",
            "confidence",
            "created_at",
        ]
