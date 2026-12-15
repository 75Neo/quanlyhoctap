# Hệ thống Quản lý Học tập

[![Python](https://img.shields.io/badge/Python_3.14-3776AB?logo=python&logoColor=fff&style=flat-square)](https://python.org) [![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=fff&style=flat-square)](https://fastapi.tiangolo.com) [![PostgreSQL](https://img.shields.io/badge/PostgreSQL_18-4169E1?logo=postgresql&logoColor=fff&style=flat-square)](https://postgresql.org) [![Redis](https://img.shields.io/badge/Redis_8-FF4438?logo=redis&logoColor=fff&style=flat-square)](https://redis.io) [![Vue.js](https://img.shields.io/badge/Vue_3-4FC08D?logo=vuedotjs&logoColor=fff&style=flat-square)](https://vuejs.org) [![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=fff&style=flat-square)](https://typescriptlang.org) [![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=fff&style=flat-square)](https://vitejs.dev) [![Vuetify](https://img.shields.io/badge/Vuetify_4-1867C0?logo=vuetify&logoColor=fff&style=flat-square)](https://vuetifyjs.com) [![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS_4-06B6D4?logo=tailwindcss&logoColor=fff&style=flat-square)](https://tailwindcss.com) [![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=fff&style=flat-square)](https://docker.com)

Ứng dụng quản lý đào tạo dành cho Trường Đại học Khoa học - Đại học Huế, phục vụ bốn nhóm người dùng: quản trị viên, cán bộ giáo vụ, giảng viên và sinh viên. Hệ thống tự động hoá quy trình toàn bộ từ lập kế hoạch học kỳ, tạo lớp học phần, đăng ký môn, điểm danh, nhập điểm và tra cứu kết quả học tập.

## Chức năng

| Vai trò        | Chức năng                                                                      |
| -------------- | ------------------------------------------------------------------------------ |
| Quản trị viên  | Quản lý tài khoản, khoá/mở khoá, duyệt yêu cầu khôi phục mật khẩu              |
| Cán bộ giáo vụ | Năm học, học kỳ, học phần, lớp học phần, phòng học, lịch học/thi, đợt đăng ký  |
| Giảng viên     | Lịch giảng dạy, điểm danh, nhập điểm (kể cả từ file Excel), gửi thông báo      |
| Sinh viên      | Đăng ký/huỷ học phần, lịch học/thi, kết quả học tập, GPA, tiến độ chương trình |

## Dữ liệu mẫu

Sau khi đã cấu hình `.env`, chạy `just migrate` rồi `just seed-data` để nạp một bộ dữ liệu nhiều năm học (năm học, học kỳ, chương trình đào tạo, lớp học phần, lịch học, lịch thi, đăng ký học phần, điểm, điểm danh và thông báo). Lệnh này xoá dữ liệu nghiệp vụ hiện có trước khi nạp lại.

- Quản trị viên: email và mật khẩu lấy từ `ADMIN_EMAIL`/`ADMIN_PASSWORD` trong `backend/.env`.
- Cán bộ giáo vụ: `aa01@husc.edu.vn`, `aa02@husc.edu.vn`.
- Giảng viên: `gv001@husc.edu.vn` … `gv015@husc.edu.vn`.
- Sinh viên: mã như `23cntt001@husc.edu.vn`, `25ktpm004@husc.edu.vn` …

Mọi tài khoản mẫu (trừ quản trị viên) dùng chung mật khẩu `Vovanduy@123`.

## Nhóm 3

Bài thi kết thúc học phần, môn Phân tích và thiết kế hệ thống thông tin.

- Võ Quang Chiến
- Võ Văn Duy
- Nguyễn Văn Hải
- Ngô Ngọc Tuấn
