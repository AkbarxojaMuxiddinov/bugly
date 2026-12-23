from dbm.sqlite3 import error

from django.db.migrations import serializer
from django.shortcuts import render, get_object_or_404
from google.genai.errors import APIError
from requests import session
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

import analyzer
from .serializers import DebugRequestSerializer,PractiseRequestSerializer,PracticeAnswerSerializer
from .services import analyze_error, generate_practice,evaluate_practice
from .models import Practise

class DebugView(APIView):
    def post(self, request):
        serializer = DebugRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        error_message = serializer.validated_data['error_message']
        source_code = serializer.validated_data.get("source_code", "")

        try:
            analysis = analyze_error(
                error_message, source_code=source_code, language=serializer.validated_data["language"]
            )
        except APIError:
            return Response(
                {"detail": "AI tahlilini olishning imkoni bo‘lmadi. Keyinroq qayta urinib ko‘ring."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(analysis)


class PracticeView(APIView):
    def post(self, request):
        serializer = PractiseRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        error_message = serializer.validated_data['error_message']
        language = serializer.validated_data['language']

        if not request.session.session_key:
            request.session.create()


        try:
            exercise = generate_practice(error_message, language=language)

        except APIError as exc:
            return Response(
                {"provider_status": exc.code, "detail": "Mashq yaratilmadi. Keyinroq qayta urinib ko‘ring."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        practice = Practise.objects.create(
            session_key=request.session.session_key,
            question=exercise["question"],
            code=exercise["code"],
            expected_answer=exercise["expected_answer"],
            language=language,

        )

        return Response(
            {
                "id": practice.id,
                "question": practice.question,
                "code": practice.code,
            },
            status=status.HTTP_201_CREATED,
        )   




class PracticeAnswerView(APIView):
    def post(self, request):
        serializer = PracticeAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        practice = get_object_or_404(
            Practise,
            pk=serializer.validated_data["practice_id"],
            session_key=request.session.session_key,
        )

        try:
            result = evaluate_practice(
                practice,
                serializer.validated_data["answer"],
            )
        except APIError as exc:
            return Response(
                {"provider_status": exc.code, "detail": "Javobni tekshirish amalga oshmadi. Qayta urinib ko‘ring."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(result)
