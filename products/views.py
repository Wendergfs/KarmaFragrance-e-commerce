from django.http import JsonResponse
from django.views import View

class ProductListView(View):
    def get(self, request):
        # Example response
        return JsonResponse({"products": []})
