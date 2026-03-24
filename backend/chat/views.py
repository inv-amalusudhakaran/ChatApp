from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Room, Message
from .serializers import RoomSerializer, MessageSerializer


class RoomListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RoomSerializer
    queryset = Room.objects.all()


class MessageListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = MessageSerializer

    def get_queryset(self):
        slug = self.kwargs['slug']
        return Message.objects.select_related('sender', 'room').filter(room__slug=slug)
