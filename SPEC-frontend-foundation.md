# Capability Map: Quản lý học tập (frontend)

| Module id | Trách nhiệm | Phụ thuộc |
|---|---|---|
| `frontend-foundation` | Token thiết kế, vỏ app, layout theo vai trò, thư viện component | — |
| `auth-ui` | Đăng nhập / đăng xuất / quên mật khẩu / đổi mật khẩu (giao diện) | foundation |
| `accounts-ui` | Quản lý tài khoản (Admin) | foundation |
| `curriculum-ui` | Chương trình học | foundation |
| `catalog-ui` | Học kì, học phần, phòng học | foundation |
| `notification-ui` | Thông báo | foundation |
| `course-class-ui` | Lớp học phần & phân công giảng viên | catalog |
| `registration-ui` | Đợt đăng ký học phần | catalog |
| `schedule-ui` | Lịch học & lịch thi | course-class |
| `learning-ui` | Tra cứu/đăng ký lớp, lịch học–thi, kết quả, tiến độ (Sinh viên) | course-class, registration |
| `teaching-ui` | Lịch giảng dạy, danh sách SV, điểm danh, nhập điểm (Giảng viên) | course-class |

**Thứ tự build:** `frontend-foundation` → `auth-ui`, `accounts-ui`, `curriculum-ui`, `catalog-ui`, `notification-ui` → `course-class-ui`, `registration-ui` → `schedule-ui`, `learning-ui`, `teaching-ui`

Bản đặc tả dưới đây chỉ đặc tả `frontend-foundation`.

---

# Spec: frontend-foundation

## Objective

Dựng bộ khung frontend dùng chung cho 4 vai trò (Sinh viên, Giảng viên, Cán bộ giáo vụ,
Quản trị viên) để mọi module nghiệp vụ sau chỉ việc lắp vào khuôn có sẵn.

### Tiêu chí nghiệm thu

1. Vuetify chạy thật trong ứng dụng (component render được, theme áp dụng).
2. Có **một** nguồn duy nhất cho màu thương hiệu; không có mã màu viết tay ngoài đó.
3. Vỏ ứng dụng: AppBar + NavigationDrawer + breadcrumb + menu người dùng;
   menu đổi theo 4 vai trò từ một khai báo duy nhất.
4. Thư viện component dùng chung thay thế 2 file TODO hiện tại.
5. Trang đăng nhập / quên mật khẩu / đổi mật khẩu render đúng ở 320, 768, 1024, 1440px,
   có trạng thái loading / empty / error / invalid.
6. `pnpm --filter frontend build` xanh.

## Tech Stack

Vue 3.5.43 · Vite 8.3.2 · TypeScript ~6.0.3 · Vuetify 4.2.4 + vite-plugin-vuetify 2.1.3 ·
TailwindCSS 4.3.3 (`@tailwindcss/vite`) · Pinia 4.0.3 · `@pinia/colada` 1.4.6 ·
vue-router 5.3.1 (file-based routes) · `@lucide/vue` 1.49.0 · vue-tsc 3.3.11

Node 24 (mise) · pnpm 12.8.1

### Ghi chú kỹ thuật

- **Vuetify 4** là major mới hơn tài liệu Vuetify 3 đang phổ biến. Mọi phần liên quan
  đến theme/plugin/icon được kiểm chứng trực tiếp trên `node_modules/vuetify`
  trước khi viết code, không áp mẫu Vuetify 3.
- **Theme là nguồn màu duy nhất.** `src/plugins/vuetify.ts` khai báo màu thương hiệu;
  Tailwind đọc lại qua `@theme inline` trong `src/assets/theme/tokens.css`.
  Đổi màu ở một chỗ là cả Vuetify lẫn Tailwind cùng đổi.
- **Icon.** Icon nội bộ của Vuetify dùng iconset `mdi-svg` (SVG path có sẵn,
  không cần thêm phụ thuộc). Icon riêng của dự án dùng `@lucide/vue` truyền
  trực tiếp vào `v-icon` (Vuetify nhận component hợp lệ).
- **Không mock dữ liệu, không tầng gọi API** trong giai đoạn này (quyết định đã chốt).
  Route guard xác thực thật vì vậy **không** được dựng — chỉ có cấu trúc route
  và menu theo vai trò, đánh dấu chờ backend.

## Commands

```
Dev          pnpm --filter frontend dev
Build        pnpm --filter frontend build          # gồm vue-tsc --build
Build only   pnpm --filter frontend build-only
Type check   pnpm --filter frontend type-check
Preview      pnpm --filter frontend preview
```

Chạy trong `frontend/` thì bỏ tiền tố (`pnpm dev`, ...). Chưa có script lint/format ở frontend.

## Project Structure

```
frontend/src/
  assets/
    theme/            → token thiết kế (nạp trước Tailwind)
    main.css          → cấu hình Tailwind, tắt preflight, khai báo thứ tự layer
  components/         → dùng chung: AppLogo, PageHeader, EmptyState, ErrorState,
                        DataTableShell, ConfirmDialog, FormDialog
  features/
    auth/             → thành phần của xác thực
    shell/            → AppBar, NavigationDrawer, UserMenu, Breadcrumbs
  layouts/            → AuthLayout, AppLayout
  constants/          → navigation.ts (menu theo vai trò)
  types/              → Role
  plugins/            → vuetify.ts
  pages/              → file-based routes; KHÔNG sửa typed-router.d.ts bằng tay
  router/             → createRouter + hot update hook
  stores/
```

## Code Style

SFC `<script setup lang="ts">`; import theo thứ tự Vue → thư viện → nội bộ;
2 khoảng trắng, dấu `"`, chấm phẩy. Component PascalCase (`PageHeader.vue`),
file trang thường (`dashboard.vue`). Không dùng `style=""`; không dùng giá trị
màu/khoảng cách ngoài token.

```vue
<script setup lang="ts">
import { computed } from "vue";
import { navigationFor } from "@/constants/navigation";
import type { Role } from "@/types/role";

const props = defineProps<{ role: Role }>();
const items = computed(() => navigationFor(props.role));
</script>

<template>
  <nav aria-label="Điều hướng chính">
    <v-list :items="items" />
  </nav>
</template>
```

## Testing Strategy

Theo `AGENTS.md`: **không** thêm test trong giai đoạn này (chỉ bổ sung khi được yêu cầu rõ).

Cách nghiệm thu mỗi task:

1. `pnpm --filter frontend type-check` và `pnpm --filter frontend build`.
2. Kiểm tra thủ công trên trình duyệt: responsive 4 mốc, Tab qua toàn bộ phần tử
   tương tác, không lỗi trong console.
3. Soát theo checklist của skill `frontend-ui-engineering` (loading/empty/error,
   tương phản ≥ 4.5:1, không dùng màu làm tín hiệu duy nhất).

## Boundaries

**Luôn làm**

- Chạy `pnpm --filter frontend build` trước khi coi một task là xong.
- Mọi màu, khoảng cách, bo góc lấy từ token.
- Kiểm tra bàn phím + responsive 4 mốc cho mọi thứ đụng tới giao diện.
- Một component một file, dưới ~200 dòng; quá thì tách.

**Hỏi trước**

- Thêm bất kỳ phụ thuộc nào.
- Đổi cấu trúc route hoặc thêm Pinia store dùng chung.
- Đổi màu thương hiệu sau khi đã chốt.
- Bật dark mode.

**Không làm**

- Viết mã màu/hex ngoài nguồn token.
- Thêm dữ liệu giả hoặc lời gọi API trong giai đoạn này.
- Sửa tay `typed-router.d.ts`.
- Im lặng vô hiệu hóa preflight của Tailwind hay plugin của Vuetify.

## Success Criteria

- [ ] `pnpm --filter frontend build` xanh; không cảnh báo kiểu Vue.
- [ ] Không còn màu `blue-*` viết tay trong trang đăng nhập.
- [ ] `v-icon` và icon nội bộ của Vuetify hiển thị đúng.
- [ ] Đổi màu primary trong **một** file → màu đổi đồng loạt ở component Vuetify
      và tiện ích Tailwind.
- [ ] Menu điều hướng hiển thị đúng cho từng vai trò, lấy từ `constants/navigation.ts`.
- [ ] Đăng nhập / quên mật khẩu / đổi mật khẩu: đủ trạng thái loading, error, invalid;
      Tab đi hết được; hoạt động ở 320px.
- [ ] Không còn file `src/pages/dasboard.vue`.
- [ ] Không còn `<GraduationCap>` thiếu import; logo là component thật.

## Open Questions

1. **Bộ icon.** Đã giải quyết không cần thêm phụ thuộc: icon nội bộ Vuetify dùng
   `mdi-svg` (có sẵn SVG path), icon riêng dùng `@lucide/vue`.
2. **Màu neo.** Primary `#2563EB` (tông `blue-600` đang dùng ở trang đăng nhập),
   `#1D4ED8` cho chữ trên nền trắng để đạt tương phản 4.5:1.
3. **Dark mode:** giữ light-only cho tới khi có yêu cầu.
4. **Lint/format:** chưa có script ở frontend — để mở, hỏi trước khi thêm.
5. **Trang mặc định sau đăng nhập:** `/dashboard` cho cả 4 vai trò, mỗi vai trò
   có menu riêng — phần đích chi tiết phụ thuộc backend.
6. **Route guard:** không dựng ở giai đoạn này (đã chốt).
