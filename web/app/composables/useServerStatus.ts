export type ServerStatus = 'checking' | 'waking' | 'ready' | 'unavailable'

const GIVE_UP_AFTER = 120_000
const ONE_TRY = 8_000
const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))

/**
 * Ask whether the API is awake. The free server sleeps, and can take a minute to answer.
 * Each try is short, because Netlify stops waiting after about 26 seconds.
 */
export async function wakeServer(
  report: (status: ServerStatus) => void,
  stopped: () => boolean = () => false,
): Promise<void> {
  const start = Date.now()
  report('checking')
  for (let pause = 2_000; !stopped(); pause = Math.min(pause * 1.5, 10_000)) {
    try {
      const response = await fetch('/api/v1/status', { signal: AbortSignal.timeout(ONE_TRY) })
      if (response.ok) return report('ready')
    } catch {
      // No answer yet. Keep trying.
    }
    if (stopped()) return
    if (Date.now() - start + pause > GIVE_UP_AFTER) return report('unavailable')
    report('waking')
    await wait(pause)
  }
}

export function useServerStatus() {
  const status = ref<ServerStatus>('checking')
  let run = 0
  const check = () => {
    const mine = ++run
    return wakeServer(
      (next) => (status.value = next),
      () => mine !== run,
    )
  }
  onMounted(check)
  onUnmounted(() => run++)
  return { status, check }
}
