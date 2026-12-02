from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    """Liveness/readiness probe for the API."""

    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "kintsugi-api"})
