try:
    from httpx2 import TransportError
except ImportError:
    from httpx import TransportError
from .services import evaluate_line_explanation
from .serializers import LineAnswerSerializer
from django.shortcuts import get_object_or_404
from google.genai.errors import APIError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from .serializers import DebugRequestSerializer,PractiseRequestSerializer,PracticeAnswerSerializer,SimplifyRequestSerializer
from .services import analyze_error, generate_practice,evaluate_practice,simplify_explanation
from .models import AnalysisRecord, Practise
from .line_exercises import get_line_exercise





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

        if request.user.is_authenticated:
            AnalysisRecord.objects.create(user=request.user, error_message=error_message, result=analysis)

        return Response(analysis)


class PracticeView(APIView):
    def post(self, request):
        serializer = PractiseRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        error_message = serializer.validated_data['error_message']
        language = serializer.validated_data['language']

        user = request.user if request.user.is_authenticated else None
        if user is None and not request.session.session_key:
            request.session.create()


        try:
            exercise = generate_practice(error_message, language=language)

        except APIError as exc:
            return Response(
                {"provider_status": exc.code, "detail": "Mashq yaratilmadi. Keyinroq qayta urinib ko‘ring."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        practice = Practise.objects.create(
            user=user,
            session_key="" if user else request.session.session_key,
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

        if request.user.is_authenticated:
            practices = Practise.objects.filter(user=request.user)
        else:
            practices = Practise.objects.filter(user__isnull=True, session_key=request.session.session_key)

        practice = get_object_or_404(practices, pk=serializer.validated_data["practice_id"])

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

        if practice.user_id is not None:
            practice.result = result
            practice.save(update_fields=["result"])

        return Response(result)


class SimplifyView(APIView):
    def post(self, request):
        serializer = SimplifyRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = simplify_explanation(
                serializer.validated_data["error_message"],
                serializer.validated_data["previous_cause"],
                language=serializer.validated_data["language"],
            )

        except APIError:
            return Response(
                {"detail": "Soddaroq tushuntirish olinmadi. Keyinroq qayta urinib ko‘ring."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(result)



class LineExerciseView(APIView):
    def get(self, request):
        exercise_id = request.query_params.get(
            "exercise_id",
            "missing-email",
        )
        exercise = get_line_exercise(exercise_id)

        if exercise is None:
            return Response(
                {"detail": "Mashq topilmadi."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "id": exercise["id"],
                "title": exercise["title"],
                "question": exercise["question"],
                "code": exercise["code"],
            }
        )




class LineAnswerView(APIView):
    def post(self, request):
        serializer = LineAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        exercise = get_line_exercise(data["exercise_id"])
        if exercise is None:
            return Response(
                {"detail": "Mashq topilmadi."},
                status=status.HTTP_404_NOT_FOUND,
            )

        selected_line = data["selected_line"]
        line_count = len(exercise["code"].splitlines())
        if selected_line > line_count:
            return Response(
                {"selected_line": ["Kodda bunday qator mavjud emas."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        correct = selected_line == exercise["correct_line"]
        result = {
            "exercise_id": exercise["id"],
            "selected_line": selected_line,
            "correct": correct,
        }

        if correct:
            result["feedback"] = exercise["explanation"]
        else:
            result["feedback"] = "Bu qator mos kelmadi. Yana urinib ko‘ring."
            result["hint"] = exercise["hint"]

        try:
            result["evaluation"] = evaluate_line_explanation(
                exercise,
                selected_line,
                data["explanation"],
                language=data["language"],
            )
            result["evaluation_status"] = "completed"
        except (APIError, TransportError, ValueError):
            result["evaluation"] = None
            result["evaluation_status"] = "unavailable"

        return Response(result)
