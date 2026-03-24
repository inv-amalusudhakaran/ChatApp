<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue';
import api from '../services/api';
import { chatWebSocketUrl, DEFAULT_ROOM_SLUG } from '../services/chat';
import { logout, getStoredUser } from '../services/auth';

const emit = defineEmits(['logout']);

const user = getStoredUser();
const roomSlug = DEFAULT_ROOM_SLUG;
const messages = ref([]);
const draft = ref('');
const connected = ref(false);
const error = ref('');
const listEl = ref(null);
let socket = null;

function scrollToBottom() {
  nextTick(() => {
    const el = listEl.value;
    if (el) el.scrollTop = el.scrollHeight;
  });
}

async function loadHistory() {
  const { data } = await api.get(`chat/rooms/${roomSlug}/messages/`);
  messages.value = data;
  scrollToBottom();
}

function connectWs() {
  const token = localStorage.getItem('access');
  if (!token) return;
  socket = new WebSocket(chatWebSocketUrl(roomSlug, token));
  socket.onopen = () => {
    connected.value = true;
    error.value = '';
  };
  socket.onclose = () => {
    connected.value = false;
  };
  socket.onerror = () => {
    error.value = 'Chat connection error. Is the server running with WebSockets (Daphne)?';
  };
  socket.onmessage = (ev) => {
    try {
      const msg = JSON.parse(ev.data);
      if (msg.type === 'message' && msg.payload) {
        messages.value.push({
          id: msg.payload.id,
          text: msg.payload.text,
          sender_name: msg.payload.sender_name,
          sender_email: msg.payload.sender_email,
          created_at: msg.payload.created_at,
        });
        scrollToBottom();
      }
    } catch {
      /* ignore */
    }
  };
}

function send() {
  const text = draft.value.trim();
  if (!text || !socket || socket.readyState !== WebSocket.OPEN) return;
  socket.send(JSON.stringify({ message: text }));
  draft.value = '';
}

function handleLogout() {
  if (socket) {
    socket.close();
    socket = null;
  }
  logout();
  emit('logout');
}

onMounted(async () => {
  try {
    await loadHistory();
  } catch {
    error.value = 'Could not load messages. Run migrations and ensure you are logged in.';
  }
  connectWs();
});

onUnmounted(() => {
  if (socket) {
    socket.close();
    socket = null;
  }
});
</script>

<template>
  <div class="page-shell">
    <header class="page-header">
      <div>
        <h1>ChatApp</h1>
        <p v-if="user" class="user-line">{{ user.name || user.email }}</p>
      </div>
      <div class="header-actions">
        <span class="status" :class="{ on: connected }">{{ connected ? 'Live' : '…' }}</span>
        <button class="btn btn-outline" @click="handleLogout">Log out</button>
      </div>
    </header>
    <main class="page-main chat-page">
      <p v-if="error" class="form-error">{{ error }}</p>
      <div ref="listEl" class="chat-messages">
        <div
          v-for="m in messages"
          :key="m.id"
          class="chat-bubble"
          :class="{ mine: user && m.sender_email === user.email }"
        >
          <span class="meta">{{ m.sender_name || m.sender_email }}</span>
          <p class="text">{{ m.text }}</p>
        </div>
      </div>
      <form class="chat-input-row" @submit.prevent="send">
        <input
          v-model="draft"
          type="text"
          class="chat-input"
          placeholder="Type a message…"
          autocomplete="off"
          maxlength="4000"
        />
        <button type="submit" class="btn" :disabled="!connected || !draft.trim()">Send</button>
      </form>
    </main>
  </div>
</template>

<style scoped>
.user-line {
  font-size: 0.85rem;
  opacity: 0.75;
  margin-top: 0.15rem;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.status {
  font-size: 0.8rem;
  opacity: 0.6;
}

.status.on {
  color: #0d8050;
  opacity: 1;
  font-weight: 500;
}

.chat-page {
  display: flex;
  flex-direction: column;
  max-width: 720px;
  margin: 0 auto;
  height: calc(100vh - 5rem);
  padding-bottom: 1rem;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  border: 1px solid var(--color-border);
  border-radius: 10px;
  padding: 1rem;
  margin-bottom: 1rem;
  background: var(--color-background-soft, #f8f8f8);
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.chat-bubble {
  align-self: flex-start;
  max-width: 85%;
  padding: 0.55rem 0.85rem;
  border-radius: 10px;
  background: var(--color-background);
  border: 1px solid var(--color-border);
}

.chat-bubble.mine {
  align-self: flex-end;
  background: var(--vt-c-indigo, #2c3e50);
  color: #fff;
  border-color: transparent;
}

.chat-bubble.mine .meta {
  color: rgba(255, 255, 255, 0.85);
}

.meta {
  display: block;
  font-size: 0.75rem;
  opacity: 0.75;
  margin-bottom: 0.2rem;
}

.text {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}

.chat-input-row {
  display: flex;
  gap: 0.5rem;
}

.chat-input {
  flex: 1;
  padding: 0.65rem 0.85rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  font-size: 1rem;
  background: var(--color-background);
  color: var(--color-text);
}

.chat-input:focus {
  outline: none;
  border-color: var(--vt-c-indigo);
}
</style>
