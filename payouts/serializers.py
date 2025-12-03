from rest_framework import serializers
from .models import Payout, PayoutStatus


class PayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payout
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        return value

    def validate_currency(self, value: str):
        value = value.upper()
        if len(value) != 3:
            raise serializers.ValidationError("Currency must be 3-letter ISO code.")
        return value

    def validate_status(self, value):
        # На создание нельзя сразу ставить SUCCESS/FAILED
        if self.instance is None and value not in (PayoutStatus.PENDING, PayoutStatus.PROCESSING):
            raise serializers.ValidationError("New payout must start in pending or processing state.")
        return value
