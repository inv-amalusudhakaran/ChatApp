import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser

from .models import Room, Message


@database_sync_to_async
def get_room(slug):
    try:
        return Room.objects.get(slug=slug)
    except Room.DoesNotExist:
        return None


@database_sync_to_async
def save_message(room, user, text):
    return Message.objects.create(room=room, sender=user, text=text)


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_slug = self.scope['url_route']['kwargs']['room_slug']
        self.group_name = f'chat_{self.room_slug}'
        user = self.scope['user']

        if isinstance(user, AnonymousUser) or not user.is_authenticated:
            await self.close(code=4001)
            return

        room = await get_room(self.room_slug)
        if not room:
            await self.close(code=4004)
            return

        self.room = room
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if getattr(self, 'group_name', None):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        try:
            payload = json.loads(text_data)
        except json.JSONDecodeError:
            return
        text = (payload.get('message') or '').strip()
        if not text:
            return

        user = self.scope['user']
        msg = await save_message(self.room, user, text)
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'chat_event',
                'data': {
                    'id': msg.id,
                    'text': msg.text,
                    'sender_email': user.email,
                    'sender_name': user.name or user.email,
                    'created_at': msg.created_at.isoformat(),
                },
            },
        )

    async def chat_event(self, event):
        await self.send(text_data=json.dumps({'type': 'message', 'payload': event['data']}))
