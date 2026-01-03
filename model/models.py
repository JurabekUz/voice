from django.db import models
from django.utils.translation import gettext_lazy as _


class DataModel(models.Model):
    title = models.CharField(max_length=250, verbose_name=_("Nomi"))
    description = models.TextField(verbose_name=_("Tavsif/Izoh"))
    code = models.CharField(
        max_length=10,
        unique=True,
        verbose_name=_("Model code")
    )
    file = models.FileField(upload_to="models/")
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Model")
        verbose_name_plural = _("Modellar")
        ordering = ["-id"]

    def __str__(self):
        return f"{self.title} ({self.code})"
