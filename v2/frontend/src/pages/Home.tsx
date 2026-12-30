import { useState } from "react";
import { Flame, Share2 } from "lucide-react";
import { api } from "../kit/api";
import { Badge, Button, Choice, Field, Loading, Meter, Note, Page, Section, useAction, useKit, useLoad, when } from "../kit/ui";
import { go } from "../kit/shell";
import { useCat } from "../lib/shared";

export const tone = (s: number) => (s >= 0.75 ? "ok" : s >= 0.5 ? "warn" : "danger") as "ok" | "warn" | "danger";
export function Home() {
  const { t, n, prefs } = useKit();
  const cat = useCat();
  const d = useLoad<any>(() => api("/home"));
  const h = d.data,
    top = h ? Math.max(40, ...h.week.map((x: any) => x.xp)) : 1;
  const goal = 50;
  return (
    <Page title={h ? t(`Hello, ${h.nickname}`, `হ্যালো, ${h.nickname}`) : t("Home", "হোম")}>
      <Loading of={d}>
        {h && (
          <>
            <div className="grid gap-5 lg:grid-cols-[1.4fr_1fr]">
              <section className="booklet card overflow-hidden">
                <div className="lines">
                  <h2 className="font-display text-2xl leading-[32px]">
                    {h.days_left !== null ? (
                      <>
                        {t("Days to your exam", "পরীক্ষার বাকি")}:{" "}
                        <mark className="px-1">
                          {n(h.days_left)}
                          {prefs.lang === "bn" && " দিন"}
                        </mark>
                      </>
                    ) : (
                      t("Set your exam date in Settings", "সেটিংসে পরীক্ষার তারিখ দিন")
                    )}
                  </h2>
                  {h.weak.length ? (
                    <>
                      <p>{t("Work on these first:", "আগে এগুলো ধরো:")}</p>
                      {h.weak.map((w: any) => (
                        <p key={w.topic}>
                          <a href={`#/practice/${w.subject}/${w.topic}`} className="font-semibold text-brand underline underline-offset-4">
                            {cat.topic(w.topic)}
                          </a>{" "}
                          <span className="pen">{n(w.score * 100)}%</span> <span className="text-muted">{cat.subject(w.subject)}</span>
                        </p>
                      ))}
                    </>
                  ) : (
                    <p>
                      {t(
                        "Answer a few questions and your weak topics will show here.",
                        "কয়েকটি প্রশ্নের উত্তর দাও, দুর্বল বিষয়গুলো এখানে দেখাবে।",
                      )}
                    </p>
                  )}
                  <div className="py-3">
                    <Button size="lg" onClick={() => go(h.weak[0] ? `practice/${h.weak[0].subject}/${h.weak[0].topic}` : "practice")}>
                      {h.weak[0]
                        ? t(`Practise ${cat.topic(h.weak[0].topic)}`, `${cat.topic(h.weak[0].topic)} অনুশীলন`)
                        : t("Start practising", "অনুশীলন শুরু")}
                    </Button>
                  </div>
                </div>
              </section>
              <Section title={t("This week", "এই সপ্তাহ")}>
                <div className="mb-4 flex items-center gap-3">
                  <Flame className={`h-10 w-10 ${h.streak ? "text-warn" : "text-muted"}`} />
                  <div>
                    <div className="font-display text-2xl font-bold">
                      {t(`${h.streak} day${h.streak === 1 ? "" : "s"} in a row`, `টানা ${n(h.streak)} দিন`)}
                    </div>
                    <div className="text-muted">
                      {h.today ? t(`${h.today} XP today`, `আজ ${n(h.today)} XP`) : t("Nothing yet today", "আজ এখনো শুরু হয়নি")}
                    </div>
                  </div>
                </div>
                <div
                  role="img"
                  aria-label={h.week.map((x: any) => `${x.day}: ${x.xp} XP`).join(", ")}
                  className="flex h-28 items-end gap-2"
                >
                  {h.week.map((x: any) => (
                    <div key={x.day} className="flex flex-1 flex-col items-center gap-1">
                      <div
                        className={`w-full rounded-t ${x.xp >= goal ? "bg-brand" : "bg-brand/45"}`}
                        style={{ height: `${Math.max(3, (x.xp / top) * 84)}px` }}
                      />
                      <span className="text-xs text-muted">
                        {new Date(x.day).toLocaleDateString(prefs.lang === "bn" ? "bn-BD" : "en-GB", { weekday: "narrow" })}
                      </span>
                    </div>
                  ))}
                </div>
              </Section>
            </div>
            {h.waiting > 0 && (
              <Note tone="brand">
                {t(`${h.waiting} written answer is with a teacher.`, `${n(h.waiting)}টি লিখিত উত্তর শিক্ষকের কাছে আছে।`)}{" "}
                <a href="#/write" className="font-semibold underline">
                  {t("See it", "দেখো")}
                </a>
              </Note>
            )}
            <Section title={t("How well you know each topic", "কোন বিষয় কতটা জানো")}>
              {h.mastery.length ? (
                <div className="grid gap-x-8 gap-y-4 sm:grid-cols-2">
                  {[...h.mastery]
                    .sort((a: any, b: any) => a.score - b.score)
                    .map((m: any) => (
                      <Meter
                        key={m.topic}
                        label={`${cat.topic(m.topic)} (${n(m.answers)})`}
                        value={m.score * 100}
                        text={`${n(m.score * 100)}%`}
                        tone={tone(m.score)}
                      />
                    ))}
                </div>
              ) : (
                <p className="text-muted">{t("No answers yet.", "এখনো কোনো উত্তর নেই।")}</p>
              )}
              <p className="mt-3 text-sm text-muted">
                {t(
                  "Recent answers count more. The number in brackets is how many you have answered.",
                  "সাম্প্রতিক উত্তরের গুরুত্ব বেশি। বন্ধনীতে মোট উত্তরের সংখ্যা।",
                )}
              </p>
            </Section>
          </>
        )}
      </Loading>
    </Page>
  );
}

export function Settings() {
  const { t, n, prefs, toast } = useKit();
  const cat = useCat();
  const { busy, run } = useAction();
  const d = useLoad<any>(() => api("/home")),
    b = useLoad<any>(() => api("/board"));
  const [f, setF] = useState<any>(null),
    [link, setLink] = useState("");
  const h = d.data,
    v = f ?? h;
  const save = (patch: any) => {
    const x = { ...v, ...patch };
    setF(x);
    return x;
  };
  const put = (x: any) =>
    run(
      "s",
      async () => {
        await api("/settings", "PUT", {
          nickname: x.nickname,
          level: x.level,
          subjects: x.subjects,
          exam_date: x.exam_date || null,
          on_board: x.on_board,
        });
        setF(null);
        d.reload();
        b.reload();
      },
      t("Saved", "রাখা হয়েছে"),
    );
  const share = (on: boolean) =>
    run("l", async () => {
      const r = await api(`/share?on=${on}`, "POST");
      setLink(on ? `${location.origin}/#/progress/${r.token}` : "");
      d.reload();
    });
  return (
    <Page title={t("Me", "আমি")}>
      <Loading of={d}>
        {v && (
          <div className="grid gap-5 lg:grid-cols-2">
            <Section title={t("Settings", "সেটিংস")}>
              <form
                className="space-y-4"
                onSubmit={(e) => {
                  e.preventDefault();
                  put(v);
                }}
              >
                <Field label={t("Nickname", "ডাকনাম")}>
                  <input required maxLength={40} value={v.nickname} onChange={(e) => save({ nickname: e.target.value })} />
                </Field>
                <Choice
                  label={t("Level", "স্তর")}
                  value={v.level}
                  onChange={(level) => save({ level })}
                  columns="grid-cols-3"
                  options={Object.keys(cat.c.levels).map((l) => ({ value: l, label: cat.level(l) }))}
                />
                <Subjects value={v.subjects} onChange={(subjects) => save({ subjects })} />
                <Field label={t("Exam date", "পরীক্ষার তারিখ")} optional>
                  <input type="date" value={v.exam_date ?? ""} onChange={(e) => save({ exam_date: e.target.value })} />
                </Field>
                <Button type="submit" disabled={!f || !v.subjects.length} busy={busy === "s"}>
                  {t("Save", "রাখো")}
                </Button>
              </form>
            </Section>
            <div className="space-y-5">
              <Section title={t("Plan", "প্ল্যান")}>
                <p className="mb-3">
                  {t("Now on", "এখন")}{" "}
                  <Badge tone="brand">
                    {cat.c.plans.find((p) => p.id === h.plan) &&
                      t(cat.c.plans.find((p) => p.id === h.plan)!.en, cat.c.plans.find((p) => p.id === h.plan)!.bn)}
                  </Badge>
                  {h.plan_until && h.plan !== "free" && ` ${t("until", "মেয়াদ")} ${when(h.plan_until, prefs.lang, false)}`}
                </p>
                <ul className="space-y-3">
                  {cat.c.plans.map((p) => (
                    <li key={p.id} className="flex flex-wrap items-center gap-3 rounded-lg border border-line p-3">
                      <div className="flex-1">
                        <strong>{t(p.en, p.bn)}</strong> ·{" "}
                        {p.price ? t(`৳${p.price} for ${p.days} days`, `${n(p.days)} দিন ৳${n(p.price)}`) : t("free", "বিনামূল্যে")}
                        <div className="text-sm text-muted">
                          {t(
                            `${p.mark} written answers and ${p.tutor} tutor questions a day`,
                            `দিনে ${n(p.mark)}টি লিখিত উত্তর, টিউটরকে ${n(p.tutor)}টি প্রশ্ন`,
                          )}
                        </div>
                      </div>
                      {p.price > 0 &&
                        (cat.c.sandbox ? (
                          <Button
                            variant="quiet"
                            busy={busy === p.id}
                            onClick={() =>
                              run(
                                p.id,
                                async () => {
                                  await api(`/plans/${p.id}/sandbox-pay`, "POST");
                                  d.reload();
                                },
                                t("Plan started (demo, no money taken)", "প্ল্যান চালু (ডেমো, টাকা কাটা হয়নি)"),
                              )
                            }
                          >
                            {t("Try (demo)", "দেখো (ডেমো)")}
                          </Button>
                        ) : (
                          <span className="text-sm text-muted">{t("Payment opens soon", "পেমেন্ট শিগগির")}</span>
                        ))}
                    </li>
                  ))}
                </ul>
                <p className="mt-3 text-sm text-muted">
                  {t("Practice, exams and labs are free on every plan.", "অনুশীলন, পরীক্ষা ও ল্যাব সব প্ল্যানে ফ্রি।")}
                </p>
              </Section>
              <Section title={t("Share with a parent", "অভিভাবককে দেখাও")}>
                <p className="mb-3">
                  {t(
                    "They see days studied and scores by subject. Never your answers or tutor chats.",
                    "তাঁরা পড়ার দিন ও বিষয়ভিত্তিক স্কোর দেখবেন। তোমার উত্তর বা চ্যাট নয়।",
                  )}
                </p>
                {link && (
                  <div className="mb-3 flex gap-2">
                    <input
                      readOnly
                      aria-label={t("Progress link", "অগ্রগতির লিংক")}
                      className="input"
                      value={link}
                      onFocus={(e) => e.target.select()}
                    />
                    <Button
                      variant="quiet"
                      onClick={() => navigator.clipboard?.writeText(link).then(() => toast(t("Copied", "কপি হয়েছে")))}
                    >
                      {t("Copy", "কপি")}
                    </Button>
                  </div>
                )}
                <div className="flex flex-wrap gap-3">
                  <Button variant="quiet" icon={<Share2 className="h-5 w-5" />} busy={busy === "l"} onClick={() => share(true)}>
                    {h.sharing ? t("Make a new link", "নতুন লিংক") : t("Create link", "লিংক তৈরি")}
                  </Button>
                  {h.sharing && (
                    <Button variant="danger" onClick={() => share(false)}>
                      {t("Stop sharing", "বন্ধ করো")}
                    </Button>
                  )}
                </div>
                {h.sharing && !link && (
                  <p className="mt-2 text-sm text-muted">
                    {t("A link is active. Making a new one stops the old one.", "একটি লিংক চালু আছে। নতুন বানালে আগেরটি বন্ধ হবে।")}
                  </p>
                )}
              </Section>
              <Section title={t("Leaderboard this week", "এই সপ্তাহের তালিকা")}>
                <label className="mb-3 flex min-h-[44px] items-center gap-3">
                  <input
                    type="checkbox"
                    className="h-6 w-6 accent-[rgb(var(--brand))]"
                    checked={h.on_board}
                    onChange={(e) => put({ ...h, on_board: e.target.checked })}
                  />
                  {t("Show my nickname on the list", "তালিকায় আমার ডাকনাম দেখাও")}
                </label>
                <Loading of={b}>
                  {b.data?.rows.length ? (
                    <ol className="divide-y divide-line">
                      {b.data.rows.map((r: any) => (
                        <li key={r.rank} className={`flex gap-3 px-2 py-2 ${r.me ? "bg-tint font-bold" : ""}`}>
                          <span className="w-7">{n(r.rank)}</span>
                          <span className="flex-1">{r.name}</span>
                          <span>{n(r.xp)} XP</span>
                        </li>
                      ))}
                    </ol>
                  ) : (
                    <p className="text-muted">{t("Nobody yet this week.", "এই সপ্তাহে এখনো কেউ নেই।")}</p>
                  )}
                </Loading>
              </Section>
            </div>
          </div>
        )}
      </Loading>
    </Page>
  );
}
export function Subjects({ value, onChange }: { value: string[]; onChange: (v: string[]) => void }) {
  const { t } = useKit();
  const cat = useCat();
  return (
    <fieldset>
      <legend className="mb-1 font-semibold">{t("Subjects", "বিষয়")}</legend>
      <div className="grid gap-2 sm:grid-cols-3">
        {Object.keys(cat.c.subjects).map((s) => (
          <label
            key={s}
            className={`flex min-h-[48px] cursor-pointer items-center gap-3 rounded-lg border px-3 ${value.includes(s) ? "border-brand bg-tint" : "border-muted/60 bg-surface"}`}
          >
            <input
              type="checkbox"
              className="h-5 w-5 accent-[rgb(var(--brand))]"
              checked={value.includes(s)}
              onChange={() => onChange(value.includes(s) ? value.filter((x) => x !== s) : [...value, s])}
            />
            {cat.subject(s)}
          </label>
        ))}
      </div>
    </fieldset>
  );
}
export function ParentView({ token }: { token: string }) {
  const { t, n, prefs } = useKit();
  const cat = useCat();
  const d = useLoad<any>(() => api(`/progress/${token}`), [token]);
  const p = d.data;
  return (
    <main className="mx-auto max-w-2xl p-5 sm:p-10">
      <Page title={p ? t(`${p.name}'s week`, `${p.name}-এর সপ্তাহ`) : t("Progress", "অগ্রগতি")}>
        <Loading of={d}>
          {p && (
            <>
              <div className="booklet card">
                <div className="lines text-lg">
                  <p>
                    {t("Days studied in the last 7", "গত ৭ দিনে পড়েছে")}:{" "}
                    <mark className="px-1">
                      {n(p.days_active)}
                      {prefs.lang === "bn" && " দিন"}
                    </mark>
                  </p>
                  <p>
                    {t("In a row now", "এখন টানা")}: {n(p.streak)} {t("days", "দিন")}
                  </p>
                  {p.exam_date && (
                    <p>
                      {t("Exam", "পরীক্ষা")}: {when(p.exam_date, prefs.lang, false)}
                    </p>
                  )}
                </div>
              </div>
              <Section title={t("By subject", "বিষয় অনুযায়ী")}>
                {p.subjects.length ? (
                  <div className="space-y-4">
                    {p.subjects.map((s: any) => (
                      <Meter
                        key={s.subject}
                        label={`${cat.subject(s.subject)}, ${t(`${s.answers} answers`, `${n(s.answers)}টি উত্তর`)}`}
                        value={s.score * 100}
                        text={`${n(s.score * 100)}%`}
                        tone={tone(s.score)}
                      />
                    ))}
                  </div>
                ) : (
                  <p>{t("No answers this week.", "এই সপ্তাহে কোনো উত্তর নেই।")}</p>
                )}
              </Section>
              <Note>
                {t(
                  "A lower score often means they are practising hard topics. Ask what they found difficult.",
                  "স্কোর কম মানে অনেক সময় কঠিন বিষয় ধরেছে। জিজ্ঞেস করুন কোনটা কঠিন লেগেছে।",
                )}
              </Note>
            </>
          )}
        </Loading>
      </Page>
    </main>
  );
}
