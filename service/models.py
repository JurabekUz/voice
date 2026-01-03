from django.db import models
from django.contrib.postgres.fields import JSONField

from baseapp.models import Voice
from model.models import DataModel
from users.models import User


def upload_voice_file(instance, filename):
    return f"voice_inputs/{instance.user_id}/{filename}"


class PredictHistory(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="voice_predictions"
    )
    voice = models.ForeignKey(
        Voice,
        on_delete=models.CASCADE,
        related_name="predictions",
        null=True,
        blank=True
    )
    data_model = models.ForeignKey(
        DataModel,
        on_delete=models.PROTECT,
        related_name="predictions"
    )

    audio_file = models.FileField(upload_to="voice_inputs/")
    predicted_class = models.CharField(max_length=255)
    confidence = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    audio_features = models.JSONField()

    class Meta:
        ordering = ["-id"]


