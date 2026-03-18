import os

from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status

from config.settings import BASE_DIR
from .filters import PredictHistoryFilter
from .models import Voice, DataModel, PredictHistory
from .one_model import ModelRegistry
from .serializers import PredictHistorySerializer, VoicePredictRequestSerializer, VoicePredictResponseSerializer, \
    PredictHistoryListSerializer
from .predictor import predict_with_model
from utils.exceptions import CommonException as AudioServiceException


class VoicePredictAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        summary="Predict voice from audio",
        description=(
                "Uploads an audio file and predicts the voice using the specified model."
        ),
        request=VoicePredictRequestSerializer,
        responses={
            201: VoicePredictResponseSerializer,
            400: OpenApiResponse(description="Invalid input"),
        },
    )
    def post(self, request):
        model_id = request.data.get("model_id")
        audio_file = request.FILES.get("audio_file")

        if not model_id or not audio_file:
            return Response(
                {"detail": "'model_id' and 'audio_file' are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 1. 404 Xatolikni clean usulda ushlash (DRY)
        data_model = get_object_or_404(DataModel, id=model_id, is_active=True)

        # 2. History yozuvini yaratib olamiz (bu faylni "media/" bazasiga saqlaydi)
        history = PredictHistory.objects.create(
            user=request.user,
            data_model=data_model,
            audio_file=audio_file,
            predicted_class="",
            confidence=0.0,
            audio_features={},
        )

        try:
            # 3. Modelni Registry dan olish
            # (DataModel modelida .h5 faylni saqlovchi FileField bor deb hisoblaymiz, uning manzili .path)
            # model_path = data_model.file.path
            model_path =  os.path.join(BASE_DIR, 'model_src/model.h5')
            service = ModelRegistry.get_service(model_path)

            # 4. Service ga to'g'ridan to'g'ri endigina saqlangan fayl yo'lini beramiz
            result = service.predict(file_path=history.audio_file.path)

            # 5. Voice bazadan topish (katta harflar va kichik harflarni e'tiborga olib qidirish yordam berishi mumkin: iexact)
            voice = Voice.objects.filter(code=result["idx"], is_active=True).first()

            # 6. Natijalarni saqlash (.save() ichida qaysi maydonlar yangilanishini bildirish DB ga yukni kamaytiradi)
            history.predicted_class = result["label"]
            history.confidence = result["confidence"]
            history.audio_features = result.get("audio_features", {})
            history.voice = voice
            history.save()

            return Response({
                "idx": result['idx'],
                "voice": voice.name if voice else None,
                "confidence": history.confidence,
                "audio_features": history.audio_features,
            }, status=status.HTTP_201_CREATED)

        except AudioServiceException as e:
            # ML jarayonida xatolik chiqsa (fayl buzuq, format xato va h.k), axlat bo'lmasligi uchun History ni o'chiramiz
            history.delete()
            return Response({"detail": str(e)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

        except Exception as e:
            # Server yoki DB kutilmagan xatoligi
            history.delete()
            return Response({"detail": "Internal server error occurred."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class PredictHistoryListAPIView(ListAPIView):
    serializer_class = PredictHistoryListSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_class = PredictHistoryFilter
    search_fields = [
        "predicted_class",
        "voice__name",
        "data_model__name",
    ]
    ordering_fields = [
        "created_at",
        "confidence",
        "id",
    ]
    ordering = ["-created_at"]

    def get_queryset(self):
        return PredictHistory.objects.filter(user=self.request.user)
