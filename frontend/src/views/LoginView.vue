<script setup>
import { ref, onMounted } from 'vue';
import { login, googleAuthUrl, parseTokensFromHash } from '../services/auth';

const emit = defineEmits(['success']);
const email = ref('');
const password = ref('');
const error = ref('');
const loading = ref(false);

onMounted(() => {
  const hash = window.location.hash.slice(1);
  if (hash && !parseTokensFromHash()) {
    const params = new URLSearchParams(hash);
    const err = params.get('error');
    if (err) {
      error.value = err === 'google_not_configured'
        ? 'Google sign-in is not configured.'
        : 'Google sign-in failed. Try again.';
      window.history.replaceState(null, '', window.location.pathname + window.location.search);
    }
  }
});

async function handleSubmit() {
  error.value = '';
  if (!email.value.trim()) {
    error.value = 'Email is required.';
    return;
  }
  if (!password.value) {
    error.value = 'Password is required.';
    return;
  }
  loading.value = true;
  try {
    await login(email.value.trim(), password.value);
    emit('success');
  } catch (err) {
    const msg = err.response?.data?.message ?? err.response?.data?.detail ?? err.message ?? 'Login failed.';
    error.value = typeof msg === 'object' ? JSON.stringify(msg) : msg;
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="page-center">
    <div class="card">
      <h1 class="page-title">Sign in</h1>
      <p class="page-subtitle">Email and password, or continue with Google.</p>

      <form class="form" @submit.prevent="handleSubmit">
        <div class="form-field">
          <label for="email">Email</label>
          <input
            id="email"
            v-model="email"
            type="email"
            autocomplete="email"
            placeholder="you@example.com"
            required
          />
        </div>
        <div class="form-field">
          <label for="password">Password</label>
          <input
            id="password"
            v-model="password"
            type="password"
            autocomplete="current-password"
            placeholder="••••••••"
            required
          />
        </div>
        <p v-if="error" class="form-error">{{ error }}</p>
        <button type="submit" class="btn" :disabled="loading">
          {{ loading ? 'Signing in…' : 'Sign in' }}
        </button>
        <div class="divider">or</div>
        <a :href="googleAuthUrl" class="btn btn-google">Sign in with Google</a>
      </form>
    </div>
  </div>
</template>
