<script setup lang="ts">
defineProps<{
  buyer: string
  port: string
  order: string
  cases: string
  sails: string
  /** A mark without a value is missing, and `waiting` says what for. */
  marks: { name: string; value?: string; waiting?: string }[]
}>()
</script>

<template>
  <article class="door">
    <h3 class="stencil">{{ buyer }}<br />{{ port }}</h3>
    <div class="order stencil">
      <p>{{ order }}<br />C/No {{ cases }}</p>
      <svg viewBox="0 0 44 36" role="img" aria-label="This way up">
        <path
          d="M11 0 20 12H14V28H8V12H2ZM33 0 42 12H36V28H30V12H24ZM2 31H42V35H2Z"
          fill="currentColor"
        />
      </svg>
    </div>
    <dl>
      <div v-for="mark in marks" :key="mark.name">
        <dt>{{ mark.name }}</dt>
        <dd v-if="mark.value" class="stencil">{{ mark.value }}</dd>
        <dd v-else class="missing">
          <span class="hidden-label">Missing: </span>{{ mark.waiting }}
        </dd>
      </div>
    </dl>
    <p class="count">
      {{ sails }}. {{ marks.filter((mark) => mark.value).length }} of {{ marks.length }} marks
      painted.
    </p>
  </article>
</template>
