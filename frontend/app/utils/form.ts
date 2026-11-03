import { fromLocalInput, toLocalInput } from "@/utils/format";

export type FieldType =
  | "text"
  | "textarea"
  | "markdown"
  | "number"
  | "date"
  | "datetime"
  | "time"
  | "select"
  | "switch";

export type Rule = (value: unknown) => true | string;

export interface FieldOption {
  title: string;
  value: unknown;
  props?: Record<string, unknown>;
}

export interface FormField<K extends string = string> {
  key: K;
  label: string;
  type?: FieldType;
  items?: FieldOption[];
  searchable?: boolean;
  optional?: boolean;
  blank?: unknown;
  rules?: Rule[];
  min?: number;
  max?: number;
  step?: number;
  maxLength?: number;
  hint?: string;
  wide?: boolean;
  default?: unknown;
  onCreate?: boolean;
  onEdit?: boolean;
}

export type FormValues = Record<string, unknown>;

function isBlank(value: unknown) {
  return value === null || value === undefined || (typeof value === "string" && !value.trim());
}

export function rulesFor(field: FormField): Rule[] {
  const rules: Rule[] = [];
  const type = field.type ?? "text";
  if (!field.optional && type !== "switch") {
    rules.push((value) => !isBlank(value) || `Vui lòng nhập ${field.label.toLowerCase()}.`);
  }
  if (type === "number") {
    rules.push((value) => {
      if (isBlank(value)) return true;
      const number = Number(value);
      if (!Number.isFinite(number)) return "Giá trị phải là số.";
      if (field.step === undefined && !Number.isInteger(number))
        return "Giá trị phải là số nguyên.";
      if (field.min !== undefined && number < field.min)
        return `Giá trị tối thiểu là ${field.min}.`;
      if (field.max !== undefined && number > field.max) return `Giá trị tối đa là ${field.max}.`;
      return true;
    });
  }
  if (field.maxLength !== undefined) {
    const max = field.maxLength;
    rules.push((value) => String(value ?? "").length <= max || `Tối đa ${max} ký tự.`);
  }
  return [...rules, ...(field.rules ?? [])];
}

export function toInput(field: FormField, value: unknown): unknown {
  const type = field.type ?? "text";
  if (value === null || value === undefined) {
    if (field.default !== undefined) return field.default;
    return type === "switch" ? false : type === "select" ? null : "";
  }
  if (type === "datetime") return toLocalInput(String(value));
  if (type === "time") return String(value).slice(0, 5);
  if (type === "number") return String(value);
  return value;
}

export function fromInput(field: FormField, value: unknown): unknown {
  const type = field.type ?? "text";
  if (isBlank(value)) return field.optional ? (field.blank ?? null) : value;
  if (type === "number") return Number(value);
  if (type === "datetime") return fromLocalInput(String(value));
  if (type === "time") return String(value).length === 5 ? `${String(value)}:00` : value;
  if (typeof value === "string") return value.trim();
  return value;
}

export function sameValue(field: FormField, before: unknown, after: unknown): boolean {
  const type = field.type ?? "text";
  if ((before === null || before === undefined) && (after === null || after === undefined)) {
    return true;
  }
  if (type === "number") return Number(before) === Number(after);
  if (type === "datetime")
    return new Date(String(before)).getTime() === new Date(String(after)).getTime();
  if (type === "time") return String(before).slice(0, 5) === String(after).slice(0, 5);
  return before === after;
}

export function choices<T extends string>(labels: Record<T, string | { label: string }>) {
  return (Object.keys(labels) as T[]).map((value) => {
    const entry = labels[value];
    return { title: typeof entry === "string" ? entry : entry.label, value };
  });
}
