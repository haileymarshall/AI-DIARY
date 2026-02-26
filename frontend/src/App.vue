<template>
  <div class="app">
    <div class="paper-texture"></div>
    <div class="ink-bleed"></div>

    <!-- Header -->
    <header class="header">
      <div class="header-inner">
        <div class="logo">
          <span class="logo-mark">✦</span>
          <div class="logo-text-group">
            <span class="logo-title">AI Diary</span>
            <span class="logo-sub">on-chain · private · forever</span>
          </div>
        </div>
        <button class="connect-btn" @click="connectWallet" :class="{ connected: walletAddress }">
          <span class="btn-dot" :class="{ active: walletAddress }"></span>
          <span v-if="!walletAddress">Connect Wallet</span>
          <span v-else>{{ shortAddress }}</span>
        </button>
      </div>
    </header>

    <!-- Hero -->
    <section class="hero">
      <div class="hero-date">{{ todayDate }}</div>
      <h1 class="hero-title">Your thoughts,<br /><em>understood</em> by AI,<br />sealed on-chain.</h1>
      <p class="hero-sub">Write anything. The AI reads between the lines — your mood, a summary, and a word of encouragement. All stored privately on GenLayer.</p>
    </section>

    <!-- Entry Form -->
    <section class="write-section">
      <div class="notebook-card">
        <div class="notebook-lines"></div>
        <div class="notebook-inner">
          <div class="write-header">
            <span class="write-date">{{ todayDate }}</span>
            <span class="write-label">Dear Diary...</span>
          </div>
          <textarea
            v-model="entryText"
            class="diary-input"
            placeholder="Write what's on your mind today. Be honest — the AI won't judge you..."
            rows="6"
            :disabled="isSubmitting || !walletAddress"
          ></textarea>
          <div class="write-footer">
            <span class="char-count" :class="{ warning: entryText.length > 400 }">
              {{ entryText.length }} chars
            </span>
            <button
              class="submit-btn"
              @click="addEntry"
              :disabled="isSubmitting || !entryText.trim() || !walletAddress"
            >
              <span v-if="!isSubmitting">Seal Entry →</span>
              <span v-else class="loading-dots">
                <span>·</span><span>·</span><span>·</span>
              </span>
            </button>
          </div>

          <div v-if="!walletAddress" class="status info">
            🦊 Connect MetaMask to begin writing.
          </div>
          <div v-else-if="statusMessage" class="status" :class="statusType">
            {{ statusMessage }}
          </div>
        </div>
      </div>
    </section>

    <!-- Entries -->
    <section class="entries-section">
      <div class="entries-header">
        <h2 class="entries-title">Past Entries</h2>
        <button class="refresh-btn" @click="loadEntries" :disabled="isLoading || !walletAddress">
          {{ isLoading ? 'Loading...' : '↺ Refresh' }}
        </button>
      </div>

      <div v-if="!walletAddress" class="empty-state">
        <span class="empty-icon">📖</span>
        <p>Connect your wallet to see your diary entries.</p>
      </div>

      <div v-else-if="isLoading && entries.length === 0" class="loading-state">
        <div class="ink-spinner"></div>
        <p>Reading your diary...</p>
      </div>

      <div v-else-if="!isLoading && entries.length === 0" class="empty-state">
        <span class="empty-icon">🖊</span>
        <p>No entries yet. Write your first one above.</p>
      </div>

      <div v-else class="entries-list">
        <div
          v-for="(entry, index) in reversedEntries"
          :key="index"
          class="entry-card"
          :class="moodClass(entry.mood)"
        >
          <div class="entry-top">
            <div class="entry-meta">
              <span class="entry-num">Entry #{{ reversedEntries.length - index }}</span>
              <span class="mood-badge">{{ moodEmoji(entry.mood) }} {{ entry.mood }}</span>
            </div>
          </div>

          <div class="entry-original">
            <span class="entry-label">What you wrote</span>
            <p class="entry-text">{{ entry.text }}</p>
          </div>

          <div class="entry-divider"></div>

          <div class="entry-ai">
            <div class="ai-block">
              <span class="ai-label">AI Summary</span>
              <p class="ai-text">{{ entry.summary }}</p>
            </div>
            <div class="ai-block motivation">
              <span class="ai-label">💌 For you</span>
              <p class="ai-text motivation-text">{{ entry.motivation }}</p>
            </div>
          </div>

          <div class="entry-footer">
            <span class="chain-badge">⛓ Sealed on GenLayer</span>
          </div>
        </div>
      </div>
    </section>

    <footer class="footer">
      <p>Built on <strong>GenLayer</strong> · Your thoughts, your chain · Studionet</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { createClient } from 'genlayer-js'
import { studionet } from 'genlayer-js/chains'
import { TransactionStatus } from 'genlayer-js/types'

// ─── Config ─────────────────────────────────────────────────────────────────
const CONTRACT_ADDRESS = import.meta.env.VITE_CONTRACT_ADDRESS as `0x${string}`
console.log('AI Diary contract:', CONTRACT_ADDRESS)

// ─── State ──────────────────────────────────────────────────────────────────
const entryText = ref('')
const entries = ref<{ text: string; mood: string; summary: string; motivation: string }[]>([])
const isSubmitting = ref(false)
const isLoading = ref(false)
const statusMessage = ref('')
const statusType = ref<'success' | 'error' | 'info'>('info')
const walletAddress = ref<string>('')

let client: any = null

// ─── Computed ────────────────────────────────────────────────────────────────
const reversedEntries = computed(() => [...entries.value].reverse())
const shortAddress = computed(() =>
  walletAddress.value
    ? `${walletAddress.value.slice(0, 6)}...${walletAddress.value.slice(-4)}`
    : ''
)
const todayDate = computed(() => {
  return new Date().toLocaleDateString('en-US', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
  })
})

// ─── Wallet ──────────────────────────────────────────────────────────────────
async function connectWallet() {
  if (!(window as any).ethereum) {
    alert('MetaMask is not installed. Please install it from metamask.io')
    return
  }
  try {
    const accounts = await (window as any).ethereum.request({ method: 'eth_requestAccounts' })
    walletAddress.value = accounts[0]

    client = createClient({
      chain: studionet,
      account: walletAddress.value as `0x${string}`,
    })

    try {
      await (window as any).ethereum.request({
        method: 'wallet_switchEthereumChain',
        params: [{ chainId: '0xF22F' }],
      })
    } catch (switchError: any) {
      if (switchError.code === 4902) {
        await (window as any).ethereum.request({
          method: 'wallet_addEthereumChain',
          params: [{
            chainId: '0xF22F',
            chainName: 'GenLayer Studio',
            nativeCurrency: { name: 'GEN', symbol: 'GEN', decimals: 18 },
            rpcUrls: ['https://studio.genlayer.com/api'],
          }],
        })
      }
    }

    ;(window as any).ethereum.on('accountsChanged', (accounts: string[]) => {
      walletAddress.value = accounts[0] || ''
      if (walletAddress.value) {
        client = createClient({
          chain: studionet,
          account: walletAddress.value as `0x${string}`,
        })
      }
      loadEntries()
    })

    await loadEntries()
  } catch (e: any) {
    console.error('Wallet connection failed:', e)
  }
}

// ─── Parse entries ───────────────────────────────────────────────────────────
function parseEntries(raw: any): { text: string; mood: string; summary: string; motivation: string }[] {
  if (typeof raw === 'string') {
    try { raw = JSON.parse(raw) } catch { return [] }
  }
  if (!Array.isArray(raw)) return []

  return raw.map((item: any) => {
    if (item instanceof Map) {
      return {
        text: item.get('text') ?? '',
        mood: item.get('mood') ?? '',
        summary: item.get('summary') ?? '',
        motivation: item.get('motivation') ?? '',
      }
    }
    if (item && typeof item === 'object' && !Array.isArray(item)) {
      return {
        text: item.text ?? '',
        mood: item.mood ?? '',
        summary: item.summary ?? '',
        motivation: item.motivation ?? '',
      }
    }
    if (Array.isArray(item)) {
      return { text: item[0] ?? '', mood: item[1] ?? '', summary: item[2] ?? '', motivation: item[3] ?? '' }
    }
    return { text: '', mood: '', summary: '', motivation: '' }
  }).filter(e => e.text !== '')
}

// ─── Load entries ────────────────────────────────────────────────────────────
async function loadEntries() {
  if (!client || !walletAddress.value) return
  isLoading.value = true
  try {
    const result = await client.readContract({
      address: CONTRACT_ADDRESS,
      functionName: 'get_entries',
      args: [walletAddress.value],
      to: CONTRACT_ADDRESS,
    })
    console.log('Diary entries raw:', result)
    entries.value = parseEntries(result)
  } catch (e) {
    console.error('Failed to load entries:', e)
  } finally {
    isLoading.value = false
  }
}

// ─── Add entry ───────────────────────────────────────────────────────────────
async function addEntry() {
  const text = entryText.value.trim()
  if (!text || isSubmitting.value || !walletAddress.value || !client) return

  isSubmitting.value = true
  statusMessage.value = '⏳ Sending to GenLayer AI... this may take a minute.'
  statusType.value = 'info'

  try {
    const txResponse = await client.writeContract({
      address: CONTRACT_ADDRESS,
      functionName: 'add_entry',
      args: [text],
      value: 0,
    })

    const txHash = (
      typeof txResponse === 'string'
        ? txResponse
        : txResponse?.hash ?? txResponse?.transactionHash ?? txResponse
    ) as `0x${string}`

    if (!txHash) throw new Error('No transaction hash returned.')

    statusMessage.value = '⛓ Entry submitted! Waiting for AI consensus...'

    await client.waitForTransactionReceipt({
      hash: txHash,
      status: TransactionStatus.ACCEPTED,
      retries: 100,
      interval: 5000,
    })

    await loadEntries()

    const latest = entries.value[entries.value.length - 1]
    if (latest) {
      statusMessage.value = `✅ Entry sealed! Mood: ${latest.mood}`
      statusType.value = 'success'
    }

    entryText.value = ''
  } catch (e: any) {
    console.error(e)
    statusMessage.value = '❌ Error: ' + (e?.message || 'Transaction failed. Please try again.')
    statusType.value = 'error'
  } finally {
    isSubmitting.value = false
  }
}

// ─── Helpers ─────────────────────────────────────────────────────────────────
function moodClass(mood: string) {
  const m = mood?.toLowerCase()
  if (['happy', 'excited', 'grateful'].includes(m)) return 'mood-warm'
  if (['sad', 'anxious'].includes(m)) return 'mood-cool'
  return 'mood-neutral'
}

function moodEmoji(mood: string) {
  const map: Record<string, string> = {
    happy: '☀️', sad: '🌧', neutral: '🌤', excited: '✨', anxious: '🌀', grateful: '🌸'
  }
  return map[mood?.toLowerCase()] ?? '📝'
}

// ─── Lifecycle ───────────────────────────────────────────────────────────────
onMounted(async () => {
  if ((window as any).ethereum) {
    const accounts = await (window as any).ethereum.request({ method: 'eth_accounts' })
    if (accounts.length > 0) {
      walletAddress.value = accounts[0]
      client = createClient({
        chain: studionet,
        account: walletAddress.value as `0x${string}`,
      })
      await loadEntries()
    }
  }
})
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400;1,600&family=Crimson+Pro:ital,wght@0,300;0,400;1,300;1,400&family=DM+Mono:wght@300;400&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg: #f7f3ec;
  --surface: #faf7f2;
  --surface2: #f0ebe0;
  --border: #ddd5c4;
  --border-dark: #c4b89a;
  --text: #2c2416;
  --text-muted: #8a7a62;
  --text-faint: #b8a98a;
  --ink: #1a1208;
  --warm: #c17f3a;
  --warm-bg: #fdf4e7;
  --warm-border: #e8c98a;
  --cool: #4a6fa5;
  --cool-bg: #eef3fb;
  --cool-border: #b0c8e8;
  --neutral-bg: #f4f0e8;
  --neutral-border: #d8ceba;
  --accent: #8b3a2a;
  --line-color: #e8e0d0;
}

html { scroll-behavior: smooth; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Crimson Pro', Georgia, serif;
  font-size: 17px;
  min-height: 100vh;
  overflow-x: hidden;
}

.app {
  max-width: 780px;
  margin: 0 auto;
  padding: 0 28px;
  position: relative;
}

/* Paper texture overlay */
.paper-texture {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  opacity: 0.04;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 512 512' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
  background-size: 256px;
}

.ink-bleed {
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 4px;
  background: linear-gradient(90deg, var(--accent), var(--warm), transparent);
  opacity: 0.6;
  pointer-events: none;
  z-index: 10;
}

/* Header */
.header {
  padding: 28px 0 24px;
  border-bottom: 1px solid var(--border);
  position: relative;
  z-index: 1;
}

.header-inner {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-mark {
  font-size: 20px;
  color: var(--accent);
}

.logo-text-group {
  display: flex;
  flex-direction: column;
  line-height: 1.1;
}

.logo-title {
  font-family: 'Lora', serif;
  font-weight: 600;
  font-size: 18px;
  color: var(--ink);
  letter-spacing: -0.02em;
}

.logo-sub {
  font-family: 'DM Mono', monospace;
  font-size: 10px;
  color: var(--text-faint);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.connect-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  background: transparent;
  border: 1px solid var(--border-dark);
  color: var(--text-muted);
  font-family: 'DM Mono', monospace;
  font-size: 12px;
  padding: 7px 16px;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.2s;
}

.connect-btn:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.connect-btn.connected {
  border-color: var(--warm);
  color: var(--warm);
}

.btn-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--border-dark);
  transition: background 0.3s;
}

.btn-dot.active {
  background: #5a9a5a;
  box-shadow: 0 0 6px #5a9a5a88;
}

/* Hero */
.hero {
  padding: 64px 0 48px;
  position: relative;
  z-index: 1;
}

.hero-date {
  font-family: 'DM Mono', monospace;
  font-size: 11px;
  letter-spacing: 0.12em;
  color: var(--text-faint);
  text-transform: uppercase;
  margin-bottom: 20px;
}

.hero-title {
  font-family: 'Lora', serif;
  font-weight: 400;
  font-size: clamp(32px, 5vw, 52px);
  line-height: 1.2;
  letter-spacing: -0.02em;
  color: var(--ink);
}

.hero-title em {
  font-style: italic;
  color: var(--accent);
}

.hero-sub {
  margin-top: 20px;
  font-size: 16px;
  color: var(--text-muted);
  max-width: 520px;
  line-height: 1.8;
  font-style: italic;
}

/* Notebook write card */
.write-section {
  padding-bottom: 56px;
  position: relative;
  z-index: 1;
}

.notebook-card {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 4px;
  box-shadow:
    0 2px 0 var(--border),
    0 4px 0 var(--border-dark),
    0 8px 24px rgba(44,36,22,0.08),
    inset 0 1px 0 rgba(255,255,255,0.7);
  overflow: hidden;
}

/* Ruled lines effect */
.notebook-lines {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image: repeating-linear-gradient(
    to bottom,
    transparent,
    transparent 31px,
    var(--line-color) 31px,
    var(--line-color) 32px
  );
  background-position: 0 52px;
  opacity: 0.5;
}

/* Red margin line */
.notebook-card::before {
  content: '';
  position: absolute;
  left: 56px;
  top: 0;
  bottom: 0;
  width: 1px;
  background: rgba(200, 100, 80, 0.25);
  pointer-events: none;
  z-index: 1;
}

.notebook-inner {
  padding: 28px 32px 24px 72px;
  position: relative;
  z-index: 2;
}

.write-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 16px;
}

.write-date {
  font-family: 'DM Mono', monospace;
  font-size: 10px;
  color: var(--text-faint);
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.write-label {
  font-family: 'Lora', serif;
  font-size: 14px;
  font-style: italic;
  color: var(--text-faint);
}

.diary-input {
  width: 100%;
  background: transparent;
  border: none;
  outline: none;
  resize: none;
  font-family: 'Lora', serif;
  font-size: 16px;
  line-height: 2;
  color: var(--ink);
  caret-color: var(--accent);
  min-height: 160px;
}

.diary-input::placeholder {
  color: var(--text-faint);
  font-style: italic;
}

.diary-input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.write-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--line-color);
}

.char-count {
  font-family: 'DM Mono', monospace;
  font-size: 11px;
  color: var(--text-faint);
}

.char-count.warning {
  color: var(--warm);
}

.submit-btn {
  background: var(--accent);
  color: #faf7f2;
  border: none;
  border-radius: 3px;
  padding: 10px 24px;
  font-family: 'Lora', serif;
  font-size: 14px;
  font-style: italic;
  cursor: pointer;
  transition: all 0.2s;
  letter-spacing: 0.02em;
}

.submit-btn:hover:not(:disabled) {
  background: #6e2d1f;
  transform: translateY(-1px);
}

.submit-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.loading-dots {
  display: inline-flex;
  gap: 3px;
  font-size: 18px;
  line-height: 1;
}

.loading-dots span {
  animation: blink 1.2s infinite;
}
.loading-dots span:nth-child(2) { animation-delay: 0.2s; }
.loading-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes blink { 0%, 100% { opacity: 0.2; } 50% { opacity: 1; } }

/* Status messages */
.status {
  margin-top: 14px;
  font-size: 14px;
  font-style: italic;
  padding: 10px 14px;
  border-radius: 3px;
  border-left: 3px solid;
}

.status.info { background: var(--neutral-bg); border-color: var(--neutral-border); color: var(--text-muted); }
.status.success { background: #eef6ee; border-color: #8abf8a; color: #3a6a3a; }
.status.error { background: #fdf0ee; border-color: #e09080; color: var(--accent); }

/* Entries section */
.entries-section {
  padding-bottom: 80px;
  position: relative;
  z-index: 1;
}

.entries-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 28px;
}

.entries-title {
  font-family: 'Lora', serif;
  font-weight: 600;
  font-size: 20px;
  color: var(--ink);
  letter-spacing: -0.01em;
}

.refresh-btn {
  background: transparent;
  border: none;
  font-family: 'DM Mono', monospace;
  font-size: 11px;
  letter-spacing: 0.1em;
  color: var(--text-faint);
  cursor: pointer;
  padding: 4px 0;
  transition: color 0.2s;
  text-transform: uppercase;
}

.refresh-btn:hover:not(:disabled) { color: var(--accent); }
.refresh-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.empty-state, .loading-state {
  text-align: center;
  padding: 60px 20px;
  color: var(--text-muted);
  font-style: italic;
  font-size: 15px;
}

.empty-icon {
  font-size: 36px;
  display: block;
  margin-bottom: 12px;
  opacity: 0.5;
}

.ink-spinner {
  width: 32px;
  height: 32px;
  border: 2px solid var(--border);
  border-top-color: var(--accent);
  border-radius: 50%;
  margin: 0 auto 16px;
  animation: spin 1s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

/* Entry cards */
.entries-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.entry-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 4px;
  overflow: hidden;
  animation: fadeUp 0.4s ease both;
  box-shadow: 0 2px 12px rgba(44,36,22,0.05);
  transition: transform 0.2s, box-shadow 0.2s;
}

.entry-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 24px rgba(44,36,22,0.1);
}

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.entry-card.mood-warm { border-left: 3px solid var(--warm); background: var(--warm-bg); }
.entry-card.mood-cool { border-left: 3px solid var(--cool); background: var(--cool-bg); }
.entry-card.mood-neutral { border-left: 3px solid var(--border-dark); background: var(--neutral-bg); }

.entry-top {
  padding: 16px 24px 0;
}

.entry-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.entry-num {
  font-family: 'DM Mono', monospace;
  font-size: 10px;
  letter-spacing: 0.1em;
  color: var(--text-faint);
  text-transform: uppercase;
}

.mood-badge {
  font-family: 'DM Mono', monospace;
  font-size: 11px;
  padding: 3px 10px;
  border-radius: 20px;
  text-transform: capitalize;
  letter-spacing: 0.05em;
}

.mood-warm .mood-badge { background: rgba(193,127,58,0.12); color: var(--warm); }
.mood-cool .mood-badge { background: rgba(74,111,165,0.12); color: var(--cool); }
.mood-neutral .mood-badge { background: rgba(139,122,98,0.12); color: var(--text-muted); }

.entry-original {
  padding: 14px 24px;
}

.entry-label {
  display: block;
  font-family: 'DM Mono', monospace;
  font-size: 9px;
  letter-spacing: 0.15em;
  color: var(--text-faint);
  text-transform: uppercase;
  margin-bottom: 6px;
}

.entry-text {
  font-family: 'Lora', serif;
  font-size: 15px;
  line-height: 1.7;
  color: var(--ink);
  font-style: italic;
}

.entry-divider {
  height: 1px;
  background: var(--line-color);
  margin: 0 24px;
}

.entry-ai {
  padding: 14px 24px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.ai-block {}

.ai-label {
  display: block;
  font-family: 'DM Mono', monospace;
  font-size: 9px;
  letter-spacing: 0.15em;
  color: var(--text-faint);
  text-transform: uppercase;
  margin-bottom: 6px;
}

.ai-text {
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-muted);
}

.motivation-text {
  color: var(--text);
  font-style: italic;
}

.entry-footer {
  padding: 10px 24px 14px;
  border-top: 1px solid var(--line-color);
}

.chain-badge {
  font-family: 'DM Mono', monospace;
  font-size: 10px;
  color: var(--text-faint);
  letter-spacing: 0.08em;
}

/* Footer */
.footer {
  border-top: 1px solid var(--border);
  padding: 28px 0;
  text-align: center;
  font-size: 13px;
  color: var(--text-faint);
  font-style: italic;
  position: relative;
  z-index: 1;
}

.footer strong {
  color: var(--text-muted);
  font-style: normal;
}

/* Responsive */
@media (max-width: 600px) {
  .hero { padding: 44px 0 36px; }
  .notebook-inner { padding: 20px 20px 18px 20px; }
  .notebook-card::before { display: none; }
  .notebook-lines { display: none; }
  .entry-ai { grid-template-columns: 1fr; }
  .hero-title { font-size: 28px; }
  .logo-sub { display: none; }
}
</style>