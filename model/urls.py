from django.urls import path
from model.views import DataModelSelectView

urlpatterns = [
    path('models/select', DataModelSelectView.as_view(), name='predicts'),
]
