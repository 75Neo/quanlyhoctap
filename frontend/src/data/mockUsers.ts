interface User {
  id: string;
  username: string;
  name: string;
  email: string;
  role: string;
  roleName: string;
  code: string;
  department: string;
}

export interface MockAccount {
  username: string;
  password: string;
  user: User;
  description: string;
}

export const MOCK_ACCOUNTS: MockAccount[] = [
  {
    username: 'sinhvien',
    password: 'password123',
    description: 'Tài khoản Sinh viên - Đăng ký học phần, xem lịch học/thi, xem kết quả, học phí',
    user: {
      id: 'usr_sv_001',
      username: 'sinhvien',
      name: 'Nguyễn Văn An',
      email: 'vanan.nguyen@edu.vn',
      role: 'student',
      roleName: 'Sinh viên',
      code: 'SV2024001',
      department: 'Khoa Công nghệ Thông tin',
    },
  },
  {
    username: 'giangvien',
    password: 'password123',
    description: 'Tài khoản Giảng viên - Lịch giảng dạy, danh sách lớp, nhập điểm, thông báo',
    user: {
      id: 'usr_gv_001',
      username: 'giangvien',
      name: 'TS. Trần Thị Bích',
      email: 'bich.tran@edu.vn',
      role: 'lecturer',
      roleName: 'Giảng viên',
      code: 'GV1024',
      department: 'Khoa Công nghệ Thông tin',
    },
  },
  {
    username: 'giaovu',
    password: 'password123',
    description: 'Tài khoản Cán bộ giáo vụ - Quản lý học phần, lịch thi, phân công giảng viên',
    user: {
      id: 'usr_gv_002',
      username: 'giaovu',
      name: 'Lê Văn Cường',
      email: 'cuong.le@edu.vn',
      role: 'academic_affairs',
      roleName: 'Cán bộ giáo vụ',
      code: 'CB0512',
      department: 'Phòng Đào tạo & Quản lý người học',
    },
  },
  {
    username: 'accountadmin',
    password: 'password123',
    description: 'Tài khoản Quản trị tài khoản - Tạo/khóa tài khoản, phân quyền, đặt lại mật khẩu',
    user: {
      id: 'usr_acc_001',
      username: 'accountadmin',
      name: 'Phạm Hoàng Dũng',
      email: 'dung.pham@edu.vn',
      role: 'account_admin',
      roleName: 'Quản trị tài khoản',
      code: 'QT002',
      department: 'Trung tâm Dữ liệu & CNTT',
    },
  },
  {
    username: 'admin',
    password: 'password123',
    description: 'Tài khoản Quản trị viên hệ thống - Cấu hình hệ thống, quản lý vai trò & quyền, nhật ký',
    user: {
      id: 'usr_adm_001',
      username: 'admin',
      name: 'Quản trị viên Hệ thống',
      email: 'admin@qlht.edu.vn',
      role: 'admin',
      roleName: 'Quản trị viên',
      code: 'ADMIN001',
      department: 'Ban Quản trị Hệ thống',
    },
  },
];
