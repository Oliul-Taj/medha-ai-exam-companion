import React, { useEffect, useRef, useState } from "react";
import { Camera, Check, SendHorizontal, Trash2, X } from "lucide-react";
import { api } from "../kit/api";
import { Badge, Button, Field, Loading, Note, Page, SecureImg, Section, useAction, useKit, useLoad, when } from "../kit/ui";
import { go } from "../kit/shell";
import { useCat } from "../lib/shared";

/** Highlights the words that earned marks. Matching ignores spacing and case, as the marker does. */
function Evidence({ text, points }: { text: string; points: any[] }) {
  const { t } = useKit();
  const flat = text.toLowerCase(),
    hits = points
      .filter((p) => p.got && p.evidence)
      .map((p) => {
        const words = p.evidence.split(/\s+/).filter(Boolean);
        for (let len = words.length; len > 0; len--)
          for (let s = 0; s + len <= words.length; s++) {
            const part = words.slice(s, s + len).join(" ");
            const at = part.length > 3 ? flat.indexOf(part) : -1;
            if (at >= 0) return { a: at, b: at + part.length, id: p.id };
          }
        return null;
      })
      .filter(Boolean)
      .sort((x: any, y: any) => x.a - y.a) as { a: number; b: number; id: string }[];
  const out: React.ReactNode[] = [];
  let pos = 0;
  hits.forEach((h, i) => {
    if (h.a < pos) return;
    out.push(
      text.slice(pos, h.a),
      <mark key={i}>
        {text.slice(h.a, h.b)}
        <sup className="pen ml-0.5 text-xs">✓{h.id}</sup>
      </mark>,
    );
    pos = h.b;
  });
  return (
    <p className="whitespace-pre-wrap">
      {out}
      {text.slice(pos) || (!text && <em>{t("No text", "লেখা নেই")}</em>)}
    </p>
  );
}
export function Marked({ x, onAsk }: { x: any; onAsk?: () => void }) {
  const { t, n } = useKit();
  const cat = useCat(),
    s = cat.side(x.question);
  return (
    <article className="space-y-4">
      <div className="booklet card relative">
        <div className="lines">
          <h2 className="font-semibold leading-[32px]">{s.stem}</h2>
          <div className="mt-[32px] font-[450]">
            {x.text && <Evidence text={x.text} points={x.points} />}
            {x.has_photo && (
              <SecureImg
                path={`/scripts/${x.id}/photo`}
                alt={t("Your handwritten answer", "তোমার হাতে লেখা উত্তর")}
                className="my-3 max-h-[480px] rounded border border-line"
              />
            )}
          </div>
          {x.status !== "review" && (
            <div className="mt-2 text-right">
              <span
                aria-label={t(`${x.marks} out of ${x.question.marks}`, `${n(x.question.marks)}-এ ${n(x.marks)}`)}
                className="pen inline-block -rotate-6 rounded-full border-4 border-current px-4 py-2 font-display text-3xl"
              >
                {n(x.marks)}/{n(x.question.marks)}
              </span>
            </div>
          )}
        </div>
      </div>
      {x.status === "review" && (
        <Note tone="brand">
          <strong>{t("A teacher will mark this.", "একজন শিক্ষক এটি দেখবেন।")}</strong>{" "}
          {x.has_photo
            ? ""
            : t(
                "Your wording was not a clear match, so we would rather ask a person than guess.",
                "তোমার লেখা স্পষ্টভাবে মেলেনি, তাই আন্দাজ না করে শিক্ষককে দিচ্ছি।",
              )}
        </Note>
      )}
      {x.status !== "review" && (
        <Section title={t("Mark by mark", "প্রতিটি নম্বর")}>
          <ul className="divide-y divide-line">
            {x.points.map((p: any) => (
              <li key={p.id} className="flex gap-3 py-3">
                {p.got ? (
                  <Check aria-label={t("Earned", "পেয়েছ")} className="h-6 w-6 shrink-0 text-ok" />
                ) : (
                  <X aria-label={t("Missed", "পাওনি")} className="h-6 w-6 shrink-0 text-danger" />
                )}
                <div className="flex-1">
                  <div className="font-semibold">{t(p.en, p.bn)}</div>
                  {p.hint === "unit" && (
                    <div className="text-warn">{t("The number is right. Add the unit.", "সংখ্যা ঠিক আছে। একক যোগ করো।")}</div>
                  )}
                </div>
                <span className="pen">{p.got ? `+${n(p.marks)}` : n(0)}</span>
              </li>
            ))}
          </ul>
          {x.comment && (
            <Note tone="ok">
              <strong>{t("Teacher:", "শিক্ষক:")}</strong> {x.comment}
            </Note>
          )}
          <details className="mt-4 rounded-lg bg-sunken p-4">
            <summary className="cursor-pointer font-semibold">{t("Model answer", "নমুনা উত্তর")}</summary>
            <p className="mt-2">{s.model}</p>
            <p className="mt-2">
              <strong>{t("Watch out:", "খেয়াল রাখো:")}</strong> {s.trap}
            </p>
          </details>
          {x.status === "marked" && onAsk && (
            <div className="mt-4 flex flex-wrap items-center gap-3">
              <p className="flex-1 text-sm text-muted">
                {x.engine === "gemini"
                  ? t("Marked by AI from your photo. It can be wrong.", "ছবি দেখে এআই নম্বর দিয়েছে। ভুল হতে পারে।")
                  : t(
                      "Marked automatically by matching key points. It can miss unusual wording.",
                      "মূল পয়েন্ট মিলিয়ে স্বয়ংক্রিয় নম্বর। ভিন্ন ভাষা ধরতে নাও পারে।",
                    )}
              </p>
              <Button variant="quiet" onClick={onAsk}>
                {t("Ask a teacher to check", "শিক্ষককে দেখতে বলো")}
              </Button>
            </div>
          )}
        </Section>
      )}
    </article>
  );
}
export function Written({ id }: { id?: string }) {
  const { t, n, prefs } = useKit();
  const cat = useCat();
  const { busy, run } = useAction();
  const d = useLoad<any>(() => api("/written"));
  const [text, setText] = useState(""),
    [photo, setPhoto] = useState<File | null>(null),
    [res, setRes] = useState<any>(null);
  useEffect(() => {
    setText("");
    setPhoto(null);
    setRes(null);
    scrollTo(0, 0);
  }, [id]);
  const q = d.data?.questions.find((x: any) => x.id === id),
    old = d.data?.scripts.find((x: any) => x.id === id),
    shown = res ?? old;
  const ask = (x: any) =>
    run(
      "ask",
      async () => {
        setRes(await api(`/scripts/${x.id}/ask-teacher`, "POST"));
        d.reload();
      },
      t("Sent to a teacher", "শিক্ষকের কাছে পাঠানো হয়েছে"),
    );
  const send = () =>
    run("send", async () => {
      const f = new FormData();
      if (text.trim() && !photo) f.append("text", text);
      if (photo) f.append("photo", photo);
      setRes(await api(`/written/${id}`, "POST", f));
      d.reload();
      scrollTo(0, 0);
    });
  if (shown)
    return (
      <Page
        title={cat.topic(shown.question.topic)}
        actions={
          <Button
            variant="quiet"
            onClick={() => {
              setRes(null);
              go("write");
            }}
          >
            {t("All written work", "সব লিখিত উত্তর")}
          </Button>
        }
      >
        <Marked x={shown} onAsk={() => ask(shown)} />
      </Page>
    );
  if (q)
    return (
      <Page title={cat.topic(q.topic)} lead={t(`${q.marks} marks`, `${n(q.marks)} নম্বর`)}>
        <div className="booklet card">
          <div className="lines">
            <p className="font-semibold">{cat.side(q).stem}</p>
            <label className="sr-only" htmlFor="ans">
              {t("Your answer", "তোমার উত্তর")}
            </label>
            <textarea
              id="ans"
              rows={9}
              maxLength={6000}
              disabled={!!photo}
              placeholder={photo ? "" : t("Write your working and answer here", "হিসাব ও উত্তর এখানে লেখো")}
              value={text}
              onChange={(e) => setText(e.target.value)}
              className="mt-[32px] block w-full resize-y bg-transparent leading-[32px] outline-offset-4"
            />
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <label className="inline-flex min-h-[56px] cursor-pointer items-center gap-2 rounded-lg border border-muted/60 bg-surface px-5 font-semibold focus-within:border-brand hover:border-ink">
            <Camera className="h-5 w-5" />
            {photo ? photo.name.slice(0, 24) : t("Use a photo instead", "বদলে ছবি দাও")}
            <input
              type="file"
              accept="image/*"
              capture="environment"
              className="sr-only"
              onChange={(e) => setPhoto(e.target.files?.[0] ?? null)}
            />
          </label>
          {photo && (
            <Button variant="quiet" onClick={() => setPhoto(null)}>
              {t("Remove photo", "ছবি সরাও")}
            </Button>
          )}
          <Button size="lg" busy={!!busy} disabled={!photo && !text.trim()} onClick={send}>
            {t("Mark my answer", "নম্বর দাও")}
          </Button>
        </div>
        {photo && !cat.c.ai && (
          <p className="text-muted">
            {t(
              "A teacher marks photos, so the result takes longer. Typed answers are marked straight away.",
              "ছবি শিক্ষক দেখেন, তাই সময় লাগে। টাইপ করলে সঙ্গে সঙ্গে নম্বর।",
            )}
          </p>
        )}
      </Page>
    );
  return (
    <Page
      title={t("Written answers", "লিখিত উত্তর")}
      lead={t("Get marked the way an examiner does: one point at a time.", "পরীক্ষকের মতো করে প্রতিটি পয়েন্টে নম্বর পাও।")}
    >
      <Loading of={d}>
        {d.data && (
          <>
            <Section title={t("Choose a question", "প্রশ্ন বাছো")}>
              <ul className="divide-y divide-line">
                {d.data.questions.map((x: any) => (
                  <li key={x.id}>
                    <a href={`#/write/${x.id}`} className="flex min-h-[64px] items-center gap-4 py-3 hover:text-brand">
                      <span className="flex-1">
                        <span className="font-semibold">{cat.topic(x.topic)}</span>{" "}
                        <span className="text-muted">{cat.subject(x.subject)}</span>
                        <br />
                        {cat.side(x).stem.slice(0, 110)}…
                      </span>
                      <span className="pen whitespace-nowrap">{t(`${x.marks} marks`, `${n(x.marks)} নম্বর`)}</span>
                    </a>
                  </li>
                ))}
              </ul>
            </Section>
            <Section title={t("Your answers", "তোমার উত্তর")}>
              {d.data.scripts.length ? (
                <ul className="divide-y divide-line">
                  {d.data.scripts.map((x: any) => (
                    <li key={x.id}>
                      <a href={`#/write/${x.id}`} className="flex min-h-[56px] items-center gap-3 py-2 hover:text-brand">
                        <span className="flex-1 font-semibold">
                          {cat.topic(x.question.topic)} <span className="font-normal text-muted">{when(x.created_at, prefs.lang)}</span>
                        </span>
                        {x.status === "review" ? (
                          <Badge tone="warn">{t("With a teacher", "শিক্ষকের কাছে")}</Badge>
                        ) : (
                          <span className="pen text-xl">
                            {n(x.marks)}/{n(x.question.marks)}
                          </span>
                        )}
                      </a>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-muted">{t("Nothing yet.", "এখনো কিছু নেই।")}</p>
              )}
            </Section>
          </>
        )}
      </Loading>
    </Page>
  );
}

export function Tutor() {
  const { t, n, prefs } = useKit();
  const { busy, run } = useAction();
  const [msgs, setMsgs] = useState<any[]>([]),
    [quota, setQuota] = useState<any>(null),
    [text, setText] = useState("");
  const d = useLoad<any>(async () => {
    const r = await api("/tutor");
    setMsgs(r.messages);
    setQuota(r.quota);
    return r;
  });
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => {
    end.current?.scrollIntoView({ block: "end" });
  }, [msgs.length, busy]);
  const ask = (q: string) => {
    if (!q.trim()) return;
    setText("");
    run("a", async () => {
      try {
        const r = await api("/tutor", "POST", { text: q, lang: prefs.lang });
        setMsgs((m) => [...m, ...r.messages]);
        setQuota(r.quota);
      } catch (e) {
        setText(q);
        throw e;
      }
    });
  };
  const ideas =
    prefs.lang === "bn"
      ? ["দোলনকাল কীসের ওপর নির্ভর করে?", "টাইট্রেশনের হিসাব কীভাবে করব?", "নিশ্চায়ক দিয়ে কী বোঝা যায়?"]
      : ["Why does terminal velocity happen?", "How do I do a titration calculation?", "What does the discriminant tell me?"];
  return (
    <Page
      title={t("Tutor", "টিউটর")}
      lead={quota && t(`${quota.left} of ${quota.limit} questions left today`, `আজ ${n(quota.limit)}টির মধ্যে ${n(quota.left)}টি বাকি`)}
      actions={
        msgs.length > 0 && (
          <Button
            variant="quiet"
            icon={<Trash2 className="h-5 w-5" />}
            onClick={() =>
              confirm(t("Delete this whole chat?", "পুরো চ্যাট মুছবে?")) &&
              run("d", async () => {
                await api("/tutor", "DELETE");
                setMsgs([]);
              })
            }
          >
            {t("Clear chat", "চ্যাট মুছো")}
          </Button>
        )
      }
    >
      <Loading of={d}>
        <div className="space-y-4 pb-28">
          {!msgs.length && (
            <div className="card p-5">
              <p className="mb-3">
                {t("Ask about any topic in physics, chemistry or maths.", "পদার্থ, রসায়ন বা গণিতের যেকোনো বিষয় জিজ্ঞেস করো।")}
              </p>
              <div className="flex flex-wrap gap-2">
                {ideas.map((x) => (
                  <Button key={x} variant="quiet" onClick={() => ask(x)}>
                    {x}
                  </Button>
                ))}
              </div>
            </div>
          )}
          <ol aria-live="polite" className="space-y-4">
            {msgs.map((m) => (
              <li
                key={m.id}
                className={
                  m.role === "student"
                    ? "ml-auto max-w-[85%] rounded-2xl rounded-br-sm bg-brand px-4 py-3 text-on-brand sm:max-w-[70%]"
                    : "card max-w-[92%] px-4 py-3 sm:max-w-[80%]"
                }
              >
                <span className="sr-only">{m.role === "student" ? t("You said", "তুমি") : t("Tutor said", "টিউটর")}: </span>
                <p className="whitespace-pre-wrap">{m.text}</p>
                {m.sources.length > 0 && (
                  <p className="mt-2 border-t border-line pt-2 text-sm text-muted">
                    {t("From notes on", "নোট থেকে")}: {m.sources.map((s: any) => t(s.en, s.bn)).join(", ")}
                  </p>
                )}
              </li>
            ))}
          </ol>
          {busy === "a" && (
            <p role="status" className="text-muted">
              {t("Thinking", "ভাবছি")}…
            </p>
          )}
          <div ref={end} />
        </div>
      </Loading>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          ask(text);
        }}
        className="fixed inset-x-0 bottom-[60px] z-20 border-t border-line bg-surface p-3 lg:bottom-0 lg:left-[260px]"
      >
        <div className="mx-auto flex max-w-5xl gap-2">
          <input
            aria-label={t("Your question", "তোমার প্রশ্ন")}
            className="input"
            maxLength={800}
            placeholder={t("Ask a question", "প্রশ্ন করো")}
            value={text}
            onChange={(e) => setText(e.target.value)}
          />
          <Button
            type="submit"
            aria-label={t("Send", "পাঠাও")}
            disabled={!text.trim()}
            busy={busy === "a"}
            icon={<SendHorizontal className="h-5 w-5" />}
          />
        </div>
      </form>
    </Page>
  );
}

export function Queue() {
  const { t, n } = useKit();
  const cat = useCat();
  const { busy, run } = useAction();
  const d = useLoad<any[]>(() => api("/teach/queue"));
  const [got, setGot] = useState<string[] | null>(null),
    [comment, setComment] = useState("");
  const x = d.data?.[0],
    ticks = got ?? x?.points.filter((p: any) => p.got).map((p: any) => p.id) ?? [];
  const total = x?.question.rubric.filter((p: any) => ticks.includes(p.id)).reduce((a: number, p: any) => a + p.marks, 0);
  return (
    <Page
      title={t("Marking", "খাতা দেখা")}
      lead={d.data && t(`${d.data.length} waiting. Names are hidden.`, `${n(d.data.length)}টি বাকি। নাম দেখানো হয় না।`)}
    >
      <Loading of={d}>
        {x ? (
          <div className="grid gap-5 lg:grid-cols-[1.3fr_1fr]">
            <div className="booklet card">
              <div className="lines">
                <p className="font-semibold">{cat.side(x.question).stem}</p>
                <div className="mt-[32px]">
                  {x.text && <Evidence text={x.text} points={x.points} />}
                  {x.has_photo && (
                    <SecureImg
                      path={`/scripts/${x.id}/photo`}
                      alt={t("Handwritten answer", "হাতে লেখা উত্তর")}
                      className="my-3 rounded border border-line"
                    />
                  )}
                </div>
              </div>
            </div>
            <Section title={t("Marks", "নম্বর")}>
              <form
                className="space-y-4"
                onSubmit={(e) => {
                  e.preventDefault();
                  run(
                    "m",
                    async () => {
                      await api(`/teach/scripts/${x.id}`, "POST", { got: ticks, comment });
                      setGot(null);
                      setComment("");
                      d.reload();
                    },
                    t("Marked and returned", "নম্বর দেওয়া হয়েছে"),
                  );
                }}
              >
                <fieldset className="space-y-2">
                  <legend className="sr-only">{t("Marks earned", "যে নম্বর পেয়েছে")}</legend>
                  {x.question.rubric.map((p: any) => (
                    <label
                      key={p.id}
                      className={`flex min-h-[52px] cursor-pointer items-center gap-3 rounded-lg border px-3 ${ticks.includes(p.id) ? "border-brand bg-tint" : "border-muted/60"}`}
                    >
                      <input
                        type="checkbox"
                        className="h-6 w-6 shrink-0 accent-[rgb(var(--brand))]"
                        checked={ticks.includes(p.id)}
                        onChange={() => setGot(ticks.includes(p.id) ? ticks.filter((i: string) => i !== p.id) : [...ticks, p.id])}
                      />
                      <span className="flex-1">{t(p.en, p.bn)}</span>
                      <span className="pen">{n(p.marks)}</span>
                    </label>
                  ))}
                </fieldset>
                <div className="pen text-right font-display text-4xl">
                  {n(total)}/{n(x.question.marks)}
                </div>
                <Field label={t("Note to the student", "শিক্ষার্থীকে লেখো")} optional>
                  <textarea rows={3} value={comment} onChange={(e) => setComment(e.target.value)} />
                </Field>
                <Button type="submit" size="lg" className="w-full" busy={!!busy}>
                  {t("Return and see next", "ফেরত দিয়ে পরেরটি")}
                </Button>
                <details className="rounded-lg bg-sunken p-3">
                  <summary className="cursor-pointer font-semibold">{t("Model answer", "নমুনা উত্তর")}</summary>
                  <p className="mt-2">{cat.side(x.question).model}</p>
                </details>
              </form>
            </Section>
          </div>
        ) : (
          <p className="card p-6">{t("Nothing waiting. Well done.", "কিছু বাকি নেই। দারুণ।")}</p>
        )}
      </Loading>
    </Page>
  );
}
