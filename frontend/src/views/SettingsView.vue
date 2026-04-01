<template>
  <section class="panel">
    <h2>Veidņu mape</h2>
    <p class="lead">
      Norādiet pilnu ceļu uz mapi, kur glabājas .docx veidnes ar vietturiem, piemēram,
      <code v-pre>{{ objekts }}</code>.
    </p>
    <label for="dir">Ceļš</label>
    <input id="dir" v-model="templatesDir" type="text" placeholder="C:\Veidnes" />
    <div class="row">
      <button :disabled="saving" @click="save">Saglabāt</button>
    </div>
    <p v-if="ok" class="ok">{{ ok }}</p>
    <p v-if="err" class="err">{{ err }}</p>
  </section>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "../api.js";

const templatesDir = ref("");
const saving = ref(false);
const ok = ref("");
const err = ref("");

onMounted(async () => {
  try {
    const { data } = await api.get("/settings");
    templatesDir.value = data.templates_dir || "";
  } catch (e) {
    err.value = e.response?.data?.detail || e.message;
  }
});

async function save() {
  saving.value = true;
  ok.value = "";
  err.value = "";
  try {
    const { data } = await api.put("/settings", { templates_dir: templatesDir.value });
    templatesDir.value = data.templates_dir;
    ok.value = "Saglabāts.";
  } catch (e) {
    err.value = e.response?.data?.detail || e.message;
  } finally {
    saving.value = false;
  }
}
</script>

<style scoped>
h2 {
  margin-top: 0;
}
.lead {
  color: var(--muted);
  line-height: 1.5;
}
code {
  background: #0d1117;
  padding: 0.1rem 0.35rem;
  border-radius: 4px;
}
.row {
  margin-top: 0.75rem;
}
</style>
