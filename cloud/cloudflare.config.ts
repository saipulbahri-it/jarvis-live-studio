import { bindings, defineConfig } from "cf/config";

export default defineConfig({
  accountId: "e7d4a3d99603fd0c0b8cd85b3a6c9831",
  worker: {
    name: "jarvis-cloud-v05-free",
    entrypoint: "./worker.mjs",
    compatibilityDate: "2026-12-16",
    workersDev: true,
    previewUrls: false,
    env: {
      AI: bindings.ai(),
      FREE_PLAN_CONFIRMED: bindings.text("yes"),
      GEMINI_FREE_CONFIRMED: bindings.text("yes"),
      DB: bindings.d1({id: "0c17972d-5731-4035-8ec0-8a0b09a1d8a7"}),
    },
    observability: {enabled: false},
  }
});
