from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status

from .filters import PredictHistoryFilter
from .models import Voice, DataModel, PredictHistory
from .serializers import PredictHistorySerializer, VoicePredictRequestSerializer, VoicePredictResponseSerializer, \
    PredictHistoryListSerializer
from .predictor import predict_with_model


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
        model_code = request.data.get("model_id")
        audio_file = request.FILES.get("audio_file")

        if not model_code or not audio_file:
            return Response(
                {"detail": "model_code and audio_file are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        data_model = DataModel.objects.get(id=model_code, is_active=True)

        history = PredictHistory.objects.create(
            user=request.user,
            data_model=data_model,
            audio_file=audio_file,
            predicted_class="",
            confidence=0.0,
            audio_features={},   # vaqtincha
        )

        result = predict_with_model(
            data_model=data_model,
            audio_path=history.audio_file.path
        )

        print(result)

        voice = Voice.objects.filter(
            code=result["label"],
            is_active=True
        ).first()

        history.predicted_class = result["label"]
        history.confidence = result["confidence"]
        history.audio_features = result["audio_features"]
        history.voice = voice
        history.save()

        return Response({
            "voice": voice.name if voice else None,
            "confidence": history.confidence,
            "audio_features": history.audio_features,
        }, status=status.HTTP_201_CREATED)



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
