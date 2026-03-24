const WS_BASE = 'ws://127.0.0.1:8000';

export function chatWebSocketUrl(roomSlug, token) {
  const t = encodeURIComponent(token);
  return `${WS_BASE}/ws/chat/${roomSlug}/?token=${t}`;
}

export const DEFAULT_ROOM_SLUG = 'general';
