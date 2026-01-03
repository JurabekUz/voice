from django.urls import path
from .views import VoicePredictAPIView, PredictHistoryListAPIView

urlpatterns = [
    path("predict/", VoicePredictAPIView.as_view(), name="voice-predict"),

    path(
        "predict-history/",
        PredictHistoryListAPIView.as_view(),
        name="predict-history-list",
    ),
]
