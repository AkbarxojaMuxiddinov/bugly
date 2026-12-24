from rest_framework import serializers




class DebugRequestSerializer(serializers.Serializer):
    error_message = serializers.CharField(min_length=5, max_length=5000)
    language = serializers.ChoiceField(choices=("uz", "ru", "en"), default="uz")
    source_code = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=10000,
        trim_whitespace=False,
    ) 


class PractiseRequestSerializer(serializers.Serializer):
    error_message = serializers.CharField(min_length=5, max_length=5000)
    language = serializers.ChoiceField(choices=("uz", "ru", "en"), default="uz")


class PracticeAnswerSerializer(serializers.Serializer):
    practice_id = serializers.IntegerField(min_value=1)
    answer = serializers.CharField(
        min_length=3,
        max_length=3000,
    )


class SimplifyRequestSerializer(serializers.Serializer):
    error_message = serializers.CharField(min_length=5, max_length=5000)
    language = serializers.ChoiceField(choices=("uz", "ru", "en"), default="uz")
    previous_cause = serializers.CharField(max_length=5000)
