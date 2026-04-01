<template>
  <div class="h-full flex flex-col overflow-hidden">
    <div
      class="shrink-0 flex items-center justify-between px-8 py-2.5 shadow-lg shadow-neutral-950/10 border-b border-neutral-800 bg-neutral-900 backdrop-blur-sm sticky top-0 z-10"
    >
      <h1 class="text-lg font-semibold text-neutral-100">Настройки</h1>

      <Button
        type="submit"
        form="settings-form"
        variant="glow"
        :disabled="isLoading"
        :class="isLoading ? 'opacity-60 pointer-events-none' : ''"
        class="w-41 flex justify-center"
      >
        <Transition name="btn-blur" mode="out-in">
          <span v-if="!isLoading" class="flex items-center gap-x-1.5">
            <SaveIcon :size="15" />
            Сохранить
          </span>
          <span v-else class="flex items-center gap-x-1.5">
            <Loader2Icon :size="15" class="animate-spin" />
            Сохраняем...
          </span>
        </Transition>
      </Button>
    </div>

    <div class="flex-1 overflow-y-auto">
      <form
        id="settings-form"
        class="px-8 py-8 flex flex-col gap-y-10 max-w-3xl"
        @submit.prevent="onSubmit"
      >
        <!-- ─── Браузер ─── -->
        <FormSection
          title="Браузер"
          description="Настройки подключения к браузеру для автоматизации."
        >
          <FormField
            label="CDP URL"
            description="Адрес для подключения к браузеру через Chrome DevTools Protocol. Запустите Chrome или Chromium с флагом --remote-debugging-port=9222."
          >
            <Input v-model="cdpUrl" placeholder="http://localhost:9222" />
          </FormField>
        </FormSection>

        <!-- ─── Telegram ─── -->
        <FormSection
          title="Telegram"
          description="Настройки бота для отправки уведомлений о найденных вакансиях."
        >
          <FormField
            label="Токен бота"
            description="Токен Telegram-бота. Получить его можно через @BotFather — создайте нового бота и скопируйте токен."
          >
            <PasswordInput
              v-model="botToken"
              placeholder="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
              name="bot-token"
            />
          </FormField>

          <FormField
            label="ID чата"
            description="Идентификатор чата, в который бот будет отправлять уведомления. Можно узнать через @userinfobot или @getidsbot."
          >
            <Input name="telegram-chat-id" v-model="chatId" placeholder="123456789" />
          </FormField>
        </FormSection>

        <!-- ─── Поиск вакансий ─── -->
        <FormSection
          title="Поиск вакансий"
          description="Параметры автоматического поиска новых вакансий на hh.ru."
        >
          <FormField
            label="Частота поиска (минуты)"
            description="Интервал между автоматическими проверками новых вакансий. Значение 0 отключает автоматический поиск."
          >
            <Input
              v-model="frequency"
              type="number"
              min="0"
              step="1"
              placeholder="30"
              class="max-w-40"
            />
          </FormField>

          <FormField
            label="Минимальный балл для анализа"
            description="Вакансии с общей оценкой ниже этого порога (0–100) не получают детального анализа и Telegram-уведомления. Помогает не тратить ресурсы на явно неподходящие предложения."
          >
            <Input
              v-model="minScore"
              type="number"
              min="0"
              max="100"
              step="1"
              placeholder="50"
              class="max-w-40"
            />
          </FormField>
        </FormSection>

        <!-- ─── Оценка вакансий ─── -->
        <FormSection
          title="Оценка вакансий"
          description="Настройки Ollama для автоматического анализа и оценки вакансий на соответствие вашему профилю."
        >
          <FormField
            label="Адрес сервера"
            description="URL сервера Ollama, который используется для генерации оценок вакансий."
          >
            <Input v-model="ollamaHost" placeholder="https://ollama.com" />
          </FormField>

          <FormField
            label="API-ключ"
            description="Токен для доступа к Ollama Cloud API. Создать ключ можно на ollama.com/settings/keys. Оставьте пустым, если собираетесь использовать локальный сервер Ollama"
          >
            <PasswordInput v-model="ollamaApiKey" placeholder="ollama_..." name="ollama-api-key" />
          </FormField>

          <FormField
            label="Модель"
            description="Название языковой модели Ollama для анализа вакансий. Убедитесь, что модель загружена на сервере."
          >
            <Input v-model="ollamaModel" placeholder="llama3.2" />
          </FormField>

          <FormField
            label="Дополнительные инструкции"
            description="Произвольный текст, который будет добавлен к промпту при оценке вакансии. Используйте его, чтобы уточнить предпочтения: стиль компании, тип задач, условия работы и т.д."
          >
            <Textarea
              v-model="llmInstructions"
              rows="4"
              placeholder="Например: предпочитаю стартапы, важна культура open-source, интересует работа с AI-продуктами..."
            />
          </FormField>

          <FormField
            label="Технологии"
            description="Список технологий и ваша личная оценка интереса к каждой (0 — не интересует, 10 — очень нравится). Используется при расчёте соответствия вакансии вашим предпочтениям. Чем больше Вы опишите технологий, тем точнее будет результат оценки вакансии."
          >
            <TechnologiesList v-model="technologies" />
          </FormField>
        </FormSection>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Loader2Icon, SaveIcon } from "@lucide/vue";
import { useForm } from "vee-validate";
import { onMounted, ref } from "vue";

import { settingsApi } from "@/shared/api/settings";
import Button from "@/shared/ui/Button.vue";
import FormField from "@/shared/ui/FormField.vue";
import FormSection from "@/shared/ui/FormSection.vue";
import Input from "@/shared/ui/Input.vue";
import PasswordInput from "@/shared/ui/PasswordInput.vue";
import TechnologiesList, { type TechItem } from "@/shared/ui/TechnologiesList.vue";
import Textarea from "@/shared/ui/Textarea.vue";

interface FormValues {
  browser: { cdp_url: string };
  telegram: { bot_token: string; chat_id: string };
  hh: { frequency: string; min_score: string };
  ollama: { host: string; api_key: string; model: string; llm_instructions: string };
}

const technologies = ref<TechItem[]>([]);
const isLoading = ref(false);

const { defineField, handleSubmit, setValues } = useForm<FormValues>({
  initialValues: {
    browser: { cdp_url: "http://localhost:9222" },
    telegram: { bot_token: "", chat_id: "" },
    hh: { frequency: "0", min_score: "50" },
    ollama: { host: "https://ollama.com", api_key: "", model: "llama3.2", llm_instructions: "" },
  },
});

const [cdpUrl] = defineField("browser.cdp_url");
const [botToken] = defineField("telegram.bot_token");
const [chatId] = defineField("telegram.chat_id");
const [frequency] = defineField("hh.frequency");
const [minScore] = defineField("hh.min_score");
const [ollamaHost] = defineField("ollama.host");
const [ollamaApiKey] = defineField("ollama.api_key");
const [ollamaModel] = defineField("ollama.model");
const [llmInstructions] = defineField("ollama.llm_instructions");

onMounted(async () => {
  try {
    const data = await settingsApi.get();

    setValues({
      browser: { cdp_url: data.browser.cdp_url },
      telegram: { bot_token: data.telegram.bot_token, chat_id: data.telegram.chat_id },
      hh: { frequency: String(data.hh.frequency), min_score: String(data.hh.min_score) },
      ollama: {
        host: data.ollama.host,
        api_key: data.ollama.api_key,
        model: data.ollama.model,
        llm_instructions: data.ollama.llm_instructions,
      },
    });

    technologies.value = data.ollama.technologies.map((t) => ({ ...t }));
  } catch (err) {
    console.error("Failed to load settings:", err);
  }
});

const onSubmit = handleSubmit(async (values) => {
  isLoading.value = true;

  try {
    await settingsApi.update({
      browser: { cdp_url: values.browser.cdp_url },
      telegram: { bot_token: values.telegram.bot_token, chat_id: values.telegram.chat_id },
      hh: { frequency: Number(values.hh.frequency), min_score: Number(values.hh.min_score) },
      ollama: {
        host: values.ollama.host,
        api_key: values.ollama.api_key,
        model: values.ollama.model,
        llm_instructions: values.ollama.llm_instructions,
        technologies: technologies.value,
      },
    });
  } catch (err) {
    console.error("Failed to save settings:", err);
  } finally {
    isLoading.value = false;
  }
});
</script>

<style scoped>
.btn-blur-enter-active,
.btn-blur-leave-active {
  transition:
    opacity 0.15s ease,
    filter 0.15s ease;
}

.btn-blur-enter-from,
.btn-blur-leave-to {
  opacity: 0;
  filter: blur(6px);
}
</style>
