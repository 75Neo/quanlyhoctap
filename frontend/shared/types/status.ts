export type StatusTone = "success" | "warning" | "error" | "info" | "neutral";

export interface StatusMeta {
  label: string;
  tone: StatusTone;
}

export type StatusMap<T extends string> = Record<T, StatusMeta>;

export function optionsOf<T extends string>(map: StatusMap<T> | Record<T, string>) {
  return (Object.keys(map) as T[]).map((value) => {
    const entry = map[value];
    return { title: typeof entry === "string" ? entry : entry.label, value };
  });
}
