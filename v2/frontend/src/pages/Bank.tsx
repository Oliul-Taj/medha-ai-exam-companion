import { useState } from "react";
import { Plus } from "lucide-react";
import { api } from "../kit/api";
import { Badge, Button, Choice, Facts, Field, Loading, Modal, Page, Section, Table, Tone, useAction, useKit, useLoad } from "../kit/ui";
import { useUser } from "../kit/shell";
import { useCat } from "../lib/shared";

const st: Record<string, [string, string, Tone]> = {
  draft: ["Needs a second check", "দ্বিতীয় যাচাই বাকি", "warn"],
  live: ["Live", "চালু", "ok"],
  pulled: ["Taken down", "সরানো", "plain"],
};
const blank = () => ({ stem: "", options: ["", "", "", ""], why: "", trap: "" });
export function Bank() {
  const { t, n } = useKit();
  const cat = useCat(),
    me = useUser()!;
  const { busy, run } = useAction();
  const s = useLoad<any>(() => api("/teach/stats")),
    d = useLoad<any[]>(() => api("/teach/questions")),
    f = useLoad<any[]>(() => api("/teach/flags"));
  const [show, setShow] = useState("all"),
    [open, setOpen] = useState<any>(null),
    [add, setAdd] = useState(false),
    [sample, setSample] = useState(""),
    [tried, setTried] = useState<any>(null);
  const [nw, setNw] = useState<any>({ topic: "motion", levels: ["olevel"], difficulty: 1, answer: 0, en: blank(), bn: blank() });
  const reload = () => {
    s.reload();
    d.reload();
    f.reload();
  };
  const status = (q: any, to: string) =>
    run("st", async () => {
      await api(`/teach/questions/${q.id}/status?to=${to}`, "POST");
      setOpen(null);
      reload();
    });
  const x = s.data,
    side = (k: "en" | "bn") => (
      <fieldset lang={k} className="space-y-3 rounded-lg border border-line p-4">
        <legend className="px-2 font-bold">{k === "en" ? "English" : "বাংলা"}</legend>
        <Field label={t("Question", "প্রশ্ন")}>
          <textarea
            rows={2}
            required
            minLength={8}
            value={nw[k].stem}
            onChange={(e) => setNw({ ...nw, [k]: { ...nw[k], stem: e.target.value } })}
          />
        </Field>
        {nw[k].options.map((o: string, i: number) => (
          <div key={i} className="flex items-center gap-2">
            <input
              type="radio"
              name={`a${k}`}
              aria-label={t(`Option ${"ABCD"[i]} is right`, `${"ABCD"[i]} সঠিক`)}
              className="h-6 w-6 accent-[rgb(var(--ok))]"
              checked={nw.answer === i}
              onChange={() => setNw({ ...nw, answer: i })}
            />
            <input
              required
              aria-label={`${t("Option", "বিকল্প")} ${"ABCD"[i]}`}
              className="input"
              value={o}
              onChange={(e) =>
                setNw({ ...nw, [k]: { ...nw[k], options: nw[k].options.map((y: string, j: number) => (j === i ? e.target.value : y)) } })
              }
            />
          </div>
        ))}
        <Field label={t("Reason", "কারণ")}>
          <textarea rows={2} value={nw[k].why} onChange={(e) => setNw({ ...nw, [k]: { ...nw[k], why: e.target.value } })} />
        </Field>
      </fieldset>
    );
  return (
    <Page
      title={t("Question bank", "প্রশ্ন ব্যাংক")}
      actions={
        <Button icon={<Plus className="h-5 w-5" />} onClick={() => setAdd(true)}>
          {t("Add question", "প্রশ্ন যোগ")}
        </Button>
      }
    >
      <Loading of={s}>
        {x && (
          <Facts
            items={[
              { label: t("Live questions", "চালু প্রশ্ন"), value: n(x.questions) },
              {
                label: t("Auto marks within 1 of teacher", "শিক্ষকের ১ নম্বরের মধ্যে"),
                value: x.agree_pct === null ? "–" : `${n(x.agree_pct)}%`,
                note: t(`${x.compared} compared. Goal: 85%`, `${n(x.compared)}টি তুলনা। লক্ষ্য: ৮৫%`),
                tone: x.agree_pct === null ? undefined : x.agree_pct >= 85 ? "ok" : "warn",
              },
              { label: t("Students", "শিক্ষার্থী"), value: n(x.students), note: t(`${x.paying} on a paid plan`, `${n(x.paying)} জন পেইড`) },
              {
                label: t("AI cost today", "আজ এআই খরচ"),
                value: `৳${n(x.ai_cost_today_bdt, 2)}`,
                note: t(`${x.ai_calls_today} requests`, `${n(x.ai_calls_today)}টি অনুরোধ`),
              },
            ]}
          />
        )}
      </Loading>
      {!!f.data?.length && (
        <Section title={t("Reported by students", "শিক্ষার্থীদের জানানো")}>
          <ul className="divide-y divide-line">
            {f.data.map((r) => (
              <li key={r.id} className="flex flex-wrap items-center gap-3 py-3">
                <div className="min-w-0 flex-1">
                  <strong>{r.note}</strong>
                  <p className="text-muted">{r.question.en.stem}</p>
                </div>
                <Button
                  variant="danger"
                  onClick={() =>
                    run("p", async () => {
                      await api(`/teach/questions/${r.question.id}/status?to=pulled`, "POST");
                      await api(`/teach/flags/${r.id}/close`, "POST");
                      reload();
                    })
                  }
                >
                  {t("Take question down", "প্রশ্ন সরান")}
                </Button>
                <Button
                  variant="quiet"
                  onClick={() =>
                    run("c", async () => {
                      await api(`/teach/flags/${r.id}/close`, "POST");
                      reload();
                    })
                  }
                >
                  {t("Question is fine", "প্রশ্ন ঠিক আছে")}
                </Button>
              </li>
            ))}
          </ul>
        </Section>
      )}
      <Choice
        hideLabel
        label={t("Show", "দেখান")}
        value={show}
        onChange={setShow}
        columns="grid-cols-2 sm:grid-cols-5"
        options={[
          { value: "all", label: t("All", "সব") },
          { value: "draft", label: t("To check", "যাচাই বাকি") },
          ...Object.keys(cat.c.subjects).map((k) => ({ value: k, label: cat.subject(k) })),
        ]}
      />
      <Loading of={d}>
        <div className="card p-4 sm:p-5">
          <Table
            caption={t("Questions", "প্রশ্ন")}
            rowKey={(q) => q.id}
            rows={(d.data ?? []).filter((q) => show === "all" || q.status === show || q.subject === show)}
            empty={t("Nothing to check.", "যাচাই করার কিছু নেই।")}
            cols={[
              {
                head: t("Question", "প্রশ্ন"),
                cell: (q) => (
                  <button
                    onClick={() => {
                      setOpen(q);
                      setTried(null);
                      setSample("");
                    }}
                    className="text-left font-semibold text-brand underline underline-offset-4"
                  >
                    {cat.side(q).stem.slice(0, 90)}
                  </button>
                ),
              },
              { head: t("Topic", "বিষয়"), cell: (q) => cat.topic(q.topic) },
              { head: t("Kind", "ধরন"), cell: (q) => (q.kind === "mcq" ? "MCQ" : t("Written", "লিখিত")) },
              { head: t("Status", "অবস্থা"), cell: (q) => <Badge tone={st[q.status][2]}>{t(st[q.status][0], st[q.status][1])}</Badge> },
            ]}
          />
        </div>
      </Loading>
      <Modal wide title={open ? cat.topic(open.topic) : ""} open={!!open} onClose={() => setOpen(null)}>
        {open && (
          <div className="space-y-4">
            {(["en", "bn"] as const).map((k) => (
              <div key={k} lang={k} className="rounded-lg bg-sunken p-4">
                <p className="font-semibold">{open[k].stem}</p>
                {open[k].options && (
                  <ol className="mt-2 space-y-1">
                    {open[k].options.map((o: string, i: number) => (
                      <li key={i} className={i === open.answer ? "font-bold text-ok" : ""}>
                        {"ABCD"[i]}. {o}
                        {i === open.answer && " ✓"}
                      </li>
                    ))}
                  </ol>
                )}
                <p className="mt-2">{open[k].why || open[k].model}</p>
              </div>
            ))}
            {open.rubric && (
              <Section title={t("Try the marking", "নম্বর দেওয়া পরখ করুন")}>
                <form
                  className="space-y-3"
                  onSubmit={(e) => {
                    e.preventDefault();
                    run("t", async () => setTried(await api(`/teach/questions/${open.id}/try-marking`, "POST", { text: sample })));
                  }}
                >
                  <Field label={t("Paste a sample answer", "একটি উত্তর লিখুন")}>
                    <textarea rows={3} value={sample} onChange={(e) => setSample(e.target.value)} />
                  </Field>
                  <Button type="submit" variant="quiet" busy={busy === "t"}>
                    {t("Mark it", "নম্বর দিন")}
                  </Button>
                </form>
                {tried && (
                  <div className="mt-3">
                    <p>
                      <span className="pen text-2xl">
                        {n(tried.marks)}/{n(tried.of)}
                      </span>{" "}
                      {t(`confidence ${Math.round(tried.confidence * 100)}%`, `নিশ্চয়তা ${n(tried.confidence * 100)}%`)}
                      {tried.to_teacher && ` · ${t("would go to a teacher", "শিক্ষকের কাছে যেত")}`}
                    </p>
                    <ul>
                      {tried.points.map((p: any) => (
                        <li key={p.id}>
                          {p.got ? "✓" : "✗"} {open.rubric.find((r: any) => r.id === p.id).en}
                          {p.evidence && <span className="text-muted"> “{p.evidence}”</span>}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </Section>
            )}
            <div className="flex gap-3">
              {open.status !== "live" && (
                <Button busy={busy === "st"} disabled={open.author === me.id} onClick={() => status(open, "live")}>
                  {open.author === me.id
                    ? t("Another teacher must approve", "অন্য শিক্ষক অনুমোদন দেবেন")
                    : t("Correct, make it live", "ঠিক আছে, চালু করুন")}
                </Button>
              )}
              {open.status === "live" && (
                <Button variant="danger" busy={busy === "st"} onClick={() => status(open, "pulled")}>
                  {t("Take down", "সরান")}
                </Button>
              )}
            </div>
          </div>
        )}
      </Modal>
      <Modal wide title={t("Add question", "প্রশ্ন যোগ")} open={add} onClose={() => setAdd(false)}>
        <form
          className="space-y-4"
          onSubmit={(e) => {
            e.preventDefault();
            run(
              "add",
              async () => {
                await api("/teach/questions", "POST", nw);
                setAdd(false);
                setNw({ ...nw, en: blank(), bn: blank() });
                reload();
              },
              t("Saved. Another teacher will check it.", "রাখা হয়েছে। অন্য শিক্ষক যাচাই করবেন।"),
            );
          }}
        >
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label={t("Topic", "বিষয়")}>
              <select value={nw.topic} onChange={(e) => setNw({ ...nw, topic: e.target.value })}>
                {Object.keys(cat.c.topics).map((k) => (
                  <option key={k} value={k}>
                    {cat.topic(k)}
                  </option>
                ))}
              </select>
            </Field>
            <Field label={t("Difficulty", "কঠিনতা")}>
              <select value={nw.difficulty} onChange={(e) => setNw({ ...nw, difficulty: +e.target.value })}>
                {[1, 2, 3].map((v) => (
                  <option key={v} value={v}>
                    {[t("Easy", "সহজ"), t("Medium", "মাঝারি"), t("Hard", "কঠিন")][v - 1]}
                  </option>
                ))}
              </select>
            </Field>
          </div>
          <fieldset>
            <legend className="font-semibold">{t("For", "কার জন্য")}</legend>
            <div className="flex gap-5">
              {Object.keys(cat.c.levels).map((l) => (
                <label key={l} className="flex min-h-[44px] items-center gap-2">
                  <input
                    type="checkbox"
                    className="h-5 w-5 accent-[rgb(var(--brand))]"
                    checked={nw.levels.includes(l)}
                    onChange={() =>
                      setNw({ ...nw, levels: nw.levels.includes(l) ? nw.levels.filter((y: string) => y !== l) : [...nw.levels, l] })
                    }
                  />
                  {cat.level(l)}
                </label>
              ))}
            </div>
          </fieldset>
          <p className="text-muted">
            {t(
              "Write original questions only. Do not copy from board or Cambridge papers.",
              "শুধু নিজের লেখা প্রশ্ন দিন। বোর্ড বা কেমব্রিজের প্রশ্ন কপি করবেন না।",
            )}
          </p>
          <div className="grid gap-4 md:grid-cols-2">
            {side("en")}
            {side("bn")}
          </div>
          <Button type="submit" busy={busy === "add"}>
            {t("Save for checking", "যাচাইয়ের জন্য রাখুন")}
          </Button>
        </form>
      </Modal>
    </Page>
  );
}
