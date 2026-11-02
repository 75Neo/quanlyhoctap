# Hệ thống quản lý học tập

Hệ thống quản lý đào tạo cho Trường Đại học Khoa học, Đại học Huế (HUSC), gồm API FastAPI và ứng dụng web Vue. Hệ thống phục vụ bốn vai trò:

- **Quản trị viên:** quản lý tài khoản, khoá/mở khoá truy cập, xử lý yêu cầu khôi phục mật khẩu.
- **Cán bộ giáo vụ:** quản lý năm học, học kỳ, học phần, chương trình đào tạo, lớp học phần, phòng học, lịch học, lịch thi, đợt đăng ký và thông báo.
- **Giảng viên:** xem lịch giảng dạy, điểm danh, nhập điểm (kể cả nhập từ Excel), xuất danh sách lớp và gửi thông báo cho lớp.
- **Sinh viên:** đăng ký và huỷ đăng ký học phần, xem lịch học, lịch thi, kết quả học tập, GPA và tiến độ chương trình đào tạo.

Tài khoản bị **khoá** vẫn đăng nhập được nhưng chỉ thấy thông báo bị khoá và không thực hiện được thao tác nào. Tài khoản bị **vô hiệu hoá** không đăng nhập được.

Giao diện web hiện có các màn hình: đăng nhập, quên và đặt lại mật khẩu, tổng quan, đổi mật khẩu, quản lý tài khoản và duyệt yêu cầu khôi phục mật khẩu. Các nghiệp vụ còn lại đã có API và đang chờ màn hình.

## Công nghệ

| Phần     | Công nghệ                                                                                                                                                             |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Backend  | Python 3.14, FastAPI, SQLModel, Alembic, PostgreSQL 18, Redis 8, `returns`, Argon2, pytest, Ruff, ty                                                                  |
| Frontend | Vue 3, TypeScript, Vite, Vue Router 5 (định tuyến theo file), Pinia, Pinia Colada, VueUse, Vuetify 4, Tailwind CSS 4, Lucide, Valibot, `openapi-fetch`, Oxlint, Oxfmt |
| Công cụ  | uv (Python), pnpm (Node), mise, just, Docker Compose                                                                                                                  |

Backend là một _modular monolith_ theo CQRS. Mỗi module (`auth`, `academic`, `course_class`, `enrollment`, `grading`, `notification`, `student_portal`) sở hữu bảng dữ liệu, migration và API công khai riêng. Frontend gọi trực tiếp API bằng kiểu dữ liệu sinh từ OpenAPI của backend. Phiên đăng nhập lưu trong Redis và gửi qua cookie HttpOnly.

## Yêu cầu

- Docker và plugin Compose
- [uv](https://docs.astral.sh/uv/) cho backend
- Node 24 và pnpm 12 cho frontend (`mise install` cài đúng các phiên bản trong `mise.toml`)
- [just](https://just.systems/) (không bắt buộc, xem phần "Chạy không dùng just")

## Chạy nhanh

```sh
just setup        # tạo các file .env từ file mẫu, không ghi đè file đã có
just bootstrap    # cài thư viện, khởi động database, chạy migration, tạo tài khoản admin
```

Sau đó chạy hai server trong hai terminal riêng:

```sh
just dev-backend   # http://localhost:8000, tài liệu API tại /docs
just dev-frontend  # http://localhost:5173
```

`just bootstrap` chạy lại an toàn, vì migration và bước tạo admin đều bỏ qua phần đã có. Đăng nhập bằng `ADMIN_EMAIL` và `ADMIN_PASSWORD` trong `backend/.env` (hãy đổi mật khẩu mẫu), rồi tạo thêm tài khoản tại `/admin/accounts`.

## Dịch vụ và cổng

| Dịch vụ       | Cổng | Ghi chú                       |
| ------------- | ---- | ----------------------------- |
| API           | 8000 | `just dev-backend`            |
| Web           | 5173 | `just dev-frontend`           |
| PostgreSQL 18 | 5432 | mở qua `compose.override.yml` |
| Redis 8       | 6379 | mở qua `compose.override.yml` |

## Cấu hình

| File            | Dùng cho                                                               |
| --------------- | ---------------------------------------------------------------------- |
| `.env`          | Compose: tài khoản PostgreSQL và mật khẩu Redis                        |
| `backend/.env`  | API: database, Redis, CORS, chính sách cookie, tài khoản admin ban đầu |
| `frontend/.env` | Web: `VITE_API_URL`, mặc định `http://localhost:8000`                  |

- `DATABASE_URL` và `REDIS_URL` trong `backend/.env` phải khớp với `.env` ở thư mục gốc.
- Web gọi thẳng API kèm cookie, nên origin của web phải có trong cả `CORS_ORIGINS` lẫn `AUTH_TRUSTED_ORIGINS`. Khi chạy bản build ở origin khác (ví dụ `vite preview` ở cổng 4173), thêm origin đó vào cả hai danh sách rồi khởi động lại API.
- Khi chạy HTTP ở máy cục bộ, giữ `AUTH_COOKIE_SECURE=false` và dùng `localhost` cho cả hai server để cookie phiên (`SameSite=Lax`) hoạt động.

## Chạy không dùng just

```sh
cp -n .env.example .env
cp -n backend/.env.example backend/.env
cp -n frontend/.env.example frontend/.env
pnpm install && uv sync --all-packages

docker compose --env-file .env up -d --wait

cd backend
for m in auth academic course_class enrollment grading notification; do
  uv run alembic --name "module_${m}" upgrade head
done
uv run --package backend python -m scripts.seed_admin
uv run uvicorn app.main:app --reload --port 8000

pnpm --filter frontend dev --port 5173 --strictPort   # ở thư mục gốc, terminal khác
```

Backend đọc `.env` theo thư mục đang chạy, nên phải khởi động từ `backend/`. Frontend phải ở cổng 5173, vì mặc định API chỉ tin origin này.

## Database

Mỗi module có môi trường Alembic và bảng version riêng; `just migrate` chạy lần lượt tất cả theo đúng thứ tự phụ thuộc. Để làm mới database khi phát triển:

```sh
just docker-down   # dừng Compose và XOÁ dữ liệu (volume)
just bootstrap
```

Chỉ muốn dừng mà giữ dữ liệu thì dùng `docker compose down`.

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

## Xử lý sự cố

| Hiện tượng                                                       | Nguyên nhân                                                                                                |
| ---------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Mọi thao tác ghi trả `403 {"detail":"Untrusted request origin"}` | Web không chạy ở origin được tin cậy. Vite tự chuyển sang 5174 khi 5173 bận, nên luôn dùng `--strictPort`. |
| Đăng nhập xong vẫn bị `401`                                      | Đang đặt `AUTH_COOKIE_SECURE=true` nhưng API chạy HTTP. Ở máy cục bộ hãy dùng `false`.                     |
| `403 {"detail":"Account locked"}`                                | Tài khoản đang bị khoá; quản trị viên mở khoá tại `/admin/accounts`.                                       |
| `Can't locate revision identified by ...`                        | Database được tạo từ cấu trúc migration cũ. Chạy `just docker-down` rồi `just bootstrap`.                  |
| Cổng đã bị chiếm                                                 | Tiến trình khác đang dùng 8000 hoặc 5173: `ss -ltnp \| grep -E ':8000\|:5173'`.                            |
| API báo thiếu cấu hình khi khởi động                             | API không được chạy từ `backend/`, hoặc thiếu `.env`. Nên dùng `just dev-backend`.                         |

## Cấu trúc thư mục

```
backend/    API FastAPI: app/core, app/shared, app/modules/<module>, tests, scripts
frontend/   Ứng dụng Vue: app/pages (route theo file), app/components, app/stores, app/utils, shared/types (kiểu API sinh tự động)
docs/       Sơ đồ ERD và use case (Mermaid)
```

Quy ước chi tiết cho người phát triển và AI agent nằm trong `AGENTS.md`, `backend/AGENTS.md` và `frontend/AGENTS.md`.

## Triển khai

- Đặt `VITE_API_URL` thành địa chỉ công khai của API trước khi build frontend. Giá trị này được nhúng vào bundle, không đặt bí mật vào đây.
- Ở backend, khai báo đúng origin của frontend trong `CORS_ORIGINS` và `AUTH_TRUSTED_ORIGINS`, chạy qua HTTPS với `AUTH_COOKIE_SECURE=true`, và đặt `PASSWORD_RECOVERY_RESET_URL` thành trang `/reset-password` của frontend.
