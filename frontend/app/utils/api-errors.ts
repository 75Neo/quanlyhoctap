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

type Messages = Record<number, string>;

export async function unwrap<T>(
  call: Promise<{ data?: T; response: Response }>,
  messages: Messages = {},
): Promise<T> {
  const { data, response } = await call;
  assertOk(response, messages);
  if (data === undefined) throw new ApiError("Máy chủ không trả về dữ liệu.", response.status);
  return data;
}

export async function ensure(
  call: Promise<{ response: Response }>,
  messages: Messages = {},
): Promise<void> {
  const { response } = await call;
  assertOk(response, messages);
}

export interface PageResult<T> {
  items: T[];
  total: number;
}

export const MAX_PAGE_SIZE = 100;

export async function fetchAll<T>(load: (page: number) => Promise<PageResult<T>>): Promise<T[]> {
  const items: T[] = [];
  for (let page = 1; ; page += 1) {
    const result = await load(page);
    items.push(...result.items);
    if (result.items.length === 0 || items.length >= result.total) return items;
  }
}
