<template>
  <div class="app">
    <header class="header">
      <h1 class="title">Excel → Word</h1>
      <nav class="nav">
        <RouterLink to="/">Imports</RouterLink>
        <RouterLink to="/export">Eksports</RouterLink>
        <RouterLink to="/stats">Statistika</RouterLink>
        <RouterLink to="/settings">Iestatījumi</RouterLink>
      </nav>
    </header>
    <main class="main">
      <RouterView />
    </main>
  </div>
</template>

<script setup></script>

<style>
:root {
  --bg: #0f1419;
  --panel: #1a2332;
  --text: #e7edf5;
  --muted: #8b9cb3;
  --accent: #3d8bfd;
  --border: #2a3647;
  font-family: "Segoe UI", system-ui, sans-serif;
}
* {
  box-sizing: border-box;
}
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
}
a {
  color: var(--accent);
  text-decoration: none;
}
a.router-link-active {
  font-weight: 600;
  border-bottom: 2px solid var(--accent);
}
.app {
  min-height: 100vh;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid var(--border);
  background: var(--panel);
}
.title {
  margin: 0;
  font-size: 1.15rem;
  font-weight: 600;
}
.nav {
  display: flex;
  gap: 1.25rem;
}
.main {
  padding: 1.5rem;
  max-width: 960px;
  margin: 0 auto;
}
.panel {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.25rem;
}
label {
  display: block;
  margin-bottom: 0.35rem;
  color: var(--muted);
  font-size: 0.9rem;
}
input,
select,
button {
  font: inherit;
}
input[type="text"],
input[type="number"],
input[type="file"],
select {
  width: 100%;
  max-width: 420px;
  padding: 0.5rem 0.65rem;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: #0d1117;
  color: var(--text);
}
button {
  cursor: pointer;
  border: none;
  border-radius: 6px;
  padding: 0.55rem 1rem;
  background: var(--accent);
  color: #fff;
}
button.secondary {
  background: #2f3d52;
  color: var(--text);
}
button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.err {
  color: #f85149;
  margin-top: 0.5rem;
}
.ok {
  color: #3fb950;
  margin-top: 0.5rem;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}
th,
td {
  text-align: left;
  padding: 0.45rem 0.5rem;
  border-bottom: 1px solid var(--border);
}
th {
  color: var(--muted);
  font-weight: 500;
}
</style>
