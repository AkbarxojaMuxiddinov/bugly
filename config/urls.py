from analyzer.views import LineAnswerView, LineExerciseView, SimplifyView
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

from analyzer.views import DebugView,PracticeView,PracticeAnswerView,SimplifyView

urlpatterns = [
    path("api/line-exercise/", LineExerciseView.as_view(), name="line-exercise"),
    path("api/line-exercise/answer/", LineAnswerView.as_view(), name="line-exercise-answer"),
    path("api/simplify/", SimplifyView.as_view(), name="debug-simplify"),
    path("api/accounts/", include("accounts.urls")),
    path('', TemplateView.as_view(template_name='analyzer/index.html'), name='home'),
    path('admin/', admin.site.urls),
    path("api/debug/", DebugView.as_view(), name="debug"),
    path("api/practice/", PracticeView.as_view(), name="practice"),
    path("api/practice/answer/",PracticeAnswerView.as_view(),name="practice-answer",),
]
