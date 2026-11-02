# Hệ thống quản lý học tập

Hệ thống quản lý đào tạo cho trường đại học, gồm API FastAPI và ứng dụng web Vue. Hệ thống phục vụ bốn vai trò:

- **Quản trị viên:** quản lý tài khoản, khoá/mở khoá truy cập, xử lý yêu cầu khôi phục mật khẩu.
- **Cán bộ giáo vụ:** quản lý năm học, học kỳ, học phần, chương trình đào tạo, lớp học phần, phòng học, lịch học, lịch thi, đợt đăng ký và thông báo.
- **Giảng viên:** xem lịch giảng dạy, điểm danh, nhập điểm (kể cả nhập từ Excel), xuất danh sách lớp và gửi thông báo cho lớp.
- **Sinh viên:** đăng ký và huỷ đăng ký học phần, xem lịch học, lịch thi, kết quả học tập, GPA và tiến độ chương trình đào tạo.

Tài khoản bị **khoá** vẫn đăng nhập được nhưng chỉ thấy thông báo bị khoá và không thực hiện được thao tác nào. Tài khoản bị **vô hiệu hoá** không đăng nhập được.

Giao diện web hiện có các màn hình: đăng nhập, quên và đặt lại mật khẩu, tổng quan, đổi mật khẩu, quản lý tài khoản và duyệt yêu cầu khôi phục mật khẩu. Các nghiệp vụ còn lại đã có API và đang chờ màn hình.

## Công nghệ

| Phần | Công nghệ |
| --- | --- |
| Backend | Python 3.14, FastAPI, SQLModel, Alembic, PostgreSQL 18, Redis 8, `returns`, Argon2, pytest, Ruff, ty |
| Frontend | Vue 3, TypeScript, Vite, Vue Router 5 (định tuyến theo file), Pinia, Pinia Colada, VueUse, Vuetify 4, Tailwind CSS 4, Lucide, Valibot, `openapi-fetch`, Oxlint, Oxfmt |
| Công cụ | uv (Python), pnpm (Node), mise, just, Docker Compose |

Backend là một *modular monolith* theo CQRS. Mỗi module (`auth`, `academic`, `course_class`, `enrollment`, `grading`, `notification`, `student_portal`) sở hữu bảng dữ liệu, migration và API công khai riêng. Frontend gọi trực tiếp API bằng kiểu dữ liệu sinh từ OpenAPI của backend. Phiên đăng nhập lưu trong Redis và gửi qua cookie HttpOnly.

## Yêu cầu

- [mise](https://mise.jdx.dev/) để cài đúng Node 24, pnpm 12, Python 3.14 và uv (hoặc tự cài các phiên bản này)
- [just](https://just.systems/)
- Docker và Docker Compose

## Chạy dự án ở máy cục bộ

1. Cài công cụ và thư viện:

   ```sh
   mise install
   just deps
   ```

2. Tạo các file cấu hình từ mẫu:

   ```sh
   cp .env.example .env
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```

   - `.env` ở thư mục gốc chứa tài khoản PostgreSQL và mật khẩu Redis cho Compose. `DATABASE_URL` và `REDIS_URL` trong `backend/.env` phải khớp với các giá trị này.
   - Khi chạy bằng HTTP ở máy cục bộ, giữ `AUTH_COOKIE_SECURE=false` và để `CORS_ORIGINS`, `AUTH_TRUSTED_ORIGINS` chứa `http://localhost:5173`. Dùng `localhost` cho cả hai ứng dụng để cookie phiên (`SameSite=Lax`) hoạt động.
   - `ADMIN_EMAIL`, `ADMIN_PASSWORD` dùng để tạo tài khoản quản trị đầu tiên; hãy đổi mật khẩu mẫu.

3. Khởi động PostgreSQL, Redis và tạo bảng:

   ```sh
   just docker-up
   just migrate
   ```

4. Tạo tài khoản quản trị:

   ```sh
   cd backend && uv run --package backend python -m scripts.seed_admin
   ```

5. Chạy backend (http://localhost:8000, tài liệu API tại http://localhost:8000/docs):

   ```sh
   cd backend && uv run uvicorn app.main:app --reload --port 8000
   ```

6. Chạy frontend trong một terminal khác (http://localhost:5173):

   ```sh
   pnpm --filter frontend dev
   ```

Đăng nhập bằng tài khoản quản trị vừa tạo. Dừng PostgreSQL và Redis bằng `docker compose down`. Lệnh `just docker-down` cũng dừng nhưng **xoá luôn dữ liệu** (volume).

## Kiểm tra mã nguồn

```sh
just check-python                       # Ruff + ty cho backend
cd backend && uv run pytest -q          # test backend
pnpm --filter frontend lint             # Oxlint
pnpm --filter frontend format:check     # Oxfmt
pnpm --filter frontend build            # kiểm tra kiểu và build frontend
pnpm --filter frontend check:api-types  # kiểm tra kiểu API đã đồng bộ với backend
```

Test tích hợp với PostgreSQL/Redis thật chỉ chạy khi đặt `RUN_BACKEND_INTEGRATION=1` và Compose đang chạy.

Sau khi sửa route hoặc schema của backend, chạy `just generate-api-types` để sinh lại `frontend/shared/types/api.d.ts`.

## Cấu trúc thư mục

```
backend/    API FastAPI: app/core, app/shared, app/modules/<module>, tests, scripts
frontend/   Ứng dụng Vue: app/ (pages, components, stores, utils, assets), shared/types
docs/       Sơ đồ ERD và use case (Mermaid)
```

Quy ước chi tiết cho người phát triển và AI agent nằm trong `AGENTS.md`, `backend/AGENTS.md` và `frontend/AGENTS.md`.

## Triển khai

- Đặt `VITE_API_URL` thành địa chỉ công khai của API trước khi build frontend. Giá trị này được nhúng vào bundle, không đặt bí mật vào đây.
- Ở backend, khai báo đúng origin của frontend trong `CORS_ORIGINS` và `AUTH_TRUSTED_ORIGINS`, chạy qua HTTPS với `AUTH_COOKIE_SECURE=true`, và đặt `PASSWORD_RECOVERY_RESET_URL` thành trang `/reset-password` của frontend.
