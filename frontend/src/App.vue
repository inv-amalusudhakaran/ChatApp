<script setup>
import { ref, onMounted } from 'vue';
import { isAuthenticated, storeTokensFromHash } from './services/auth';
import LoginView from './views/LoginView.vue';
import HomeView from './views/HomeView.vue';

const loggedIn = ref(false);

function checkAuth() {
  loggedIn.value = isAuthenticated();
}

onMounted(() => {
  if (storeTokensFromHash()) {
    loggedIn.value = true;
  } else {
    checkAuth();
  }
});
</script>

<template>
  <LoginView v-if="!loggedIn" @success="loggedIn = true" />
  <HomeView v-else @logout="loggedIn = false" />
</template>
