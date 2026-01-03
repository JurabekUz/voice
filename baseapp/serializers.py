from rest_framework.serializers import ModelSerializer, Serializer, ListField, ImageField, SerializerMethodField
from .models import Voice, Media


class VoiceSerializer(ModelSerializer):
    class Meta:
        model = Voice
        exclude = ['is_active']


class VoiceListSerializer(ModelSerializer):
    short_description = SerializerMethodField()

    class Meta:
        model = Voice
        fields = ['id', 'name', 'short_description']

    def get_short_description(self, obj):
        return obj.description[:100] + "..."


class VoiceCreateUpdateSerializer(ModelSerializer):
    class Meta:
        model = Voice
        fields = ["id", "name", "description"]



class MediaSerializer(ModelSerializer):
    class Meta:
        model = Media
        fields = ["id", "name", "file"]





