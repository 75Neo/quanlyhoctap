const dateFormat = new Intl.DateTimeFormat("vi-VN", { dateStyle: "short" });
const dateTimeFormat = new Intl.DateTimeFormat("vi-VN", { dateStyle: "short", timeStyle: "short" });
const longDateFormat = new Intl.DateTimeFormat("vi-VN", {
  weekday: "long",
  day: "numeric",
  month: "numeric",
  year: "numeric",
});
const numberFormat = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 2 });

function parseDate(value: string): Date {
  return /^\d{4}-\d{2}-\d{2}$/.test(value) ? new Date(`${value}T00:00:00`) : new Date(value);
}

export function formatDate(value: string | null | undefined): string {
  return value ? dateFormat.format(parseDate(value)) : "—";
}

export function formatDateTime(value: string | null | undefined): string {
  return value ? dateTimeFormat.format(new Date(value)) : "—";
}

export function formatLongDate(value: string | Date): string {
  return longDateFormat.format(typeof value === "string" ? parseDate(value) : value);
}

export function formatTime(value: string | null | undefined): string {
  return value ? value.slice(0, 5) : "—";
}

export function formatNumber(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === "") return "—";
  const number = Number(value);
  return Number.isFinite(number) ? numberFormat.format(number) : String(value);
}

export function formatPeriods(start: number, end: number): string {
  return start === end ? `Tiết ${start}` : `Tiết ${start}–${end}`;
}

export function isoDate(date: Date): string {
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${month}-${day}`;
}

export function toLocalInput(value: string | null | undefined): string {
  if (!value) return "";
  const date = new Date(value);
  const offset = date.getTimezoneOffset() * 60_000;
  return new Date(date.getTime() - offset).toISOString().slice(0, 16);
}

export function fromLocalInput(value: string): string {
  return new Date(value).toISOString();
}

export function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(-2)
    .map((word) => word[0]?.toUpperCase() ?? "")
    .join("");
}

export function lecturerNames(lecturers: Record<string, string>[] | null | undefined): string {
  const names = (lecturers ?? []).map((lecturer) => lecturer.full_name).filter(Boolean);
  return names.length ? names.join(", ") : "—";
}

const relativeFormat = new Intl.RelativeTimeFormat("vi-VN", { numeric: "auto" });
const RELATIVE_STEPS: [Intl.RelativeTimeFormatUnit, number][] = [
  ["minute", 60],
  ["hour", 24],
  ["day", 7],
];

export function formatRelative(value: string | null | undefined, now = new Date()): string {
  if (!value) return "—";
  const date = new Date(value);
  let amount = (date.getTime() - now.getTime()) / 60_000;
  if (Math.abs(amount) < 1) return "Vừa xong";
  for (const [unit, size] of RELATIVE_STEPS) {
    if (Math.abs(amount) < size) return relativeFormat.format(Math.round(amount), unit);
    amount /= size;
  }
  return dateFormat.format(date);
}
