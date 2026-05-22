from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from ai_engine.karmabot.engine import karmabot

@csrf_exempt
def karmabot_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=400)

    data = json.loads(request.body)
    user_text = data.get("message", "")

    if not user_text:
        return JsonResponse({"error": "message vide"}, status=400)

    response = karmabot(user_text)

    return JsonResponse({
        "response": response
    })
from ai_engine.pipeline.karmadetector_core import karmadetector_from_image
from django.core.files.storage import default_storage
import uuid
import os

@csrf_exempt
def karmadetector_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=400)

    if "image" not in request.FILES:
        return JsonResponse({"error": "image manquante"}, status=400)

    image_file = request.FILES["image"]

    filename = f"tmp/{uuid.uuid4()}.jpg"
    path = default_storage.save(filename, image_file)

    full_path = os.path.join(default_storage.location, path)

    result = karmadetector_from_image(full_path)

    return JsonResponse(result)
