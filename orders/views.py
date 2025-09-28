from django.http import JsonResponse
from django.views import View

class OrderListView(View):
    def get(self, request):
        return JsonResponse({"orders": []})
