from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from model.models import DataModel
from utils.serializers import SelectTitleSerializer


# Create your views here.
class DataModelSelectView(APIView):
    def get(self, request, *args, **kwargs):
        queryset = DataModel.objects.filter(
            is_active=True
        ).only('id', 'title')
        serializer = SelectTitleSerializer(queryset, many=True)
        return Response(data=serializer.data, status=status.HTTP_200_OK)
