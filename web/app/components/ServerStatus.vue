<script setup lang="ts">
const { status, check } = useServerStatus()
const words = {
  checking: 'Checking the server.',
  waking: 'The server is waking up. This can take about a minute.',
  ready: 'The server is ready.',
  unavailable: 'The server is not answering. Try again in a few minutes.',
}
</script>

<template>
  <div class="status">
    <p role="status" :data-status="status">{{ words[status] }}</p>
    <button v-if="status === 'unavailable'" class="go" type="button" @click="check">
      Try again
    </button>
  </div>
</template>
