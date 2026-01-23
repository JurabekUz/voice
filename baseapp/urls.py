from django.urls import path, include
from rest_framework import routers

from .views import MediaCreateView, VoiceViewSet, MediaDeleteView

router = routers.DefaultRouter(trailing_slash=False)
router.register('voices', VoiceViewSet)


urlpatterns = [
    path('media', MediaCreateView.as_view()),
    path('media/<int:pk>', MediaDeleteView.as_view()),

    path('', include(router.urls))
]