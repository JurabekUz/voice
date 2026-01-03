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


class VoicePredictRequestSerializer(serializers.Serializer):
    model_id = serializers.CharField()
    audio_file = serializers.FileField()


class VoicePredictResponseSerializer(serializers.Serializer):
    voice = serializers.CharField(allow_null=True)
    confidence = serializers.FloatField()
    audio_features = serializers.JSONField()


class PredictHistoryListSerializer(serializers.ModelSerializer):
    voice_name = serializers.CharField(source="voice.name", read_only=True)
    model_name = serializers.CharField(source="data_model.name", read_only=True)

    class Meta:
        model = PredictHistory
        fields = [
            "id",
            "voice",
            "voice_name",
            "data_model",
            "model_name",
            "predicted_class",
            "confidence",
            "audio_file",
            "audio_features",
            "created_at",
        ]

