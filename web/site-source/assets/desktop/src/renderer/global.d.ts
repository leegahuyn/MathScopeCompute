/// <reference types="vite/client" />

import type { MathScopeApi } from '../shared/contracts'

declare global {
  interface Window {
    mathscope: MathScopeApi
  }

  interface Window {
    MonacoEnvironment?: {
      getWorker: () => Worker
    }
  }
}

export {}
