# Usecase Diagram

## Preview

![usecase-diagram](./usecase-diagram.png)

## Mermaid code

```
---
config:
  theme: redux-color
  fontFamily: '''Inter Variable'', sans-serif'
  layout: elk
---
usecase-beta
direction LR

actor NguoiDung("Người dùng")
actor SinhVien("Sinh viên")
actor GiangVien("Giảng viên")
actor QuanLyKhoa("Cán bộ quản lý khoa")
actor GiaoVu("Cán bộ giáo vụ")
actor Admin("Quản trị viên")
actor HoiDong("Hội đồng thẩm định")
actor HieuTruong("Hiệu trưởng")
actor VNPay("Cổng thanh toán VNPay") <<system>>

SinhVien --|> NguoiDung
GiangVien --|> NguoiDung
QuanLyKhoa --|> NguoiDung
GiaoVu --|> NguoiDung
Admin --|> NguoiDung
HoiDong --|> NguoiDung
HieuTruong --|> NguoiDung


systemBoundary Auth["Đăng nhập & Mật khẩu"]@{ type: package }:::system
  Login("Đăng nhập")
  ForgotPassword("Khôi phục mật khẩu")
  ChangePassword("Đổi mật khẩu")
  Logout("Đăng xuất")
end

NguoiDung --> Login
NguoiDung --> ForgotPassword
NguoiDung --> ChangePassword
NguoiDung --> Logout


systemBoundary Organization["Cơ cấu đào tạo"]@{ type: package }:::system
  ManageFaculty("Quản lý khoa")
  ManageMajor("Quản lý ngành đào tạo")
  ManageAcademicYear("Quản lý năm học")
  ManageSemester("Quản lý học kỳ")
end

Admin --> ManageFaculty
Admin --> ManageMajor
GiaoVu --> ManageAcademicYear
GiaoVu --> ManageSemester


systemBoundary Curriculum["Chương trình đào tạo"]@{ type: package }:::system
  ProposeCourse("Đề xuất học phần")
  ReviewCourseProposal("Xét duyệt đề xuất học phần")

  ManageCurriculum("Xây dựng và cập nhật chương trình đào tạo")
  SubmitCurriculum("Gửi chương trình đào tạo thẩm định")
  ReviewCurriculum("Thẩm định chương trình đào tạo")
  PublishCurriculum("Ban hành chương trình đào tạo")

  ViewCurriculum("Xem chương trình đào tạo")
end

GiangVien --> ProposeCourse

QuanLyKhoa --> ReviewCourseProposal
QuanLyKhoa --> ManageCurriculum
QuanLyKhoa --> SubmitCurriculum

HoiDong --> ReviewCurriculum
HieuTruong --> PublishCurriculum

SinhVien --> ViewCurriculum
GiangVien --> ViewCurriculum
QuanLyKhoa --> ViewCurriculum
GiaoVu --> ViewCurriculum


systemBoundary Training["Quản lý đào tạo"]@{ type: package }:::system
  ManageCourse("Quản lý học phần")
  ManageCourseClass("Quản lý lớp học phần")
  ApproveCourseClass("Duyệt lớp học phần")

  AssignLecturer("Phân công giảng viên")

  ManageRoom("Quản lý phòng học")
  ManageClassSchedule("Quản lý lịch học")
  ManageExamSchedule("Quản lý lịch thi")
end

GiaoVu --> ManageCourse
GiaoVu --> ManageCourseClass
GiaoVu --> ApproveCourseClass
GiaoVu --> AssignLecturer
GiaoVu --> ManageRoom
GiaoVu --> ManageClassSchedule
GiaoVu --> ManageExamSchedule


systemBoundary StudentLearning["Học tập sinh viên"]@{ type: package }:::system
  SearchCourse("Tra cứu học phần")

  RegisterCourse("Đăng ký học phần")
  CancelCourse("Hủy đăng ký học phần")

  ViewClassSchedule("Xem lịch học")
  ViewExamSchedule("Xem lịch thi")

  ViewResult("Xem kết quả học tập")
  ViewProgress("Xem tiến độ học tập")
end

SinhVien --> SearchCourse
SinhVien --> RegisterCourse
SinhVien --> CancelCourse
SinhVien --> ViewClassSchedule
SinhVien --> ViewExamSchedule
SinhVien --> ViewResult
SinhVien --> ViewProgress


systemBoundary Teaching["Giảng dạy & quản lý lớp"]@{ type: package }:::system
  ViewTeachingSchedule("Xem lịch giảng dạy")

  ViewClassList("Xem danh sách sinh viên")
  ExportStudentList("Xuất danh sách sinh viên")

  ManageAttendance("Quản lý điểm danh")

  EnterGrade("Nhập điểm")
  ImportGrade("Nhập điểm từ tệp")
  FinalizeGrade("Chốt điểm")
end

GiangVien --> ViewTeachingSchedule
GiangVien --> ViewClassList
GiangVien --> ManageAttendance
GiangVien --> EnterGrade
GiangVien --> FinalizeGrade

ExportStudentList ..> : extend ViewClassList
ImportGrade ..> : extend EnterGrade


systemBoundary Tuition["Học phí & thanh toán"]@{ type: package }:::system
  ViewTuition("Xem học phí")
  PayTuition("Thanh toán học phí")
  ProcessPayment("Xử lý giao dịch thanh toán")
  PaymentHistory("Xem lịch sử thanh toán")
end

SinhVien --> ViewTuition
SinhVien --> PayTuition
SinhVien --> PaymentHistory

PayTuition ..> : include ProcessPayment
VNPay --> ProcessPayment


systemBoundary Notification["Thông báo nội bộ"]@{ type: package }:::system
  NotifyClass("Gửi thông báo cho lớp học")
  NotifyTraining("Gửi thông báo đào tạo")
  NotifySystem("Gửi thông báo toàn hệ thống")

  ManageNotification("Quản lý thông báo đã gửi")

  ViewNotification("Xem thông báo")
  MarkAsRead("Đánh dấu đã đọc")
end

GiangVien --> NotifyClass
GiaoVu --> NotifyTraining
Admin --> NotifySystem

GiangVien --> ManageNotification
GiaoVu --> ManageNotification
Admin --> ManageNotification

NguoiDung --> ViewNotification

MarkAsRead ..> : extend ViewNotification


systemBoundary AccountManagement["Quản lý tài khoản"]@{ type: package }:::system
  CreateAccount("Tạo tài khoản")
  UpdateAccount("Cập nhật tài khoản")

  LockAccount("Khóa tài khoản")
  UnlockAccount("Mở khóa tài khoản")

  ResetPassword("Đặt lại mật khẩu")
  AssignRole("Gán vai trò")
end

Admin --> CreateAccount
Admin --> UpdateAccount
Admin --> LockAccount
Admin --> UnlockAccount
Admin --> ResetPassword
Admin --> AssignRole


systemBoundary Audit["Nhật ký hệ thống"]@{ type: package }:::system
  ViewAuditLog("Tra cứu nhật ký hoạt động")
end

Admin --> ViewAuditLog
```
