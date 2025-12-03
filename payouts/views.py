from rest_framework import viewsets
from .models import Payout
from .serializers import PayoutSerializer
from .tasks import process_payout


class PayoutViewSet(viewsets.ModelViewSet):
    queryset = Payout.objects.all()
    serializer_class = PayoutSerializer

    def perform_create(self, serializer):
        payout = serializer.save()
        process_payout.delay(str(payout.id))
