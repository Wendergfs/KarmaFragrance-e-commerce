from django.shortcuts import render
from django.views import View
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .utils import predict_image_file

@method_decorator(csrf_exempt, name='dispatch')
class ChatAIView(View):
    """ AI Assistant view for chat and image detection """

    def get(self, request):
        return render(request, "ai_assistant/chat.html")

    def post(self, request):
        message = request.POST.get("message", "")
        image_file = request.FILES.get("image")

        if image_file:
            result = predict_image_file(image_file)
        else:
            result = {"response": f"Received message: {message}"}

        return JsonResponse(result)
