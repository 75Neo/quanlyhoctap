# Plan: frontend-foundation

Đặc tả: `SPEC-frontend-foundation.md` (Capability Map ở mục đầu spec).

## Mục tiêu

Đưa frontend từ scaffold tĩnh sang bộ khung dùng chung: hệ thống thiết kế màu blue,
Vuetify chạy thật, vỏ ứng dụng theo vai trò, thư viện component dùng chung,
và trang xác thực ở dạng giao diện (chưa nối backend).

## Cấu trúc lớp (dependency graph)

```
[1] design tokens           (theme CSS — không phụ thuộc gì)
      └─> [2] vuetify wiring (plugin + main.ts, đọc tokens)
              └─> [3] domain types + navigation constants
                      └─> [4] shared UI components
                      └─> [5] shell (AppLayout + AppBar + Drawer)
                              └─> [6] layouts + routing switch (App.vue)
                                      └─> [7] auth pages
                                      └─> [8] dashboard page
```

- `[4]` và `[5]` song song được với nhau, cả hai chỉ phụ thuộc `[3]`.
- `[7]` và `[8]` song song được, cả hai phụ thuộc `[6]`.

## Thứ tự thực hiện & checkpoint

| # | Task | Checkpoint |
|---|---|---|
| 1 | Design tokens + tắt Tailwind preflight | `pnpm --filter frontend build` xanh |
| 2 | Kích hoạt Vuetify (vite plugin, `main.ts`, iconset) | Component Vuetify render, có màu primary |
| 3 | `Role` type + `navigation.ts` theo 4 vai trò | Type-check pass |
| 4 | Thư viện component dùng chung | Type-check pass |
| 5 | AppLayout + AppBar + NavigationDrawer + Breadcrumbs + UserMenu | Chạy được trang có menu |
| 6 | AuthLayout + chuyển layout theo `route.meta.layout` | Login hiển thị layout thẻ, dashboard hiển thị layout app |
| 7 | Trang đăng nhập / quên mật khẩu / đổi mật khẩu | Responsive 320/768/1024/1440, đủ trạng thái form |
| 8 | `dashboard.vue` (sửa tên `dasboard.vue`) | Route `/dashboard` hoạt động |

## Rủi ro & cách giảm

1. **Vuetify 4 là major mới** — API theme/icon có thể khác tài liệu Vuetify 3.
   Giảm: kiểm chứng trực tiếp với `node_modules/vuetify` trước khi code.
2. **Layer CSS giữa Vuetify và Tailwind** — Vuetify khai báo layer riêng
   (`vuetify-core`, `vuetify-utilities`...), nếu layer của Tailwind đứng trước
   thì utility của Tailwind sẽ bị Vuetify đè.
   Giảm: khai báo thứ tự layer tường minh trong `main.css`, import
   `vuetify/styles` trước `main.css` trong `main.ts`.
3. **Tailwind preflight cắt bỏ reset của Vuetify** — vô hiệu hoá preflight.
4. **Icon**: `mdi-svg` của Vuetify là SVG path, không dùng được chuỗi `mdi-*`.
   Giải pháp: icon nội bộ của Vuetify dùng `mdi-svg` (không cần thêm phụ thuộc),
   icon riêng dùng component `@lucide/vue`.

## Verification

- `pnpm --filter frontend build` (gồm `vue-tsc --build`) phải xanh.
- Không thêm test (theo `AGENTS.md`: chỉ thêm test khi được yêu cầu).
- Kiểm tra thủ công responsive 4 mốc + bàn phím + console sạch.
