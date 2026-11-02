export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

const MESSAGES: Record<number, string> = {
  400: "Yêu cầu không hợp lệ.",
  401: "Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.",
  403: "Bạn không có quyền thực hiện thao tác này.",
  404: "Không tìm thấy dữ liệu yêu cầu.",
  409: "Dữ liệu bị xung đột với trạng thái hiện tại.",
  422: "Dữ liệu gửi lên không hợp lệ.",
  503: "Máy chủ tạm thời không phản hồi. Vui lòng thử lại sau.",
};

const SERVER_MESSAGE = "Máy chủ gặp lỗi. Vui lòng thử lại sau.";
const OFFLINE_MESSAGE = "Không kết nối được máy chủ. Kiểm tra lại kết nối mạng.";

export function failureMessage(status: number, overrides: Record<number, string> = {}): string {
  if (overrides[status]) return overrides[status];
  if (MESSAGES[status]) return MESSAGES[status];
  return status >= 500 ? SERVER_MESSAGE : `Yêu cầu thất bại (mã ${status}).`;
}

export function assertOk(response: Response, overrides: Record<number, string> = {}): void {
  if (!response.ok) {
    throw new ApiError(failureMessage(response.status, overrides), response.status);
  }
}

export function describeFailure(failure: unknown): string {
  return failure instanceof ApiError ? failure.message : OFFLINE_MESSAGE;
}
