import { useEffect, useState } from "react";
import { BookOpen, FlaskConical, HelpCircle, Home as HomeIcon, Library, MessageCircle, PenLine, UserCog, UserRound } from "lucide-react";
import { api, setSession } from "./kit/api";
import { DisplayButton, go, LangButton, LoginForm, NavItem, Shell, useOnline, useRoute, useUser } from "./kit/shell";
import { Team } from "./kit/team";
import { Button, Choice, Field, Loading, Modal, Note, useAction, useKit, useLoad } from "./kit/ui";
import { Cat, Catalogue, sendAnswers, useCat } from "./lib/shared";
import { Home, ParentView, Settings, Subjects } from "./pages/Home";
import { ExamPage, Practice } from "./pages/Practice";
import { Queue, Tutor, Written } from "./pages/Write";
import { Labs } from "./pages/Labs";
import { Bank } from "./pages/Bank";

const Logo = () => (
  <span className="flex items-center gap-2 font-display text-xl font-bold">
    <img src="/icon.svg" alt="" className="h-9 w-9" />
    Medha AI
  </span>
);

function SignUp() {
  const { t } = useKit();
  const cat = useCat();
  const { busy, run } = useAction();
  const [level, setLevel] = useState("olevel"),
    [subjects, setSubjects] = useState(["physics"]),
    [age, setAge] = useState<string | null>(null),
    [ok, setOk] = useState(false);
  return (
    <form
      className="space-y-4"
      onSubmit={(e) => {
        e.preventDefault();
        const f = Object.fromEntries(new FormData(e.currentTarget)) as any;
        run("u", async () => {
          setSession(
            await api("/signup", "POST", {
              full_name: f.full_name,
              email: f.email,
              password: f.password,
              exam_date: f.exam_date || null,
              guardian_contact: f.guardian || null,
              level,
              subjects,
              under_18: age === "u",
              guardian_agrees: ok,
            }),
          );
          go("home");
        });
      }}
    >
      <Field label={t("Your name", "তোমার নাম")}>
        <input name="full_name" autoComplete="name" required minLength={2} />
      </Field>
      <Field label={t("Email", "ইমেইল")}>
        <input name="email" type="email" autoComplete="email" required />
      </Field>
      <Field label={t("Password", "পাসওয়ার্ড")} hint={t("At least 8 characters", "অন্তত ৮ অক্ষর")}>
        <input name="password" type="password" autoComplete="new-password" required minLength={8} />
      </Field>
      <Choice
        label={t("I am preparing for", "প্রস্তুতি নিচ্ছি")}
        value={level}
        onChange={setLevel}
        columns="grid-cols-3"
        options={Object.keys(cat.c.levels).map((l) => ({ value: l, label: cat.level(l) }))}
      />
      <Subjects value={subjects} onChange={setSubjects} />
      <Field label={t("Exam date", "পরীক্ষার তারিখ")} optional>
        <input name="exam_date" type="date" />
      </Field>
      <Choice
        label={t("My age", "আমার বয়স")}
        value={age}
        onChange={setAge}
        columns="grid-cols-2"
        options={[
          { value: "u", label: t("Under 18", "১৮-এর কম") },
          { value: "a", label: t("18 or over", "১৮ বা বেশি") },
        ]}
      />
      {age === "u" && (
        <div className="space-y-3 rounded-lg bg-sunken p-4">
          <p>{t("Please hand the phone to a parent or guardian for this part.", "এই অংশটি মা-বাবা বা অভিভাবককে পূরণ করতে দাও।")}</p>
          <Field label={t("Parent's phone or email", "অভিভাবকের ফোন বা ইমেইল")}>
            <input name="guardian" required />
          </Field>
          <label className="flex items-start gap-3">
            <input
              type="checkbox"
              className="mt-1 h-6 w-6 shrink-0 accent-[rgb(var(--brand))]"
              checked={ok}
              onChange={(e) => setOk(e.target.checked)}
            />
            {t(
              "I am the parent or guardian and I agree that Medha AI may store my child's study records.",
              "আমি অভিভাবক এবং মেধা এআই আমার সন্তানের পড়াশোনার তথ্য রাখতে পারবে, এতে সম্মত।",
            )}
          </label>
        </div>
      )}
      <Button type="submit" size="lg" className="w-full" busy={!!busy} disabled={!age || !subjects.length || (age === "u" && !ok)}>
        {t("Create account", "অ্যাকাউন্ট খোলো")}
      </Button>
    </form>
  );
}
function Welcome() {
  const { t } = useKit();
  const [up, setUp] = useState(false);
  useEffect(() => {
    document.title = "Medha AI";
  }, []);
  return (
    <div className="min-h-screen">
      <header className="mx-auto flex max-w-6xl items-center px-4 py-3">
        <div className="flex-1">
          <Logo />
        </div>
        <LangButton />
        <DisplayButton />
      </header>
      <main className="mx-auto grid max-w-6xl gap-10 px-4 pb-16 pt-6 lg:grid-cols-[1.2fr_1fr] lg:pt-12">
        <div>
          <h1 className="text-4xl font-bold leading-[1.2] sm:text-5xl">
            {t("See exactly where the marks go.", "নম্বর ঠিক কোথায় যায়, দেখে নাও।")}
          </h1>
          <p className="mt-4 max-w-lg text-lg text-muted">
            {t(
              "Practice, written answers marked point by point, and labs you can do at home. For SSC, HSC and O Level.",
              "অনুশীলন, পয়েন্ট ধরে লিখিত উত্তরের নম্বর, আর ঘরে বসে ল্যাব। এসএসসি, এইচএসসি ও ও লেভেলের জন্য।",
            )}
          </p>
          <figure className="booklet card mt-8 shadow-lg">
            <div className="lines text-lg">
              <p className="font-semibold">
                {t("A 10 kg body is raised 50 m. Find its potential energy.", "10 kg বস্তুকে 50 m তোলা হলো। বিভবশক্তি কত?")}
              </p>
              <p>
                <mark>
                  PE = mgh<sup className="pen ml-0.5 text-xs">✓1</sup>
                </mark>
              </p>
              <p>= 10 × 9.8 × 50</p>
              <p>
                = 4900 <span className="pen">{t("unit?", "একক?")}</span>
              </p>
              <p className="text-right">
                <span className="pen inline-block -rotate-6 rounded-full border-4 border-current px-3 py-1 font-display text-2xl">1/2</span>
              </p>
            </div>
            <figcaption className="sr-only">{t("Example of a marked answer", "নম্বর দেওয়া উত্তরের উদাহরণ")}</figcaption>
          </figure>
        </div>
        <div className="card h-fit p-6">
          <h2 className="mb-4 text-2xl font-bold">{t("Sign in", "সাইন ইন")}</h2>
          <LoginForm />
          <div className="mt-6 border-t border-line pt-4">
            <Button variant="quiet" size="lg" className="w-full" onClick={() => setUp(true)}>
              {t("New here? Create an account", "নতুন? অ্যাকাউন্ট খোলো")}
            </Button>
          </div>
        </div>
      </main>
      <Modal title={t("Create an account", "অ্যাকাউন্ট খোলো")} open={up} onClose={() => setUp(false)}>
        <SignUp />
      </Modal>
    </div>
  );
}
export default function App() {
  const user = useUser(),
    online = useOnline();
  const { t } = useKit();
  const [a, b, c] = useRoute();
  const cat = useLoad<Catalogue>(async () => {
    try {
      const d = await api("/catalogue");
      try {
        localStorage.setItem("medha.catalogue", JSON.stringify(d));
      } catch {
        /* ignore */
      }
      return d;
    } catch (e) {
      const old = localStorage.getItem("medha.catalogue");
      if (old) return JSON.parse(old);
      throw e;
    }
  });
  useEffect(() => {
    if (user?.role === "student" && online) sendAnswers();
  }, [user, online]);
  if (!cat.data)
    return (
      <div className="mx-auto max-w-lg p-10">
        <Loading of={cat} />
      </div>
    );
  const I = "h-5 w-5";
  const all: Record<string, NavItem> = {
    home: { path: "home", label: t("Home", "হোম"), icon: <HomeIcon className={I} /> },
    practice: { path: "practice", label: t("Practise", "অনুশীলন"), icon: <BookOpen className={I} /> },
    write: { path: "write", label: t("Written", "লিখিত"), icon: <PenLine className={I} /> },
    tutor: { path: "tutor", label: t("Tutor", "টিউটর"), icon: <MessageCircle className={I} /> },
    labs: { path: "labs", label: t("Labs", "ল্যাব"), icon: <FlaskConical className={I} /> },
    me: { path: "me", label: t("Me", "আমি"), icon: <UserRound className={I} /> },
    queue: { path: "queue", label: t("Marking", "খাতা দেখা"), icon: <PenLine className={I} /> },
    bank: { path: "bank", label: t("Questions", "প্রশ্ন"), icon: <Library className={I} /> },
    team: { path: "team", label: t("Team", "কর্মী"), icon: <UserCog className={I} /> },
  };
  const nav = user
    ? (
        {
          student: ["home", "practice", "write", "tutor", "labs", "me"],
          teacher: ["queue", "bank"],
          admin: ["bank", "queue", "team"],
        } as Record<string, string[]>
      )[user.role].map((k) => all[k])
    : [];
  const page = a === "exam" && user?.role === "student" ? "exam" : nav.some((x) => x.path === a) ? a : nav[0]?.path;
  return (
    <Cat.Provider value={cat.data}>
      {a === "progress" && b ? (
        <ParentView token={b} />
      ) : !user ? (
        <Welcome />
      ) : (
        <Shell user={user} nav={nav} logo={<Logo />}>
          {page === "home" ? (
            <Home />
          ) : page === "practice" ? (
            <Practice subject={b} topic={c} />
          ) : page === "exam" && b ? (
            <ExamPage key={b} subject={b} />
          ) : page === "write" ? (
            <Written id={b} />
          ) : page === "tutor" ? (
            <Tutor />
          ) : page === "labs" ? (
            <Labs key={b} id={b} />
          ) : page === "me" ? (
            <Settings />
          ) : page === "queue" ? (
            <Queue />
          ) : page === "bank" ? (
            <Bank />
          ) : page === "team" ? (
            <Team />
          ) : (
            <Note>
              <HelpCircle className="inline h-5 w-5" />
            </Note>
          )}
        </Shell>
      )}
    </Cat.Provider>
  );
}
