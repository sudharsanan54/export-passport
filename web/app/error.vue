<script setup lang="ts">
import type { NuxtError } from '#app'

const props = defineProps<{ error: NuxtError }>()
const missing = computed(() => (props.error.status ?? 404) === 404)
useSeoMeta({
  title: () => (missing.value ? 'Page not found' : 'Something went wrong') + ' | Export Passport',
  robots: 'noindex',
})
</script>

<template>
  <SiteHeader />
  <main class="home">
    <div>
      <h1 class="stencil">{{ missing ? 'No page at this address' : 'Something went wrong' }}</h1>
      <p class="lead">
        {{ missing ? 'Check the link, or start from the home page.' : 'Try again in a minute.' }}
      </p>
      <p><a class="go" href="/">Go to the home page</a></p>
    </div>
  </main>
</template>
