# Todo: frontend-foundation

Đặc tả: `SPEC-frontend-foundation.md`. Kế hoạch: `tasks/plan.md`.
Task được đánh số theo thứ tự phụ thuộc, không theo mức độ quan trọng.

- [x] 1. Design tokens + tắt Tailwind preflight + thứ tự layer
  - Acceptance: `src/assets/theme/tokens.css` chứa token màu blue của dự án và
    map vào theme của Vuetify; preflight của Tailwind bị bỏ để không cắt reset
    của Vuetify; thứ tự layer Vuetify → Tailwind được khai báo tường minh.
  - Verify: `pnpm --filter frontend build`
  - Files: `frontend/src/assets/theme/tokens.css`, `frontend/src/assets/main.css`

- [x] 2. Kích hoạt Vuetify
  - Acceptance: plugin Vuetify được nạp trong `vite.config.ts`; `main.ts` đăng ký
    `vuetify` và `import "vuetify/styles"`; iconset `mdi-svg` cấu hình kèm alias;
    `App.vue` bọc bằng `v-app`.
  - Verify: `pnpm --filter frontend build`, mở dev server và nhìn thấy component Vuetify
  - Files: `frontend/vite.config.ts`, `frontend/src/plugins/vuetify.ts`,
    `frontend/src/main.ts`, `frontend/src/App.vue`

- [x] 3. Kiểu `Role` + menu điều hướng theo vai trò
  - Acceptance: `Role` khớp `USER.role` trong `docs/er-diagram.mmd`;
    `navigation.ts` trả về menu đúng cho từng vai trò, icon dùng `@lucide/vue`,
    mỗi item có `title`, `to`, `icon`.
  - Verify: `pnpm --filter frontend type-check`
  - Files: `frontend/src/types/role.ts`, `frontend/src/constants/navigation.ts`

- [x] 4. Thư viện component dùng chung
  - Acceptance: `AppLogo`, `PageHeader`, `EmptyState`, `ErrorState` thay cho 2 file
    TODO; mọi state (empty/error) đều được xử lý; tương phản ≥ 4.5:1.
  - Verify: `pnpm --filter frontend build`
  - Files: `frontend/src/components/*`, xóa `frontend/src/components/ui/{Button,Input}.vue`
  - Ghi chú: `DataTableShell`, `ConfirmDialog`, `FormDialog` **đã hoãn** sang module
    đầu tiên dùng chúng. Dựng lúc này là code không có nơi nào để kiểm chứng.

- [ ] 5. Vỏ ứng dụng (AppLayout + AppBar + NavigationDrawer + Breadcrumbs + UserMenu)
  - Acceptance: AppBar có logo, tên trang, menu người dùng; NavigationDrawer hiển thị
    menu theo vai trò từ `constants/navigation.ts`; có Breadcrumb; trang chính
    có không gian nội dung bên phải drawer; drawer đóng/mở được bằng bàn phím.
  - Verify: build + kiểm tra 4 mốc responsive
  - Files: `frontend/src/layouts/AppLayout.vue`, `frontend/src/features/shell/*`

- [ ] 6. AuthLayout + chuyển layout theo `route.meta.layout`
  - Acceptance: `App.vue` chọn `AuthLayout` hay `AppLayout` theo `route.meta.layout`,
    mặc định `app`; `AuthLayout` căn giữa thẻ trên nền có token màu.
  - Verify: build + truy cập `/login` thấy layout thẻ, `/dashboard` thấy layout app
  - Files: `frontend/src/layouts/AuthLayout.vue`, `frontend/src/App.vue`

- [ ] 7. Trang xác thực (đăng nhập, quên mật khẩu, đổi mật khẩu)
  - Acceptance: form có label, lỗi validation, trạng thái loading; không còn
    `<GraduationCap>` thiếu import và không còn màu `blue-*` viết tay;
    Tab đi hết được; hoạt động ở 320px.
  - Verify: build + kiểm tra responsive + console sạch
  - Files: `frontend/src/features/auth/*`, `frontend/src/pages/login.vue`,
    `frontend/src/pages/forgot-password.vue`, `frontend/src/pages/change-password.vue`

- [ ] 8. Trang dashboard
  - Acceptance: `dasboard.vue` đổi tên thành `dashboard.vue`; trang dùng `AppLayout`,
    có `PageHeader`; route `/dashboard` hoạt động; `typed-router.d.ts` được sinh lại.
  - Verify: build + vào `/dashboard`
  - Files: `frontend/src/pages/dashboard.vue`, `frontend/typed-router.d.ts`
