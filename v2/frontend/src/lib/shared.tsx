import { createContext, useContext } from "react";
import { api, ApiError, currentUser } from "../kit/api";
import { useKit } from "../kit/ui";

type Pair = { en: string; bn: string };
export interface Catalogue {
  levels: Record<string, Pair>;
  subjects: Record<string, Pair>;
  topics: Record<string, Pair & { subject: string }>;
  plans: (Pair & { id: string; price: number; days: number; tutor: number; mark: number })[];
  sandbox: boolean;
  ai: boolean;
}
export const Cat = createContext<Catalogue>(null!);
export function useCat() {
  const c = useContext(Cat);
  const { t, prefs } = useKit();
  const p = (x?: Pair) => (x ? t(x.en, x.bn) : "");
  return {
    c,
    subject: (s: string) => p(c.subjects[s]),
    topic: (s: string) => p(c.topics[s]),
    level: (s: string) => p(c.levels[s]),
    side: (q: any) => q[prefs.lang],
  };
}
export const uid = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");

/* Practice keeps going without signal: questions are stored ahead, answers wait here. */
const key = (k: string) => `medha.${currentUser()?.id}.${k}`;
const read = <T,>(k: string, d: T): T => {
  try {
    return JSON.parse(localStorage.getItem(key(k)) || "null") ?? d;
  } catch {
    return d;
  }
};
const write = (k: string, v: unknown) => {
  try {
    localStorage.setItem(key(k), JSON.stringify(v));
  } catch {
    /* storage full or private mode */
  }
};
export async function questions(subject: string, topic: string): Promise<any[]> {
  const k = `pack.${subject}.${topic}`;
  try {
    const d = await api(`/practice?subject=${subject}&topic=${topic}&count=10`);
    write(k, d);
    return d;
  } catch (e) {
    const old = read<any[] | null>(k, null);
    if ((e as ApiError).status === 0 && old?.length) return old;
    throw e;
  }
}
export const waiting = () => read<any[]>("answers", []);
export function saveAnswer(question_id: string, chosen: number) {
  write("answers", [...waiting(), { id: uid(), question_id, chosen }]);
}
let sending: Promise<{ xp: number; streak: number } | null> | null = null;
export function sendAnswers() {
  sending ??= (async () => {
    const batch = waiting().slice(0, 200);
    if (!batch.length) return null;
    try {
      const r = await api("/practice/answers", "POST", { answers: batch });
      const sent = new Set(batch.map((a) => a.id));
      write(
        "answers",
        waiting().filter((a) => !sent.has(a.id)),
      );
      return r;
    } catch {
      return null;
    }
  })().finally(() => {
    sending = null;
  });
  return sending;
}
