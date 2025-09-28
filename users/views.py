from django.http import JsonResponse
from django.views import View

class UserListView(View):
    def get(self, request):
        return JsonResponse({"users": []})
