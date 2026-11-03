import { ApiError, assertOk } from "@/utils/api-errors";

export async function downloadBlob(
  call: Promise<{ data?: unknown; response: Response }>,
  fallbackName: string,
  messages: Record<number, string> = {},
): Promise<void> {
  const { data, response } = await call;
  assertOk(response, messages);
  if (!(data instanceof Blob))
    throw new ApiError("Không nhận được tệp tải xuống.", response.status);

  const disposition = response.headers.get("Content-Disposition") ?? "";
  const name = /filename="?([^";]+)"?/.exec(disposition)?.[1] ?? fallbackName;
  const url = URL.createObjectURL(data);
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}
