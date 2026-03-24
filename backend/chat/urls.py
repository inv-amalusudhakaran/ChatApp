from django.urls import path
from .views import RoomListView, MessageListView

urlpatterns = [
    path('chat/rooms/', RoomListView.as_view()),
    path('chat/rooms/<slug:slug>/messages/', MessageListView.as_view()),
]
