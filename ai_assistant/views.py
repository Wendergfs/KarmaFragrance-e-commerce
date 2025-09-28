from django.http import JsonResponse
from django.views import View

class ChatAIView(View):
    def get(self, request):
        return JsonResponse({"message": "AI assistant endpoint works!"})
