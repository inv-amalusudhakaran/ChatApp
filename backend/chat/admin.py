from django.contrib import admin
from .models import Room, Message


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('room', 'sender', 'text_preview', 'created_at')
    list_filter = ('room',)
    ordering = ('-created_at',)

    @admin.display(description='Text')
    def text_preview(self, obj):
        return (obj.text or '')[:60]
