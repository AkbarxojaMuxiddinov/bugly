from json import JSONDecodeError, loads

from datetime import timedelta
from logging import getLogger
from smtplib import SMTPException
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_POST

from analyzer.models import AnalysisRecord, Practise
from .forms import RecoveryForm, RegistrationForm
from .models import RecoveryEmail

logger = getLogger(__name__)


def read_body(request):
    try:
        data = loads(request.body)
    except (JSONDecodeError, UnicodeDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {key: value for key, value in data.items() if isinstance(value, str)}


def user_data(user):
    return {"id": user.pk, "username": user.get_username()}


@never_cache
@require_GET
def csrf_token(request):
    return JsonResponse({"csrf_token": get_token(request)})


@never_cache
@require_POST
@csrf_protect
def register(request):
    if request.user.is_authenticated:
        return JsonResponse({"detail": "Avval akkauntdan chiqing."}, status=409)

    form = RegistrationForm(read_body(request))
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    try:
        with transaction.atomic():
            user = form.save()
            RecoveryEmail.objects.create(user=user, address=form.cleaned_data["email"])
    except IntegrityError:
        return JsonResponse({"detail": "Foydalanuvchi nomi yoki email band."}, status=409)

    login(request, user)
    return JsonResponse({"user": user_data(user), "csrf_token": get_token(request)}, status=201)


@never_cache
@require_POST
@csrf_protect
def sign_in(request):
    form = AuthenticationForm(request, data=read_body(request))
    if not form.is_valid():
        return JsonResponse({"detail": "Foydalanuvchi nomi yoki parol xato."}, status=400)

    user = form.get_user()
    login(request, user)
    return JsonResponse({"user": user_data(user), "csrf_token": get_token(request)})


@never_cache
@require_POST
@csrf_protect
def sign_out(request):
    logout(request)
    return JsonResponse({"user": None, "csrf_token": get_token(request)})


@never_cache
@require_GET
def profile(request):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Akkauntga kiring."}, status=401)
    return JsonResponse({"user": user_data(request.user)})


@never_cache
@require_GET
def history(request):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Akkauntga kiring."}, status=401)

    analyses = AnalysisRecord.objects.filter(user=request.user).order_by("-id")
    practices = Practise.objects.filter(user=request.user).order_by("-id")
    return JsonResponse({
        "analyses": list(analyses.values("id", "error_message", "result", "created_at")[:30]),
        "practices": list(practices.values("id", "question", "code", "result", "created_at")[:30]),
    })


@never_cache
@require_POST
@csrf_protect
def request_password_reset(request):
    form = RecoveryForm(read_body(request))
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    now = timezone.now()
    accounts = RecoveryEmail.objects.filter(
        address=form.cleaned_data["email"].lower(),
        user__is_active=True,
    )
    updated = accounts.exclude(last_requested_at__gt=now - timedelta(minutes=1)).update(
        last_requested_at=now,
    )
    if updated:
        account = accounts.select_related("user").first()
        if account and account.user.has_usable_password():
            token = default_token_generator.make_token(account.user)
            home = reverse("home")
            base = settings.PUBLIC_BASE_URL.rstrip("/")
            url = base + home if base else request.build_absolute_uri(home)
            url += "#" + urlencode({"reset_uid": account.user_id, "reset_token": token})
            try:
                send_mail(
                    "Bugly — parolni tiklash",
                    f"Bugly parolingizni yangilash uchun havolani oching. Havola 1 soat amal qiladi.\n\n{url}",
                    settings.DEFAULT_FROM_EMAIL,
                    [account.address],
                )
            except (SMTPException, OSError) as exc:
                logger.warning("Bugly mail failure: %s, SMTP code %s", type(exc).__name__, getattr(exc, "smtp_code", None))
    return JsonResponse({"accepted": True}, status=202)


@never_cache
@require_POST
@csrf_protect
def confirm_password_reset(request):
    data = read_body(request)
    uid = data.get("uid", "")
    if not (uid.isascii() and uid.isdecimal() and len(uid) <= 18):
        return JsonResponse({"code": "invalid_link"}, status=400)

    with transaction.atomic():
        user = get_user_model().objects.select_for_update().filter(pk=int(uid), is_active=True).first()
        if user is None or not default_token_generator.check_token(user, data.get("token", "")):
            return JsonResponse({"code": "invalid_link"}, status=400)

        form = SetPasswordForm(user, data)
        if not form.is_valid():
            return JsonResponse({"errors": form.errors.get_json_data()}, status=400)
        form.save()

    if request.user.pk == user.pk:
        logout(request)
    return JsonResponse({"changed": True})
