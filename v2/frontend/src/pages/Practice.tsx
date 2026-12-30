import { useEffect, useRef, useState } from "react";
import { Check, Flag, Timer, X } from "lucide-react";
import { api } from "../kit/api";
import { Button, Choice, Field, Loading, Modal, Note, Page, Section, useAction, useKit, useLoad } from "../kit/ui";
import { go } from "../kit/shell";
import { questions, saveAnswer, sendAnswers, useCat } from "../lib/shared";

export function Question({
  q,
  chosen,
  onPick,
  reveal,
  number,
  keys,
}: {
  keys?: boolean;
  q: any;
  chosen: number | null;
  onPick: (i: number) => void;
  reveal: boolean;
  number?: string;
}) {
  const { t } = useKit();
  const s = useCat().side(q);
  useEffect(() => {
    if (reveal || !keys) return;
    const f = (e: KeyboardEvent) => {
      const i = "1234".indexOf(e.key);
      if (i >= 0 && !(e.target as HTMLElement).closest("textarea,input:not([type=radio]),dialog")) onPick(i);
    };
    addEventListener("keydown", f);
    return () => removeEventListener("keydown", f);
  }, [reveal, onPick, keys]);
  return (
    <div className="booklet card">
      <div className="lines">
        <fieldset>
          <legend className="text-lg font-semibold leading-[32px]">
            {number && (
              <span aria-hidden className="float-left -ml-12 w-10 text-center text-muted">
                {number}
              </span>
            )}
            {s.stem}
          </legend>
          <div className="mt-2 space-y-2">
            {s.options.map((o: string, i: number) => {
              const right = reveal && i === q.answer,
                wrong = reveal && i === chosen && !right;
              return (
                <label
                  key={i}
                  className={`relative flex min-h-[52px] cursor-pointer items-center gap-3 rounded-lg border bg-surface px-3 leading-snug has-[:focus-visible]:outline has-[:focus-visible]:outline-[3px] has-[:focus-visible]:outline-brand ${right ? "border-2 border-ok" : wrong ? "border-2 border-danger" : chosen === i ? "border-brand bg-tint ring-1 ring-brand" : "border-muted/60"} ${reveal ? "cursor-default" : "hover:border-ink"}`}
                >
                  <input type="radio" name={q.id} className="sr-only" disabled={reveal} checked={chosen === i} onChange={() => onPick(i)} />
                  <span
                    aria-hidden
                    className={`grid h-8 w-8 shrink-0 place-items-center rounded-full border font-bold ${chosen === i ? "border-brand bg-brand text-on-brand" : "border-muted"}`}
                  >
                    {"ABCD"[i]}
                  </span>
                  <span className="flex-1 text-lg">{o}</span>
                  {right && (
                    <span className="flex items-center gap-1 font-bold text-ok">
                      <Check className="h-6 w-6" />
                      {t("Right answer", "সঠিক উত্তর")}
                    </span>
                  )}
                  {wrong && (
                    <span className="flex items-center gap-1 font-bold text-danger">
                      <X className="h-6 w-6" />
                      {t("Your answer", "তোমার উত্তর")}
                    </span>
                  )}
                </label>
              );
            })}
          </div>
        </fieldset>
      </div>
    </div>
  );
}
function Report({ id }: { id: string }) {
  const { t } = useKit();
  const { busy, run } = useAction();
  const [open, setOpen] = useState(false),
    [note, setNote] = useState("");
  return (
    <>
      <Button variant="plain" icon={<Flag className="h-4 w-4" />} onClick={() => setOpen(true)}>
        {t("Something wrong here?", "ভুল মনে হচ্ছে?")}
      </Button>
      <Modal title={t("Report this question", "প্রশ্নটি জানাও")} open={open} onClose={() => setOpen(false)}>
        <form
          className="space-y-4"
          onSubmit={(e) => {
            e.preventDefault();
            run(
              "f",
              async () => {
                await api(`/questions/${id}/flag`, "POST", { note });
                setOpen(false);
                setNote("");
              },
              t("Thank you. A teacher will check it.", "ধন্যবাদ। একজন শিক্ষক দেখবেন।"),
            );
          }}
        >
          <Field label={t("What is wrong?", "কী ভুল?")}>
            <textarea rows={3} required minLength={3} value={note} onChange={(e) => setNote(e.target.value)} />
          </Field>
          <Button type="submit" busy={!!busy}>
            {t("Send", "পাঠাও")}
          </Button>
        </form>
      </Modal>
    </>
  );
}
export function Why({ q }: { q: any }) {
  const { t } = useKit();
  const s = useCat().side(q);
  return (
    <Note>
      <p>{s.why}</p>
      {s.trap && (
        <p className="mt-2">
          <strong>{t("Watch out:", "খেয়াল রাখো:")}</strong> {s.trap}
        </p>
      )}
    </Note>
  );
}

export function Practice({ subject, topic }: { subject?: string; topic?: string }) {
  const { t } = useKit();
  const cat = useCat();
  const home = useLoad<any>(() => api("/home").catch(() => ({ subjects: Object.keys(cat.c.subjects), level: "olevel" })));
  const [sub, setSub] = useState(subject ?? "");
  const s = sub || home.data?.subjects[0];
  if (subject) return <Session key={subject + topic} subject={subject} topic={topic ?? ""} />;
  return (
    <Page
      title={t("Practise", "অনুশীলন")}
      lead={t(
        "Ten questions, picked for you. Works without internet once opened.",
        "তোমার জন্য বাছাই দশটি প্রশ্ন। একবার খুললে ইন্টারনেট ছাড়াও চলে।",
      )}
    >
      <Loading of={home}>
        {home.data && (
          <>
            <Choice
              label={t("Subject", "বিষয়")}
              value={s}
              onChange={setSub}
              columns="grid-cols-3"
              options={home.data.subjects.map((x: string) => ({ value: x, label: cat.subject(x) }))}
            />
            <div className="grid gap-5 lg:grid-cols-2">
              <Section title={t("Practice", "অনুশীলন")}>
                <p className="mb-3 text-muted">{t("Answers and reasons straight away.", "সঙ্গে সঙ্গে উত্তর ও কারণ।")}</p>
                <Button size="lg" className="mb-4 w-full" onClick={() => go(`practice/${s}`)}>
                  {t("Choose for me", "আমার জন্য বেছে দাও")}
                </Button>
                <ul className="grid grid-cols-2 gap-2">
                  {Object.entries(cat.c.topics)
                    .filter(([, x]) => x.subject === s)
                    .map(([k]) => (
                      <li key={k}>
                        <a
                          href={`#/practice/${s}/${k}`}
                          className="flex min-h-[48px] items-center rounded-lg border border-muted/60 bg-surface px-3 font-semibold hover:border-ink"
                        >
                          {cat.topic(k)}
                        </a>
                      </li>
                    ))}
                </ul>
              </Section>
              <Section title={t("Timed test", "সময় ধরে পরীক্ষা")}>
                <p className="mb-3 text-muted">
                  {t(
                    "Eight questions in ten minutes. Answers at the end, like the real thing.",
                    "দশ মিনিটে আটটি প্রশ্ন। উত্তর শেষে, আসল পরীক্ষার মতো।",
                  )}
                </p>
                <Button size="lg" variant="quiet" className="w-full" icon={<Timer className="h-5 w-5" />} onClick={() => go(`exam/${s}`)}>
                  {t("Start test", "পরীক্ষা শুরু")}
                </Button>
              </Section>
            </div>
          </>
        )}
      </Loading>
    </Page>
  );
}
function Session({ subject, topic }: { subject: string; topic: string }) {
  const { t, n } = useKit();
  const cat = useCat();
  const d = useLoad(() => questions(subject, topic), [subject, topic]);
  const [i, setI] = useState(0),
    [chosen, setChosen] = useState<number | null>(null),
    [right, setRight] = useState(0),
    [result, setResult] = useState<any>(null);
  const q = d.data?.[i],
    end = d.data && i >= d.data.length;
  const next = useRef<HTMLButtonElement>(null);
  const pick = (c: number) => {
    if (chosen !== null || !q) return;
    setChosen(c);
    saveAnswer(q.id, c);
    if (c === q.answer) setRight((x) => x + 1);
    setTimeout(() => next.current?.focus(), 50);
  };
  useEffect(() => {
    if (end) sendAnswers().then(setResult);
  }, [end]);
  useEffect(
    () => () => {
      sendAnswers();
    },
    [],
  );
  const title = topic ? cat.topic(topic) : cat.subject(subject);
  return (
    <Page title={title}>
      <Loading of={d}>
        {d.data?.length === 0 ? (
          <Note>{t("No questions here for your level yet.", "তোমার স্তরের জন্য এখানে এখনো প্রশ্ন নেই।")}</Note>
        ) : end ? (
          <div className="card space-y-4 p-6 text-center">
            <div className="pen font-display text-6xl">
              {n(right)}/{n(d.data!.length)}
            </div>
            <p className="text-lg">
              {right === d.data!.length
                ? t(
                    "All correct. These come back in a few days to make sure they stick.",
                    "সব ঠিক। মনে আছে কি না দেখতে কয়েক দিন পর আবার আসবে।",
                  )
                : t("The ones you missed come back tomorrow.", "যেগুলো ভুল হয়েছে, কাল আবার আসবে।")}
            </p>
            {result?.xp > 0 && <p className="font-bold text-brand">+{n(result.xp)} XP</p>}
            {result === null && !navigator.onLine && (
              <p className="text-muted">
                {t("Saved on this device. Sent when you are online.", "এই ডিভাইসে রাখা আছে। অনলাইনে এলে পাঠানো হবে।")}
              </p>
            )}
            <div className="flex flex-wrap justify-center gap-3">
              <Button
                size="lg"
                onClick={() => {
                  setI(0);
                  setChosen(null);
                  setRight(0);
                  setResult(null);
                  d.reload();
                }}
              >
                {t("Ten more", "আরও দশটি")}
              </Button>
              <Button size="lg" variant="quiet" onClick={() => go("home")}>
                {t("Finish", "শেষ")}
              </Button>
            </div>
          </div>
        ) : (
          q && (
            <div className="space-y-4">
              <div
                role="progressbar"
                aria-label={t("Progress", "অগ্রগতি")}
                aria-valuemin={0}
                aria-valuemax={d.data!.length}
                aria-valuenow={i}
                className="flex gap-1"
              >
                {d.data!.map((_, k) => (
                  <span key={k} className={`h-2 flex-1 rounded-full ${k < i ? "bg-brand" : k === i ? "bg-brand/50" : "bg-line"}`} />
                ))}
              </div>
              <Question keys q={q} number={n(i + 1)} chosen={chosen} onPick={pick} reveal={chosen !== null} />
              <div aria-live="polite">
                {chosen !== null && (
                  <div className="space-y-4">
                    <p className={`font-display text-2xl font-bold ${chosen === q.answer ? "text-ok" : "text-danger"}`}>
                      {chosen === q.answer ? t("Correct", "সঠিক") : t("Not this time", "এবার হলো না")}
                    </p>
                    <Why q={q} />
                  </div>
                )}
              </div>
              {chosen !== null && (
                <div className="flex flex-wrap items-center gap-3">
                  <button
                    ref={next}
                    onClick={() => {
                      setI(i + 1);
                      setChosen(null);
                    }}
                    className="inline-flex min-h-[56px] items-center rounded-lg bg-brand px-8 text-lg font-semibold text-on-brand"
                  >
                    {t("Next", "পরেরটি")}
                  </button>
                  <Report id={q.id} />
                </div>
              )}
            </div>
          )
        )}
      </Loading>
    </Page>
  );
}

export function ExamPage({ subject }: { subject: string }) {
  const { t, n } = useKit();
  const cat = useCat();
  const { busy, run } = useAction();
  const [e, setE] = useState<any>(null),
    [ans, setAns] = useState<Record<string, number>>({}),
    [left, setLeft] = useState(0),
    [r, setR] = useState<any>(null);
  const ref = useRef(ans);
  ref.current = ans;
  const submit = () =>
    run("sub", async () => {
      setR(await api(`/exams/${e.id}/submit`, "POST", { answers: ref.current }));
      scrollTo(0, 0);
    });
  useEffect(() => {
    if (!e || r) return;
    const end = Date.now() + e.seconds * 1000;
    const id = setInterval(() => {
      const s = Math.max(0, Math.round((end - Date.now()) / 1000));
      setLeft(s);
      if (!s) {
        clearInterval(id);
        submit();
      }
    }, 500);
    return () => clearInterval(id); /* eslint-disable-next-line react-hooks/exhaustive-deps */
  }, [e, r]);
  const clock = `${n(Math.floor(left / 60))}:${n(left % 60).padStart(2, n(0))}`,
    done = Object.keys(ans).length;
  if (r)
    return (
      <Page title={t("Result", "ফলাফল")} actions={<Button onClick={() => go("practice")}>{t("Back to practice", "অনুশীলনে ফিরি")}</Button>}>
        <div className="card p-6 text-center">
          <div className="pen font-display text-6xl">
            {n(r.score)}/{n(r.total)}
          </div>
          {r.late && <p>{t("The time ran out before this reached us.", "উত্তর পৌঁছানোর আগেই সময় শেষ হয়ে গেছে।")}</p>}
        </div>
        {r.questions.map((q: any, k: number) => (
          <div key={q.id} className="space-y-3">
            <Question q={q} number={n(k + 1)} chosen={r.answers[q.id] ?? null} onPick={() => {}} reveal />
            <Why q={q} />
          </div>
        ))}
      </Page>
    );
  if (!e)
    return (
      <Page
        title={t(`${cat.subject(subject)} test`, `${cat.subject(subject)} পরীক্ষা`)}
        lead={t("The clock starts when you press Start. Eight questions, ten minutes.", "শুরু চাপলেই সময় গোনা শুরু। আটটি প্রশ্ন, দশ মিনিট।")}
      >
        <Button
          size="lg"
          busy={!!busy}
          onClick={() =>
            run("st", async () => {
              const x = await api("/exams", "POST", { subject, count: 8 });
              setLeft(x.seconds);
              setE(x);
            })
          }
        >
          {t("Start", "শুরু")}
        </Button>
      </Page>
    );
  return (
    <Page title={t(`${cat.subject(subject)} test`, `${cat.subject(subject)} পরীক্ষা`)}>
      <div className="sticky top-[53px] z-20 -mx-4 flex items-center gap-4 border-b border-line bg-bg px-4 py-2 lg:-mx-8 lg:px-8">
        <span role="timer" className={`font-mono text-2xl font-bold ${left < 60 ? "text-danger" : ""}`}>
          {clock}
        </span>
        <span className="flex-1 text-muted">
          {t(`${done} of ${e.questions.length} answered`, `${n(e.questions.length)}টির মধ্যে ${n(done)}টি`)}
        </span>
        <Button
          busy={!!busy}
          onClick={() =>
            (done === e.questions.length || confirm(t("Some questions are blank. Hand in anyway?", "কিছু প্রশ্ন খালি আছে। তবুও জমা দেবে?"))) &&
            submit()
          }
        >
          {t("Hand in", "জমা দাও")}
        </Button>
      </div>
      <span className="sr-only" role="status">
        {left === 60 ? t("One minute left", "এক মিনিট বাকি") : ""}
      </span>
      {e.questions.map((q: any, k: number) => (
        <Question
          key={q.id}
          q={q}
          number={n(k + 1)}
          chosen={ans[q.id] ?? null}
          onPick={(c) => setAns((a) => ({ ...a, [q.id]: c }))}
          reveal={false}
        />
      ))}
    </Page>
  );
}
