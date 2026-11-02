import type { Role } from "#shared/types/role";

declare global {
  interface ImportMetaEnv {
    readonly VITE_API_URL?: string;
  }
}

declare module "vue-router" {
  interface RouteMeta {
    public?: boolean;
    roles?: Role[];
    title?: string;
  }
}
