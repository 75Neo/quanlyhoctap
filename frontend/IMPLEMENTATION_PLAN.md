# Kế hoạch triển khai khu quản trị frontend

> Phạm vi: chỉ thay đổi trong `frontend/`. Không sửa `src/api/schema.d.ts` (file generated) và không sửa backend.
>
> Cách đánh dấu: đổi `- [ ]` thành `- [x]` sau khi mục đó hoàn thành và đã chạy `pnpm --filter frontend lint` + `pnpm --filter frontend build`.
>
> Cập nhật lần đầu: 2026-10-26.

---

## 1. Kết quả kiểm tra API

- [x] Đã đối chiếu `src/api/schema.d.ts` với toàn bộ lời gọi `api.*` trong `src/`.
- [x] Xác định 142 operation trong schema.
- [x] Xác định 14 operation đang được dùng.
- [x] Xác định 128 operation chưa được dùng.
- [x] Phân loại 128 operation theo role và màn hình.

### 1.1. 14 operation đang dùng

- [x] `POST /auth/login`
- [x] `GET /auth/me`
- [x] `POST /auth/logout`
- [x] `POST /auth/change-password`
- [x] `POST /auth/forgot-password`
- [x] `POST /auth/reset-password`
- [x] `GET /auth/users`
- [x] `POST /auth/users`
- [x] `PATCH /auth/users/{user_id}`
- [x] `PUT /auth/users/{user_id}/password`
- [x] `GET /auth/password-recovery-requests`
- [x] `POST /auth/password-recovery-requests/{request_id}/approve`
- [x] `POST /auth/password-recovery-requests/{request_id}/reject`
- [x] `POST /auth/password-recovery-requests/{request_id}/mark-sent`

### 1.2. Phân loại 128 operation chưa dùng

| Nhóm                       |  Số API | Màn hình dự kiến                                                           | Role ghi                              |
| -------------------------- | ------: | -------------------------------------------------------------------------- | ------------------------------------- |
| Tài khoản                  |       1 | `/admin/accounts/:id`                                                      | ADMIN                                 |
| Hồ sơ sinh viên/giảng viên |      10 | `/admin/students`, `/admin/lecturers`                                      | ADMIN                                 |
| Năm học, học kỳ            |      10 | `/admin/academic-years`, `/admin/semesters`                                | ACADEMIC_AFFAIRS                      |
| Học phần và tiên quyết     |       9 | `/admin/courses`                                                           | ACADEMIC_AFFAIRS                      |
| Chương trình học           |       9 | `/admin/curriculums`, `/admin/curriculums/:id`                             | ACADEMIC_AFFAIRS                      |
| Phòng học, tiết học        |      10 | `/admin/rooms`, `/admin/lesson-periods`                                    | ACADEMIC_AFFAIRS                      |
| Lớp học phần, phân công    |       9 | `/admin/course-classes`, `/admin/teaching-assignments`                     | ACADEMIC_AFFAIRS                      |
| Lịch học, lịch thi         |      15 | `/admin/class-schedules`, `/admin/class-sessions`, `/admin/exam-schedules` | ACADEMIC_AFFAIRS                      |
| Đợt đăng ký, ghi danh      |      12 | `/admin/registration-periods`, `/admin/enrollments`                        | ACADEMIC_AFFAIRS                      |
| Điểm, roster               |       9 | `/admin/grade-components`, `/admin/grades`, dialog roster                  | ACADEMIC_AFFAIRS (ghi điểm: LECTURER) |
| Thông báo                  |       6 | `/admin/notifications`                                                     | ADMIN/AFFAIRS/LECTURER                |
| **Tổng admin**             | **100** |                                                                            |                                       |
| Portal sinh viên (`/my/*`) |      14 | Portal                                                                     | STUDENT/LECTURER                      |
| Điểm danh                  |       4 | Portal giảng viên                                                          | LECTURER                              |
| Ghi điểm/import/finalize   |       7 | Portal giảng viên                                                          | LECTURER                              |
| Inbox/read thông báo       |       3 | Mọi user                                                                   | Tất cả                                |
| **Tổng ngoài admin**       |  **28** |                                                                            |                                       |
| **Tổng chưa dùng**         | **128** |                                                                            |                                       |

### 1.3. Trường hợp hiểu theo nghĩa hẹp "chỉ ADMIN"

- [x] Xác định `GET /auth/users/{user_id}` là API ADMIN duy nhất trong nhóm `/auth` chưa dùng.
- [x] Xác định 10 API hồ sơ sinh viên/giảng viên là ADMIN-only ở thao tác ghi.
- [ ] Chốt với người dùng: làm toàn bộ khu quản trị (100 API) hay chỉ phần ADMIN (11 API).

---

## 2. Quy ước triển khai

### 2.1. Query và mutation

- [ ] Mọi list dùng `useQuery` với key `["admin", "<domain>", ...params]`.
- [ ] Mọi tham số làm thay đổi response đều nằm trong key.
- [ ] Mọi mutation invalidate đúng prefix `["admin", "<domain>"]` trong `onSuccess`.
- [ ] Dùng `assertOk(response, overrides)` thay vì tự kiểm tra `response.ok`.
- [ ] Dùng `describeFailure(error)` để hiển thị lỗi.
- [ ] Với response 204, kiểm tra `response.status`, không dựa vào `error`.
- [ ] PATCH chỉ gửi field thay đổi; không gửi body rỗng.
- [ ] Không đưa secret (reset URL, token) vào Pinia Colada cache.

### 2.2. Type và hiển thị

- [ ] Tạo `src/types/academic.ts` (AcademicYear, Semester, Curriculum, Course + status).
- [ ] Tạo `src/types/people.ts` (StudentProfile, LecturerProfile + status).
- [ ] Tạo `src/types/scheduling.ts` (Room, LessonPeriod, CourseClass, ClassSchedule, ClassSession, ExamSchedule, TeachingAssignment + status).
- [ ] Tạo `src/types/enrollment.ts` (RegistrationPeriod, Enrollment + status).
- [ ] Tạo `src/types/grading.ts` (GradeComponent, Grade, GradingStatus, CourseResult).
- [ ] Tạo `src/types/notification.ts` (Notification + type/status).
- [ ] Mỗi file export type alias từ `components["schemas"]`, label map tiếng Việt và màu trạng thái.
- [ ] Không tự viết lại interface API.

### 2.3. Component và composable dùng chung

- [ ] `src/components/ConfirmDialog.vue`: xác nhận xoá/huỷ/mở/đóng/chốt.
- [ ] `src/components/DateField.vue`: chuyển đổi input `YYYY-MM-DD` với API `date`.
- [ ] `src/components/DateTimeField.vue`: chuyển đổi input với API `date-time`.
- [ ] `src/components/EntitySelect.vue`: select tìm kiếm cho course, semester, class, room, user, lecturer, curriculum.
- [ ] `src/components/StatusChip.vue`: chip + dot màu.
- [ ] `src/composables/usePagedQuery.ts`: chuẩn hoá `page`, `limit`, `items`, `total`, `isLoading`, `error`, `refetch`.
- [ ] `src/composables/useNotice.ts`: snackbar/thông báo thành công.
- [ ] `src/utils/downloadFile.ts`: tải blob CSV.
- [ ] Dùng `useReturnFocus` cho mọi dialog mới.
- [ ] Thêm rule validation vào `src/validation.ts`: bắt buộc nhập, max length, số nguyên dương, ngày bắt đầu ≤ ngày kết thúc, weight/max_score.

### 2.4. Điều hướng

- [ ] Thêm group "Đào tạo" cho ACADEMIC_AFFAIRS trong `src/constants/navigation.ts`.
- [ ] Thêm các mục quản trị mới cho ADMIN.
- [ ] Sửa `src/features/shell/AppBreadcrumbs.vue` để khớp prefix dài nhất, hỗ trợ route chi tiết.
- [ ] Mỗi page dùng `definePage({ meta: { roles: [...], title: "..." } })`.
- [ ] Kiểm tra điều hướng trên mobile drawer.

### 2.5. Chất lượng

- [ ] Chạy `pnpm --filter frontend lint` sau mỗi trang.
- [ ] Chạy `pnpm --filter frontend build` sau mỗi giai đoạn.
- [ ] Kiểm tra thủ công: loading, empty, error, 401/403/404/409, phân trang, focus sau dialog.
- [ ] Không thêm frontend test trừ khi được yêu cầu.
- [ ] Kiểm tra accessibility: label cho icon button, dialog có `aria-labelledby`, bảng có header rõ.

---

## 3. Checklist tổng theo giai đoạn

- [ ] Giai đoạn 0 — Nền tảng dùng chung
- [ ] Giai đoạn 1 — Tài khoản và hồ sơ
- [ ] Giai đoạn 2 — Danh mục đào tạo
- [ ] Giai đoạn 3 — Phòng, tiết, lớp và lịch
- [ ] Giai đoạn 4 — Đợt đăng ký và ghi danh
- [ ] Giai đoạn 5 — Điểm và danh sách lớp
- [ ] Giai đoạn 6 — Thông báo
- [ ] Giai đoạn 7 — Portal (tuỳ chọn, ngoài phạm vi admin)

---

## 4. Chi tiết từng giai đoạn

### Giai đoạn 0 — Nền tảng dùng chung

Mục tiêu: có đủ type, component và composable để 15 trang sau không lặp code.

- [ ] Tạo 6 file type theo mục 2.2.
- [ ] Tạo `ConfirmDialog.vue` và dùng thử ở một trang hiện có.
- [ ] Tạo `DateField.vue`, `DateTimeField.vue`.
- [ ] Tạo `EntitySelect.vue` với loading, clearable, no-data.
- [ ] Tạo `StatusChip.vue`.
- [ ] Tạo `usePagedQuery.ts`.
- [ ] Tạo `useNotice.ts`.
- [ ] Tạo `downloadFile.ts`.
- [ ] Bổ sung validation rules.
- [ ] Cập nhật navigation.
- [ ] Cập nhật breadcrumbs.
- [ ] `pnpm --filter frontend lint` pass.
- [ ] `pnpm --filter frontend build` pass.

**Định nghĩa hoàn thành:** các thành phần dùng chung đã sẵn sàng, không có page nghiệp vụ mới.

---

### Giai đoạn 1 — Tài khoản và hồ sơ (ADMIN)

#### 1.1. Chi tiết tài khoản

- [ ] Dùng `GET /auth/users/{user_id}`.
- [ ] Mở từ nút "Xem" trong `/admin/accounts`.
- [ ] Hiển thị email, họ tên, role, status, created_at, updated_at.
- [ ] Nếu role là STUDENT/LECTURER, gọi thêm hồ sơ tương ứng.
- [ ] 404 hồ sơ hiển thị "Chưa có hồ sơ".
- [ ] Có nút tạo hồ sơ khi chưa có.

#### 1.2. Hồ sơ sinh viên — `/admin/students`

- [ ] `GET /students`
- [ ] `POST /students`
- [ ] `GET /students/{user_id}`
- [ ] `PATCH /students/{user_id}`
- [ ] `DELETE /students/{user_id}`
- [ ] Bảng: mã SV, tài khoản (email/họ tên), chương trình, ngày nhập học, trạng thái.
- [ ] Tạo: chọn user role STUDENT, curriculum, student_code, enrollment_date, student_status.
- [ ] Sửa: curriculum, student_code, enrollment_date, student_status.
- [ ] Xoá có confirm.
- [ ] Hiển thị thông báo 409 khi hồ sơ đã tồn tại hoặc đang được tham chiếu.
- [ ] Trang chỉ cho role ADMIN vì cần `GET /auth/users`.

#### 1.3. Hồ sơ giảng viên — `/admin/lecturers`

- [ ] `GET /lecturers`
- [ ] `POST /lecturers`
- [ ] `GET /lecturers/{user_id}`
- [ ] `PATCH /lecturers/{user_id}`
- [ ] `DELETE /lecturers/{user_id}`
- [ ] Trường: lecturer_code, academic_title, lecturer_status, user.
- [ ] Xoá có confirm.
- [ ] Trang chỉ cho role ADMIN.

#### 1.4. Liên kết và điều hướng

- [ ] Thêm mục "Sinh viên", "Giảng viên" vào nav ADMIN.
- [ ] Cập nhật dashboard admin tools.
- [ ] Liên kết từ chi tiết tài khoản sang hồ sơ.
- [ ] Kiểm tra tạo tài khoản → tạo hồ sơ → sửa → xoá hồ sơ.
- [ ] Kiểm tra reset mật khẩu vẫn hoạt động.

**Định nghĩa hoàn thành:** phần ADMIN còn thiếu đã được phủ hết; hồ sơ SV/GV CRUD hoạt động.

---

### Giai đoạn 2 — Danh mục đào tạo

Thứ tự bắt buộc: năm học → học kỳ → học phần → chương trình.

#### 2.1. Năm học — `/admin/academic-years`

- [ ] `GET /academic-years` với `page`, `limit`, `status`.
- [ ] `POST /academic-years`
- [ ] `GET /academic-years/{year_id}`
- [ ] `PATCH /academic-years/{year_id}`
- [ ] `DELETE /academic-years/{year_id}`
- [ ] Trường: code, start_year, end_year, start_date, end_date, status.
- [ ] Lọc theo status.
- [ ] Xoá có confirm và xử lý 409.

#### 2.2. Học kỳ — `/admin/semesters`

- [ ] `GET /semesters` với `page`, `limit`, `academic_year_id`, `status`.
- [ ] `POST /semesters`
- [ ] `GET /semesters/{semester_id}`
- [ ] `PATCH /semesters/{semester_id}`
- [ ] `DELETE /semesters/{semester_id}`
- [ ] Trường: academic_year_id, semester_no, name, start_date, end_date, status.
- [ ] Lọc theo năm học và status.
- [ ] Xoá có confirm.

#### 2.3. Học phần — `/admin/courses`

- [ ] `GET /courses` với `page`, `limit`, `status`.
- [ ] `POST /courses`
- [ ] `GET /courses/{course_id}`
- [ ] `PATCH /courses/{course_id}`
- [ ] `DELETE /courses/{course_id}`
- [ ] Trường: code, name, credits, description, status.
- [ ] Lọc theo status.
- [ ] Dialog tiên quyết: `GET /courses/{course_id}/prerequisites`.
- [ ] Dialog tiên quyết: `POST /courses/{course_id}/prerequisites`.
- [ ] Dialog tiên quyết: `PATCH /courses/{course_id}/prerequisites/{prerequisite_id}`.
- [ ] Dialog tiên quyết: `DELETE /courses/{course_id}/prerequisites/{prerequisite_id}`.
- [ ] Chặn chọn chính học phần đang sửa làm tiên quyết.
- [ ] Validate minimum_grade.

#### 2.4. Chương trình học — `/admin/curriculums`

- [ ] `GET /curriculums` với `page`, `limit`, `status`.
- [ ] `POST /curriculums`
- [ ] `GET /curriculums/{curriculum_id}`
- [ ] `PATCH /curriculums/{curriculum_id}`
- [ ] `DELETE /curriculums/{curriculum_id}`
- [ ] Trường: code, name, status; version_no và total_credits chỉ đọc.
- [ ] Lọc theo status.
- [ ] Trang chi tiết `/admin/curriculums/:id`.
- [ ] `GET /curriculums/{curriculum_id}/courses`
- [ ] `POST /curriculums/{curriculum_id}/courses`
- [ ] `PUT /curriculums/{curriculum_id}/courses/{course_id}`
- [ ] `DELETE /curriculums/{curriculum_id}/courses/{course_id}`
- [ ] Bảng học phần: mã/tên, recommended_semester, is_required, course_group.
- [ ] Resolve tên học phần từ `/courses`.
- [ ] Breadcrumb cho route chi tiết hoạt động.

**Định nghĩa hoàn thành:** đủ dữ liệu nền để form lớp học, đợt đăng ký và hồ sơ sinh viên chọn được.

---

### Giai đoạn 3 — Phòng, tiết, lớp và lịch

#### 3.1. Phòng học — `/admin/rooms`

- [ ] `GET /rooms`
- [ ] `POST /rooms`
- [ ] `GET /rooms/{id}`
- [ ] `PATCH /rooms/{id}`
- [ ] `DELETE /rooms/{id}`
- [ ] Trường: code, building, capacity, status.
- [ ] Xoá có confirm.

#### 3.2. Tiết học — `/admin/lesson-periods`

- [ ] `GET /lesson-periods`
- [ ] `POST /lesson-periods`
- [ ] `GET /lesson-periods/{period_no}`
- [ ] `PATCH /lesson-periods/{period_no}`
- [ ] `DELETE /lesson-periods/{period_no}`
- [ ] Trường: period_no, name, start_time, end_time.
- [ ] Sắp xếp theo period_no.
- [ ] Xoá có confirm.

#### 3.3. Lớp học phần — `/admin/course-classes`

- [ ] `GET /course-classes` với `page`, `limit`, `course_id`, `semester_id`, `status`, `search`.
- [ ] `POST /course-classes`
- [ ] `GET /course-classes/{id}`
- [ ] `PATCH /course-classes/{id}`
- [ ] `DELETE /course-classes/{id}`
- [ ] Form tạo có mảng `schedules`:
  - [ ] room_id
  - [ ] day_of_week (1–7)
  - [ ] start_period_no
  - [ ] end_period_no
  - [ ] start_date
  - [ ] end_date
- [ ] Thêm/xoá dòng lịch trong form.
- [ ] Sửa lớp chỉ gồm trường của lớp.
- [ ] Lọc theo học phần, học kỳ, trạng thái và tìm kiếm.
- [ ] Xoá có confirm.

#### 3.4. Phân công giảng viên — `/admin/teaching-assignments`

- [ ] `GET /teaching-assignments`
- [ ] `POST /teaching-assignments`
- [ ] `GET /teaching-assignments/{course_class_id}/{lecturer_id}`
- [ ] `DELETE /teaching-assignments/{course_class_id}/{lecturer_id}`
- [ ] Tạo: chọn lớp + giảng viên.
- [ ] Xoá theo cặp ID có confirm.
- [ ] Resolve tên lớp/giảng viên từ lookup.

#### 3.5. Lịch học — `/admin/class-schedules`

- [ ] `GET /class-schedules`
- [ ] `POST /class-schedules`
- [ ] `GET /class-schedules/{id}`
- [ ] `PATCH /class-schedules/{id}`
- [ ] `DELETE /class-schedules/{id}`
- [ ] Trường: course_class_id, room_id, day_of_week, start_period_no, end_period_no, start_date, end_date.
- [ ] Xoá có confirm.

#### 3.6. Buổi học — `/admin/class-sessions`

- [ ] `GET /class-sessions`
- [ ] `POST /class-sessions`
- [ ] `GET /class-sessions/{id}`
- [ ] `PATCH /class-sessions/{id}`
- [ ] `DELETE /class-sessions/{id}`
- [ ] Trường: course_class_id, class_schedule_id, lecturer_id, room_id, tiết, session_date, topic, status.
- [ ] Xoá có confirm.

#### 3.7. Lịch thi — `/admin/exam-schedules`

- [ ] `GET /exam-schedules`
- [ ] `POST /exam-schedules`
- [ ] `GET /exam-schedules/{id}`
- [ ] `PATCH /exam-schedules/{id}`
- [ ] `DELETE /exam-schedules/{id}`
- [ ] Trường: course_class_id, room_id, tiết, type, exam_date, status.
- [ ] Xoá có confirm.

> Lưu ý: các list API của schedules/sessions/exams/assignments chỉ có `page` và `limit`, không có filter theo lớp. Làm bảng toàn cục + phân trang; không thêm query param không có trong schema.

**Định nghĩa hoàn thành:** quản lý được phòng, tiết, lớp, phân công và toàn bộ lịch.

---

### Giai đoạn 4 — Đợt đăng ký và ghi danh

#### 4.1. Đợt đăng ký — `/admin/registration-periods`

- [ ] `GET /registration-periods`
- [ ] `POST /registration-periods`
- [ ] `GET /registration-periods/{id}`
- [ ] `PATCH /registration-periods/{id}`
- [ ] `DELETE /registration-periods/{id}`
- [ ] `POST /registration-periods/{id}/open`
- [ ] `POST /registration-periods/{id}/close`
- [ ] Trường: semester_id, name, start_at, end_at, cancel_until, max_credits.
- [ ] Nút Mở/Đóng có confirm và invalidate list.
- [ ] Hiển thị trạng thái SCHEDULED/OPEN/CLOSED.

#### 4.2. Ghi danh — `/admin/enrollments`

- [ ] `GET /enrollments`
- [ ] `POST /enrollments`
- [ ] `GET /enrollments/{id}`
- [ ] `PATCH /enrollments/{id}`
- [ ] `DELETE /enrollments/{id}`
- [ ] Tạo: chọn hồ sơ sinh viên, lớp học phần, đợt đăng ký.
- [ ] Sửa: chỉ registration_period_id.
- [ ] Bảng: lớp, mã/tên học phần, tín chỉ, học kỳ, trạng thái, điểm cuối, điểm chữ.
- [ ] Xoá có confirm và xử lý 409.
- [ ] Resolve tên sinh viên hoặc hiển thị student_code khi không có quyền đọc user.

**Định nghĩa hoàn thành:** tạo đợt → mở đợt → ghi danh → sửa đợt → huỷ ghi danh.

---

### Giai đoạn 5 — Điểm và danh sách lớp

#### 5.1. Thành phần điểm — `/admin/grade-components`

- [ ] `GET /grade-components` với `page`, `limit`, `course_class_id`.
- [ ] `POST /grade-components`
- [ ] `GET /grade-components/{id}`
- [ ] `PATCH /grade-components/{id}`
- [ ] `DELETE /grade-components/{id}`
- [ ] Trường: course_class_id, name, weight, max_score, display_order.
- [ ] Lọc theo lớp.
- [ ] Validate weight/max_score là số dương.
- [ ] Xoá có confirm.

#### 5.2. Điểm — `/admin/grades` (chỉ đọc)

- [ ] `GET /grades`
- [ ] `GET /grades/{enrollment_id}/{grade_component_id}`
- [ ] Không hiển thị nút tạo/sửa/xoá vì API ghi là LECTURER-only.
- [ ] Bảng hiển thị enrollment/component hoặc resolve qua lookup.
- [ ] Ghi chú hạn chế filter theo lớp.

#### 5.3. Roster lớp

- [ ] `GET /course-classes/{course_class_id}/students`
- [ ] `GET /course-classes/{course_class_id}/students/export` với `parseAs: "blob"`.
- [ ] Mở từ action trong `/admin/course-classes`.
- [ ] Bảng: STT, MSSV, họ tên, email, trạng thái đăng ký.
- [ ] Tải CSV đúng tên file.
- [ ] Xử lý lỗi 403/404.

**Định nghĩa hoàn thành:** xem roster, tải CSV, xem thành phần điểm và bảng điểm đọc.

---

### Giai đoạn 6 — Thông báo

#### `/admin/notifications`

- [ ] `POST /notifications`
- [ ] `GET /notifications/sent`
- [ ] `GET /notifications/{notification_id}`
- [ ] `PATCH /notifications/{notification_id}`
- [ ] `DELETE /notifications/{notification_id}`
- [ ] `POST /notifications/{notification_id}/publish`
- [ ] Danh sách đã gửi: tiêu đề, loại, trạng thái, thời gian.
- [ ] Tạo nháp: type, title, content, course_class_id.
- [ ] ADMIN chỉ chọn GENERAL.
- [ ] ACADEMIC_AFFAIRS chọn ACADEMIC/GENERAL.
- [ ] LECTURER chọn CLASS + lớp.
- [ ] Sửa nháp.
- [ ] Publish có confirm.
- [ ] Archive có confirm.
- [ ] Chưa làm recipient_ids nâng cao; publish theo audience mặc định.

**Định nghĩa hoàn thành:** soạn, sửa, publish và archive thông báo.

---

### Giai đoạn 7 — Portal (tuỳ chọn, ngoài phạm vi admin)

Chỉ làm khi có yêu cầu riêng.

#### 7.1. Portal sinh viên — 14 API `/my/*`

- [ ] `GET /my/enrollments`
- [ ] `POST /my/enrollments`
- [ ] `GET /my/enrollments/{id}`
- [ ] `DELETE /my/enrollments/{id}`
- [ ] `GET /my/enrollments/summary`
- [ ] `GET /my/results`
- [ ] `GET /my/results/{course_class_id}`
- [ ] `GET /my/academic-summary`
- [ ] `GET /my/learning-progress`
- [ ] `GET /my/learning-progress/courses`
- [ ] `GET /my/learning-progress/curriculum`
- [ ] `GET /my/schedules/classes`
- [ ] `GET /my/schedules/exams`
- [ ] `GET /my/schedules/teaching`

#### 7.2. Điểm danh — 4 API

- [ ] `GET /attendance`
- [ ] `POST /attendance`
- [ ] `GET /attendance/{class_session_id}/{enrollment_id}`
- [ ] `PATCH /attendance/{class_session_id}/{enrollment_id}`

#### 7.3. Ghi điểm/import/finalize — 7 API

- [ ] `POST /grades/classes/{course_class_id}/finalize`
- [ ] `POST /grades`
- [ ] `PATCH /grades/{enrollment_id}/{grade_component_id}`
- [ ] `DELETE /grades/{enrollment_id}/{grade_component_id}`
- [ ] `GET /grades/classes/{course_class_id}/import-template`
- [ ] `POST /grades/classes/{course_class_id}/import/preview`
- [ ] `POST /grades/classes/{course_class_id}/import/confirm`

#### 7.4. Inbox thông báo — 3 API

- [ ] `GET /notifications/inbox`
- [ ] `GET /notifications/unread-count`
- [ ] `POST /notifications/{notification_id}/read`

---

## 5. Ma trận quyền

| Chức năng                               | ADMIN       | ACADEMIC_AFFAIRS     | LECTURER   | STUDENT          |
| --------------------------------------- | ----------- | -------------------- | ---------- | ---------------- |
| Tài khoản                               | Ghi         | Không                | Không      | Không            |
| Hồ sơ SV/GV                             | Ghi         | Đọc                  | Không      | Không            |
| Năm học, học kỳ, học phần, chương trình | Đọc         | Ghi                  | Đọc        | Đọc              |
| Phòng, tiết, lớp, lịch                  | Đọc         | Ghi                  | Đọc        | Đọc              |
| Đợt đăng ký                             | Đọc         | Ghi                  | Đọc        | Đọc              |
| Ghi danh                                | Đọc         | Ghi                  | Không      | Tự đăng ký       |
| Thành phần điểm                         | Đọc         | Ghi                  | Đọc        | Đọc              |
| Điểm                                    | Đọc         | Đọc                  | Ghi        | Kết quả của mình |
| Roster                                  | Đọc/Export  | Đọc/Export           | Đọc/Export | Không            |
| Thông báo                               | Gửi GENERAL | Gửi ACADEMIC/GENERAL | Gửi CLASS  | Nhận             |

- [ ] UI ẩn hoặc disable nút ghi khi role không có quyền.
- [ ] Không dựa hoàn toàn vào UI; vẫn hiển thị lỗi 403 từ API.

---

## 6. Hạn chế và rủi ro

- [ ] Đã ghi nhận: hầu hết list API không có filter server-side.
- [ ] Đã ghi nhận: nhiều response chỉ trả ID, phải resolve qua lookup.
- [ ] Đã ghi nhận: `GET /auth/users` chỉ ADMIN gọi được.
- [ ] Đã ghi nhận: ADMIN không có quyền ghi học vụ.
- [ ] Đã ghi nhận: xoá có thể trả 409 do ràng buộc dữ liệu.
- [ ] Đã ghi nhận: PATCH body rỗng bị từ chối.
- [ ] Đã ghi nhận: `period_no` là khoá path, không phải UUID.
- [ ] Đã ghi nhận: roster export là CSV blob.
- [ ] Đã ghi nhận: breadcrumbs cần sửa cho route chi tiết.
- [ ] Đã ghi nhận: seed hiện chỉ có ADMIN; cần tạo ACADEMIC_AFFAIRS để test.

---

## 7. Câu hỏi cần chốt

- [ ] Phạm vi: làm toàn bộ khu quản trị (100 API) hay chỉ phần ADMIN (11 API)?
- [ ] Đường dẫn: gom tất cả dưới `/admin/*` hay tách `/admin/*` và `/academic/*`?
- [ ] Thứ tự bắt đầu: Giai đoạn 0 + 1 hay ưu tiên danh mục (Giai đoạn 2)?
- [ ] Có cần làm Giai đoạn 7 (portal) trong cùng đợt không?

---

## 8. Nhật ký tiến độ

| Ngày       | Giai đoạn | Nội dung                                            | Trạng thái |
| ---------- | --------- | --------------------------------------------------- | ---------- |
| 2026-10-26 | Khảo sát  | Đối chiếu 142 operation, xác định 128 API chưa dùng | Hoàn thành |
|            |           |                                                     |            |
