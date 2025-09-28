from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

class ChatAIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        user_message = request.data.get('message', '')
        # Simple AI response (replace with real AI logic)
        response = {"reply": f"You said: {user_message}"}
        return Response(response)
