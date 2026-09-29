# Usecase Diagram

## Preview

![usecase-diagram](./usecase-diagram.png)

## Mermaid code

```
usecase-beta
direction LR

actor NguoiDung("Người dùng")
actor SinhVien("Sinh viên")
actor GiangVien("Giảng viên")
actor GiaoVu("Cán bộ giáo vụ")
actor AccountAdmin("Quản trị tài khoản")
actor Admin("Quản trị viên")
actor VNPay("Cổng thanh toán VNPay") <<system>>

SinhVien --|> NguoiDung
GiangVien --|> NguoiDung
GiaoVu --|> NguoiDung
AccountAdmin --|> NguoiDung
Admin --|> AccountAdmin

systemBoundary Auth["Quản lý tài khoản & xác thực"]@{ type: package }:::system
  Login("Đăng nhập")
  VerifyLogin("Xác thực thông tin đăng nhập")
  ForgotPassword("Khôi phục mật khẩu")
  ChangePassword("Đổi mật khẩu")
  Logout("Đăng xuất")
end

NguoiDung --> Login
NguoiDung --> ForgotPassword
NguoiDung --> ChangePassword
NguoiDung --> Logout
Login ..> : include VerifyLogin

systemBoundary Training["Quản lý đào tạo"]@{ type: package }:::system
  ManageCourse("Quản lý học phần")
  ManageExamSchedule("Quản lý lịch thi")
  AssignLecturer("Phân công giảng viên")
  ApproveStudentList("Duyệt và chốt danh sách sinh viên")
end

GiaoVu --> ManageCourse
GiaoVu --> ManageExamSchedule
GiaoVu --> AssignLecturer
GiaoVu --> ApproveStudentList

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

systemBoundary Teaching["Giảng dạy & quản lý điểm"]@{ type: package }:::system
  ViewTeachingSchedule("Xem lịch giảng dạy")
  ViewClassList("Xem danh sách sinh viên")
  ExportStudentList("Xuất danh sách sinh viên")
  EnterGrade("Nhập điểm")
  ImportGrade("Nhập điểm từ tệp")
  FinalizeGrade("Chốt điểm")
end

GiangVien --> ViewTeachingSchedule
GiangVien --> ViewClassList
GiangVien --> EnterGrade
GiangVien --> FinalizeGrade

ExportStudentList ..> : extend ViewClassList
ImportGrade ..> : extend EnterGrade

systemBoundary Tuition["Học phí & thanh toán"]@{ type: package }:::system
  PayTuition("Thanh toán học phí")
end

SinhVien --> PayTuition
VNPay --> PayTuition

systemBoundary AccountManagement["Quản lý tài khoản người dùng"]@{ type: package }:::system
  CreateAccount("Tạo tài khoản")
  UpdateAccount("Cập nhật tài khoản")
  LockAccount("Khóa tài khoản")
  UnlockAccount("Mở khóa tài khoản")
  ResetPassword("Đặt lại mật khẩu")
  AssignRole("Phân quyền người dùng")
end

AccountAdmin --> CreateAccount
AccountAdmin --> UpdateAccount
AccountAdmin --> LockAccount
AccountAdmin --> UnlockAccount
AccountAdmin --> ResetPassword
AccountAdmin --> AssignRole

systemBoundary Notification["Quản lý thông báo nội bộ"]@{ type: package }:::system
  NotifyClass("Gửi thông báo cho lớp học")
  NotifyAcademic("Gửi thông báo học vụ")
  NotifySystem("Gửi thông báo toàn hệ thống")
  ManageNotification("Quản lý thông báo đã gửi")
  ViewNotification("Xem thông báo")
  MarkAsRead("Đánh dấu đã đọc")
end

GiangVien --> NotifyClass
GiaoVu --> NotifyAcademic
Admin --> NotifySystem

GiangVien --> ManageNotification
GiaoVu --> ManageNotification
Admin --> ManageNotification

NguoiDung --> ViewNotification
MarkAsRead ..> : extend ViewNotification

systemBoundary Administration["Quản trị hệ thống"]@{ type: package }:::system
  ManageRole("Quản lý vai trò")
  ManagePermission("Quản lý quyền")
  ViewSystemLog("Xem nhật ký hệ thống")
  ConfigureSystem("Cấu hình hệ thống")
end

Admin --> ManageRole
Admin --> ManagePermission
Admin --> ViewSystemLog
Admin --> ConfigureSystem
```
