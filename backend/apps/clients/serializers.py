from rest_framework import serializers

from .models import Client


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = [
            "id",
            "name",
            "phone",
            "email",
            "document",
            "birthday",
            "notes",
            "is_active",
        ]
        read_only_fields = ["id"]
