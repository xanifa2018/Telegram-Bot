from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from aiogram.types import Update
from bot import dp, bot

# views.py
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
import asyncio

from aiogram.types import Update
from bot import dp, bot

from asgiref.sync import async_to_sync
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from aiogram.types import Update
from bot import dp, bot

@csrf_exempt
def telegram_webhook(request):
    if request.method != "POST":
        return HttpResponse(status=405)

    try:
        update = Update.model_validate_json(request.body)
        async_to_sync(dp.feed_update)(bot, update)
    except Exception as e:
        print("Webhook error:", e)
        return HttpResponse(status=500)

    return HttpResponse("OK")