from rest_framework import serializers
from .models import Room, Message


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ('id', 'slug', 'name')


class MessageSerializer(serializers.ModelSerializer):
    sender_email = serializers.EmailField(source='sender.email', read_only=True)
    sender_name = serializers.CharField(source='sender.name', read_only=True)

    class Meta:
        model = Message
        fields = ('id', 'room', 'sender', 'sender_email', 'sender_name', 'text', 'created_at')
        read_only_fields = ('id', 'sender', 'created_at', 'sender_email', 'sender_name')
