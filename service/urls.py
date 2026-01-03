from django.urls import path
from .views import VoicePredictAPIView

urlpatterns = [
    path("predict/", VoicePredictAPIView.as_view(), name="voice-predict"),
]
