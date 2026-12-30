import { useEffect, useRef, useState } from "react";
import { Beaker, CircuitBoard, Play, RotateCcw, Rocket, Search, Timer } from "lucide-react";
import { api } from "../kit/api";
import { Button, Field, Loading, Note, Page, Section, useAction, useKit, useLoad } from "../kit/ui";
import { useCat } from "../lib/shared";

const INK = "rgb(var(--ink))",
  BLUE = "rgb(var(--brand))",
  LINE = "rgb(var(--line))",
  PEN = "rgb(var(--pen))";
const Slider = ({
  label,
  value,
  unit,
  ...p
}: {
  label: string;
  value: number;
  unit: string;
  min: number;
  max: number;
  step: number;
  onChange: (v: number) => void;
  disabled?: boolean;
}) => {
  const { n } = useKit();
  return (
    <label className="block">
      <span className="flex justify-between font-semibold">
        <span>{label}</span>
        <span>
          {n(value, 2)} {unit}
        </span>
      </span>
      <input
        type="range"
        {...p}
        value={value}
        onChange={(e) => p.onChange(+e.target.value)}
        className="h-11 w-full accent-[rgb(var(--brand))]"
      />
    </label>
  );
};
/** Round tick values (1, 2 or 5 times a power of ten) so labels are exact. */
const ticks = (max: number) => {
  const raw = max / 5,
    p = 10 ** Math.floor(Math.log10(raw)),
    step = [1, 2, 5, 10].find((k) => k * p >= raw * 0.999)! * p;
  return Array.from({ length: Math.floor(max / step + 1e-9) + 1 }, (_, i) => +(i * step).toPrecision(6));
};
function Graph({
  pts,
  x,
  y,
  line,
  xmax,
  ymax,
}: {
  pts: [number, number][];
  x: string;
  y: string;
  line?: boolean;
  xmax?: number;
  ymax?: number;
}) {
  const { n } = useKit();
  const mx = xmax ?? Math.max(1e-9, ...pts.map((p) => p[0])) * 1.1,
    my = ymax ?? Math.max(1e-9, ...pts.map((p) => p[1])) * 1.1,
    X = (v: number) => 44 + (v / mx) * 240,
    Y = (v: number) => 160 - (v / my) * 145;
  return (
    <svg
      viewBox="0 0 300 200"
      role="img"
      aria-label={`${y} / ${x}: ${pts.map((p) => p.map((v) => +v.toPrecision(3)).join(", ")).join("; ")}`}
      className="mx-auto w-full max-w-2xl"
    >
      {ticks(my).map((v) => (
        <g key={"y" + v}>
          <path d={`M44 ${Y(v)}H284`} stroke={LINE} />
          <text x="40" y={Y(v) + 3} textAnchor="end" fontSize="9" fill={INK}>
            {n(v, 4)}
          </text>
        </g>
      ))}
      {ticks(mx).map((v) => (
        <g key={"x" + v}>
          <path d={`M${X(v)} 15V160`} stroke={LINE} />
          <text x={X(v)} y="172" textAnchor="middle" fontSize="9" fill={INK}>
            {n(v, 4)}
          </text>
        </g>
      ))}
      <path d="M44 15V160H284" fill="none" stroke={INK} strokeWidth="1.500" />
      {line && <polyline points={pts.map((p) => `${X(p[0])},${Y(p[1])}`).join(" ")} fill="none" stroke={BLUE} strokeWidth="2" />}
      {!line && pts.map((p, i) => <path key={i} d={`M${X(p[0]) - 4} ${Y(p[1]) - 4}l8 8m0-8l-8 8`} stroke={BLUE} strokeWidth="2" />)}
      <text x="164" y="190" textAnchor="middle" fontSize="11" fill={INK}>
        {x}
      </text>
      <text x="12" y="88" textAnchor="middle" fontSize="11" fill={INK} transform="rotate(-90 12 88)">
        {y}
      </text>
    </svg>
  );
}
function Readings({ head, rows, clear }: { head: string[]; rows: (string | number)[][]; clear: () => void }) {
  const { t, n } = useKit();
  if (!rows.length) return <p className="text-muted">{t("No readings yet.", "এখনো কোনো পাঠ নেই।")}</p>;
  return (
    <>
      <table className="w-full text-center">
        <thead>
          <tr>
            {head.map((h) => (
              <th key={h} scope="col" className="border border-ink p-1.5">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((c, j) => (
                <td key={j} className="border border-ink p-1.5">
                  {typeof c === "number" ? n(c, 3) : c}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <Button variant="plain" onClick={clear}>
        {t("Clear readings", "পাঠ মুছো")}
      </Button>
    </>
  );
}
type P = { x: any };

/** Strong acid with strong base: pH from the excess, including water's own ions near neutral. */
export function phOf(acid: number, base: number, vb: number, va: number) {
  const d = (acid * va - base * vb) / (va + vb),
    h = (d + Math.sqrt(d * d + 4e-14)) / 2;
  return -Math.log10(h > 1e-14 ? h : 1e-14 / -d);
}
function Titration({ x }: P) {
  const { t, n } = useKit();
  const [v, setV] = useState(0),
    [rows, setRows] = useState<(string | number)[][]>([]);
  const ph = phOf(x.acid, x.base, x.flask, v),
    pink = Math.max(0, Math.min(1, (ph - 8.2) / 1.6));
  const add = (d: number) => setV((o) => Math.min(50, Math.round((o + d) * 100) / 100));
  const curve = Array.from({ length: 251 }, (_, i) => i / 5)
    .filter((q) => q <= v)
    .map((q) => [q, phOf(x.acid, x.base, x.flask, q)] as [number, number]);
  return (
    <>
      <div className="grid gap-6 md:grid-cols-2">
        <svg
          viewBox="0 0 220 330"
          role="img"
          aria-label={t(
            `Burette reading ${v} cubic centimetres. Flask is ${pink > 0.5 ? "pink" : pink > 0 ? "pale pink" : "colourless"}.`,
            `ব্যুরেট পাঠ ${n(v, 2)}। ফ্লাস্ক ${pink > 0.5 ? "গোলাপি" : pink > 0 ? "হালকা গোলাপি" : "বর্ণহীন"}।`,
          )}
          className="mx-auto h-80"
        >
          <path d="M30 320h90M50 320V10h70" stroke={INK} strokeWidth="4" fill="none" />
          <rect x="112" y="14" width="16" height="190" fill="#fff" stroke={INK} strokeWidth="1.500" />
          <rect x="113" y={15 + (v / 50) * 175} width="14" height={188 - (v / 50) * 175} fill={BLUE} opacity=".25" />
          {Array.from({ length: 11 }, (_, i) => (
            <g key={i}>
              <path d={`M112 ${15 + i * 17.5}h${i % 2 ? 5 : 9}`} stroke={INK} />
              {i % 2 === 0 && (
                <text x="134" y={19 + i * 17.5} fontSize="10" fill={INK}>
                  {n(i * 5)}
                </text>
              )}
            </g>
          ))}
          <path d="M120 204v22M112 214h16" stroke={INK} strokeWidth="3" />
          <path d="M108 240h24v18l30 52q4 8-6 8H84q-10 0-6-8l30-52Z" fill="#fff" stroke={INK} strokeWidth="2" />
          <path d="M95 282h50l14 25q3 7-4 7H85q-7 0-4-7Z" fill={`rgb(232 40 130 / ${pink * 0.75})`} stroke={LINE} />
        </svg>
        <div className="space-y-4">
          <p className="font-display text-3xl font-bold">
            {n(v, 2)} cm³ <span className="text-lg font-normal text-muted">pH {n(ph, 1)}</span>
          </p>
          <div className="grid grid-cols-3 gap-2">
            {[5, 1, 0.05].map((d) => (
              <Button key={d} variant="quiet" size="lg" onClick={() => add(d)}>
                +{n(d, 2)}
              </Button>
            ))}
          </div>
          <p className="text-sm text-muted">
            {t(
              "0.05 is one drop. The end point is the first drop that takes away the pink.",
              "০.০৫ মানে এক ফোঁটা। যে ফোঁটায় গোলাপি চলে যায়, সেটাই শেষ বিন্দু।",
            )}
          </p>
          <div className="flex flex-wrap gap-2">
            <Button onClick={() => setRows([...rows, [rows.length + 1, v]])}>{t("Record", "লিখে রাখো")}</Button>
            <Button variant="quiet" icon={<RotateCcw className="h-5 w-5" />} onClick={() => setV(0)}>
              {t("Fresh flask", "নতুন ফ্লাস্ক")}
            </Button>
          </div>
          <Readings head={["#", "cm³"]} rows={rows} clear={() => setRows([])} />
        </div>
      </div>
      <Graph line pts={curve} x={t("acid added, cm³", "যোগ করা অম্ল, cm³")} y="pH" xmax={50} ymax={14} />
    </>
  );
}
function Pendulum({ x }: P) {
  const { t, n, prefs } = useKit();
  const [L, setL] = useState(0.6),
    [start, setStart] = useState<number | null>(null),
    [clock, setClock] = useState(0),
    [rows, setRows] = useState<(string | number)[][]>([]);
  const bob = useRef<SVGGElement>(null),
    T = 2 * Math.PI * Math.sqrt(L / x.g),
    t0 = useRef(performance.now());
  useEffect(() => {
    let id = 0;
    t0.current = performance.now();
    const f = (now: number) => {
      bob.current?.setAttribute("transform", `rotate(${12 * Math.cos((2 * Math.PI * (now - t0.current)) / 1000 / T)} 110 12)`);
      id = requestAnimationFrame(f);
    };
    id = requestAnimationFrame(f);
    return () => cancelAnimationFrame(id);
  }, [T]);
  useEffect(() => {
    if (start === null) return;
    const id = setInterval(() => setClock((performance.now() - start) / 1000), 40);
    return () => clearInterval(id);
  }, [start]);
  const stop = () => {
    const s = (performance.now() - start!) / 1000;
    setStart(null);
    setClock(s);
    setRows([...rows, [L, s, s / 10, (s / 10) ** 2]]);
  };
  return (
    <>
      <div className="grid gap-6 md:grid-cols-2">
        <svg viewBox="0 0 220 260" role="img" aria-label={t("A swinging pendulum", "দুলন্ত দোলক")} className="mx-auto h-72">
          <path d="M60 12h100" stroke={INK} strokeWidth="5" />
          <path d="M110 12v240" stroke={LINE} strokeDasharray="4 4" />
          <g ref={bob}>
            <path d={`M110 12v${L * 210}`} stroke={INK} strokeWidth="1.500" />
            <circle cx="110" cy={12 + L * 210} r="11" fill={BLUE} />
          </g>
        </svg>
        <div className="space-y-4">
          <Slider label={t("Length", "দৈর্ঘ্য")} unit="m" value={L} min={0.2} max={1} step={0.05} disabled={start !== null} onChange={setL} />
          <p role="timer" className="font-mono text-4xl font-bold">
            {n(clock, 2)} s
          </p>
          {start === null ? (
            <Button
              size="lg"
              icon={<Timer className="h-5 w-5" />}
              onClick={() => {
                setClock(0);
                setStart(performance.now());
              }}
            >
              {t("Start stopwatch", "স্টপওয়াচ চালু")}
            </Button>
          ) : (
            <Button size="lg" variant="danger" onClick={stop}>
              {t("Stop after 10 swings", "১০ দোলন শেষে থামাও")}
            </Button>
          )}
          <p className="text-sm text-muted">
            {t("One swing is there and back. Count from the middle.", "একবার গিয়ে ফিরে এলে এক দোলন। মাঝখান থেকে গোনো।")}
          </p>
          {(!prefs.motion || matchMedia("(prefers-reduced-motion: reduce)").matches) && (
            <Button variant="quiet" onClick={() => setRows([...rows, [L, 10 * T, T, T * T]])}>
              {t("Take a reading for me", "আমার হয়ে পাঠ নাও")}
            </Button>
          )}
        </div>
      </div>
      <Readings head={["L (m)", t("10 swings (s)", "১০ দোলন (s)"), "T (s)", "T² (s²)"]} rows={rows} clear={() => setRows([])} />
      {rows.length > 1 && <Graph pts={rows.map((r) => [r[0] as number, r[3] as number])} x="L (m)" y="T² (s²)" />}
    </>
  );
}
function Circuit({ x }: P) {
  const { t, n } = useKit();
  const [V, setV] = useState(2),
    [rows, setRows] = useState<(string | number)[][]>([]);
  const I = Math.round((V / x.r) * 1000 * (1 + 0.012 * Math.sin(V * 7.3))) / 1000;
  return (
    <>
      <div className="grid items-center gap-6 md:grid-cols-2">
        <svg
          viewBox="0 0 300 220"
          role="img"
          aria-label={t(`Circuit. Voltmeter ${V} volts, ammeter ${I} amps.`, `বর্তনী। ভোল্টমিটার ${n(V, 1)}, অ্যামিটার ${n(I, 3)}।`)}
          className="w-full"
        >
          <g fill="none" stroke={INK} strokeWidth="2.500">
            <path d="M60 100V40h65M175 40h65v120h-65M125 160H60v-45" />
            <rect x="110" y="148" width="80" height="24" fill="#fff" />
            <path d="M90 160v36h42M168 196h42v-36" strokeWidth="1.500" />
            <path d="M44 100h32M52 115h16" strokeWidth="4" />
          </g>
          {[
            [150, 40, "A", `${n(I, 3)}`],
            [150, 190, "V", `${n(V, 1)}`],
          ].map(([cx, cy, l, v]) => (
            <g key={l as string}>
              <circle cx={cx as number} cy={cy as number} r="24" fill="#fff" stroke={INK} strokeWidth="2.500" />
              <text x={cx as number} y={(cy as number) + 4} textAnchor="middle" fontWeight="700" fontSize="11" fill={BLUE}>
                {v} {l}
              </text>
            </g>
          ))}
          <text x="150" y="165" textAnchor="middle" fontSize="13" fill={INK}>
            R = ?
          </text>
        </svg>
        <div className="space-y-4">
          <Slider label={t("Battery voltage", "ব্যাটারির ভোল্টেজ")} unit="V" value={V} min={0} max={12} step={0.5} onChange={setV} />
          <Button disabled={!V} onClick={() => setRows([...rows, [V, I]])}>
            {t("Record", "লিখে রাখো")}
          </Button>
          <Readings head={["V (V)", "I (A)"]} rows={rows} clear={() => setRows([])} />
        </div>
      </div>
      {rows.length > 1 && <Graph pts={rows.map((r) => [r[1] as number, r[0] as number])} x="I (A)" y="V (V)" />}
    </>
  );
}
function Lens({ x }: P) {
  const { t, n } = useKit();
  const [u, setU] = useState(40),
    [s, setS] = useState(20),
    [rows, setRows] = useState<(string | number)[][]>([]);
  const v = u > x.f ? 1 / (1 / x.f - 1 / u) : Infinity,
    blur = Math.min(9, Number.isFinite(v) ? (Math.abs(s - v) / v) * 22 : 9),
    k = 3.2,
    cx = 210,
    m = Number.isFinite(v) ? Math.min(2.6, s / u) : 0.5;
  return (
    <div className="space-y-5">
      <svg
        viewBox="0 0 520 170"
        role="img"
        aria-label={t(
          `Object ${u} centimetres, screen ${s} centimetres from the lens. Image is ${blur < 0.5 ? "sharp" : blur < 2.5 ? "slightly blurred" : "very blurred"}.`,
          `বস্তু ${n(u)}, পর্দা ${n(s, 1)} সেমি। প্রতিবিম্ব ${blur < 0.5 ? "স্পষ্ট" : blur < 2.5 ? "একটু ঝাপসা" : "খুব ঝাপসা"}।`,
        )}
        className="w-full"
      >
        <path d="M0 85h520" stroke={LINE} strokeWidth="1.500" />
        <path d="M210 25q16 60 0 120q-16-60 0-120" fill={BLUE} opacity=".25" stroke={BLUE} />
        <path d={`M${cx - u * k} 85V55m-7 8l7-10 7 10`} stroke={INK} strokeWidth="3" fill="none" />
        <path d={`M${cx + s * k} 15v140`} stroke={INK} strokeWidth="4" />
        <g style={{ filter: `blur(${blur * 0.6}px)` }}>
          <path
            d={`M${cx + s * k} 85v${30 * m}m-${7 * m}-${8 * m}l${7 * m} ${10 * m} ${7 * m}-${10 * m}`}
            stroke={PEN}
            strokeWidth="4"
            fill="none"
          />
        </g>
        <text x={cx - (u * k) / 2} y="165" textAnchor="middle" fontSize="13" fill={INK}>
          u = {n(u, 1)} cm
        </text>
        <text x={cx + (s * k) / 2} y="165" textAnchor="middle" fontSize="13" fill={INK}>
          v = {n(s, 1)} cm
        </text>
      </svg>
      <div className="grid gap-5 md:grid-cols-2">
        <div>
          <Slider label={t("Object distance, u", "বস্তুর দূরত্ব, u")} unit="cm" value={u} min={20} max={64} step={1} onChange={setU} />
          <Slider label={t("Screen distance, v", "পর্দার দূরত্ব, v")} unit="cm" value={s} min={8} max={92} step={0.5} onChange={setS} />
          <p className="mb-3 font-semibold" role="status">
            {blur < 0.5 ? t("Image is sharp", "প্রতিবিম্ব স্পষ্ট") : blur < 2.5 ? t("Nearly sharp", "প্রায় স্পষ্ট") : t("Blurred", "ঝাপসা")}
          </p>
          <Button onClick={() => setRows([...rows, [u, s]])}>{t("Record", "লিখে রাখো")}</Button>
        </div>
        <Readings head={["u (cm)", "v (cm)"]} rows={rows} clear={() => setRows([])} />
      </div>
    </div>
  );
}
function Projectile({ x }: P) {
  const { t, n } = useKit();
  const [a, setA] = useState(35),
    [fly, setFly] = useState<number | null>(null),
    [rows, setRows] = useState<(string | number)[][]>([]);
  const r = (a * Math.PI) / 180,
    T = (2 * x.v * Math.sin(r)) / x.g,
    R = x.v * Math.cos(r) * T,
    k = 9,
    at = (s: number) => [20 + x.v * Math.cos(r) * s * k, 190 - (x.v * Math.sin(r) * s - 0.5 * x.g * s * s) * k];
  useEffect(() => {
    if (fly === null || fly >= T) return;
    const t0 = performance.now() - fly * 1000;
    let id = requestAnimationFrame(function f(now) {
      const s = Math.min(T, (now - t0) / 1000);
      setFly(s);
      if (s < T) id = requestAnimationFrame(f);
    });
    return () => cancelAnimationFrame(id); /* eslint-disable-next-line react-hooks/exhaustive-deps */
  }, [fly === null]);
  const landed = fly !== null && fly >= T,
    p = at(fly ?? 0);
  return (
    <div className="space-y-5">
      <svg
        viewBox="0 0 500 210"
        role="img"
        aria-label={landed ? t(`Landed at ${R.toFixed(1)} metres`, `${n(R, 1)} মিটারে পড়েছে`) : t("Launcher", "নিক্ষেপক")}
        className="w-full"
      >
        <path d="M0 190h500" stroke={INK} strokeWidth="2" />
        {[0, 10, 20, 30, 40, 50].map((m) => (
          <g key={m}>
            <path d={`M${20 + m * k} 190v6`} stroke={INK} />
            <text x={20 + m * k} y="207" textAnchor="middle" fontSize="11" fill={INK}>
              {n(m)} m
            </text>
          </g>
        ))}
        <path d={`M20 190l${40 * Math.cos(r)} ${-40 * Math.sin(r)}`} stroke={BLUE} strokeWidth="9" strokeLinecap="round" />
        {fly !== null && (
          <polyline
            fill="none"
            stroke={BLUE}
            strokeDasharray="3 5"
            points={Array.from({ length: 40 }, (_, i) => at((fly * i) / 39).join(",")).join(" ")}
          />
        )}
        <circle cx={p[0]} cy={p[1]} r="6" fill={PEN} />
      </svg>
      <div className="grid gap-5 md:grid-cols-2">
        <div className="space-y-3">
          <Slider
            label={t("Angle", "কোণ")}
            unit="°"
            value={a}
            min={10}
            max={80}
            step={1}
            onChange={(v) => {
              setA(v);
              setFly(null);
            }}
          />
          <div className="flex flex-wrap gap-2">
            <Button
              icon={<Play className="h-5 w-5" />}
              onClick={() => {
                setFly(null);
                setTimeout(() => setFly(0));
              }}
            >
              {t("Launch", "ছোড়ো")}
            </Button>
            <Button variant="quiet" disabled={!landed} onClick={() => setRows([...rows, [a, Math.round(R * 10) / 10]])}>
              {t("Record", "লিখে রাখো")} {landed && `${n(R, 1)} m`}
            </Button>
          </div>
        </div>
        <Readings head={[t("Angle (°)", "কোণ (°)"), t("Range (m)", "পাল্লা (m)")]} rows={rows} clear={() => setRows([])} />
      </div>
    </div>
  );
}
const LABS = {
  titration: {
    C: Titration,
    icon: Beaker,
    subject: "chemistry",
    en: ["Acid-base titration", "Find the concentration of the sodium hydroxide.", "Concentration, mol/dm³"],
    bn: ["অম্ল-ক্ষার টাইট্রেশন", "সোডিয়াম হাইড্রক্সাইডের ঘনমাত্রা বের করো।", "ঘনমাত্রা, mol/dm³"],
    how: [
      "25.0 cm³ of NaOH is in the flask with phenolphthalein. The burette holds 0.100 mol/dm³ HCl. NaOH + HCl → NaCl + H₂O, so the moles are equal at the end point.",
      "ফ্লাস্কে 25.0 cm³ NaOH ও ফেনলফথ্যালিন। ব্যুরেটে 0.100 mol/dm³ HCl। NaOH + HCl → NaCl + H₂O, তাই শেষ বিন্দুতে মোল সমান।",
    ],
  },
  pendulum: {
    C: Pendulum,
    icon: Timer,
    subject: "physics",
    en: ["Pendulum on another planet", "Find g where this pendulum is swinging.", "g, m/s²"],
    bn: ["অন্য গ্রহে দোলক", "দোলকটি যেখানে আছে, সেখানকার g বের করো।", "g, m/s²"],
    how: [
      "Time ten swings at two or more lengths. T = 2π√(L/g), so g = 4π²L ÷ T².",
      "দুই বা বেশি দৈর্ঘ্যে দশ দোলনের সময় নাও। T = 2π√(L/g), তাই g = 4π²L ÷ T²।",
    ],
  },
  circuit: {
    C: Circuit,
    icon: CircuitBoard,
    subject: "physics",
    en: ["Unknown resistor", "Find the resistance.", "Resistance, Ω"],
    bn: ["অজানা রোধ", "রোধ বের করো।", "রোধ, Ω"],
    how: [
      "Take several readings, plot V against I, and use the gradient. The meters are not perfect, so one reading is not enough.",
      "কয়েকটি পাঠ নাও, I-এর বিপরীতে V আঁকো, ঢাল নাও। মিটার নিখুঁত নয়, তাই একটি পাঠ যথেষ্ট নয়।",
    ],
  },
  lens: {
    C: Lens,
    icon: Search,
    subject: "physics",
    en: ["Focal length of a lens", "Find the focal length.", "Focal length, cm"],
    bn: ["লেন্সের ফোকাস দূরত্ব", "ফোকাস দূরত্ব বের করো।", "ফোকাস দূরত্ব, cm"],
    how: ["Move the screen until the image is sharp. 1/f = 1/u + 1/v.", "প্রতিবিম্ব স্পষ্ট না হওয়া পর্যন্ত পর্দা সরাও। 1/f = 1/u + 1/v।"],
  },
  projectile: {
    C: Projectile,
    icon: Rocket,
    subject: "physics",
    en: ["Projectile", "Find the launch speed.", "Speed, m/s"],
    bn: ["প্রাস", "নিক্ষেপ বেগ বের করো।", "বেগ, m/s"],
    how: [
      "Range = v² sin 2θ ÷ g, with g = 9.81 m/s². No air resistance here.",
      "পাল্লা = v² sin 2θ ÷ g, g = 9.81 m/s²। এখানে বাতাসের বাধা নেই।",
    ],
  },
} as const;
export function Labs({ id }: { id?: string }) {
  const { t, n, prefs } = useKit();
  const cat = useCat();
  const lab = LABS[id as keyof typeof LABS];
  const d = useLoad<any>(() => (lab ? api(`/labs/${id}`) : Promise.resolve({})), [id]);
  const { busy, run } = useAction();
  const [val, setVal] = useState(""),
    [res, setRes] = useState<any>(null);
  useEffect(() => {
    setVal("");
    setRes(null);
  }, [id]);
  const i = prefs.lang === "bn" ? 1 : 0;
  if (!lab)
    return (
      <Page
        title={t("Virtual labs", "ভার্চুয়াল ল্যাব")}
        lead={t(
          "Take readings, work it out, check your result. A new unknown every day.",
          "পাঠ নাও, হিসাব করো, মিলিয়ে দেখো। প্রতিদিন নতুন অজানা মান।",
        )}
      >
        <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Object.entries(LABS).map(([k, l]) => (
            <li key={k}>
              <a href={`#/labs/${k}`} className="card flex h-full gap-4 p-5 hover:border-brand">
                <l.icon className="h-9 w-9 shrink-0 text-brand" />
                <span>
                  <span className="block font-display text-lg font-bold">{l[prefs.lang][0]}</span>
                  <span className="block">{l[prefs.lang][1]}</span>
                  <span className="text-sm text-muted">{cat.subject(l.subject)}</span>
                </span>
              </a>
            </li>
          ))}
        </ul>
      </Page>
    );
  const num = Number(val.replace(/[০-৯]/g, (c) => String("০১২৩৪৫৬৭৮৯".indexOf(c))));
  return (
    <Page title={lab[prefs.lang][0]} lead={lab[prefs.lang][1]}>
      <Note>{lab.how[i]}</Note>
      <Loading of={d}>
        {d.data && Object.keys(d.data).length > 0 && (
          <>
            <Section title={t("Experiment", "পরীক্ষা")}>
              <div className="space-y-6">
                <lab.C key={id} x={d.data} />
              </div>
            </Section>
            <Section title={t("Your result", "তোমার ফলাফল")}>
              <form
                className="flex flex-wrap items-end gap-3"
                onSubmit={(e) => {
                  e.preventDefault();
                  run("r", async () => setRes(await api(`/labs/${id}/result`, "POST", { value: num })));
                }}
              >
                <Field label={lab[prefs.lang][2]} className="w-56">
                  <input
                    inputMode="decimal"
                    value={val}
                    onChange={(e) => {
                      setVal(e.target.value);
                      setRes(null);
                    }}
                  />
                </Field>
                <Button type="submit" busy={!!busy} disabled={!val.trim() || Number.isNaN(num)}>
                  {t("Check", "মিলাও")}
                </Button>
              </form>
              <div aria-live="polite" className="mt-4">
                {res &&
                  (res.ok ? (
                    <Note tone="ok">
                      <strong>{t("Good experiment.", "চমৎকার পরীক্ষা।")}</strong>{" "}
                      {t(`Within ${res.error_pct}% of the true value.`, `আসল মানের ${n(res.error_pct, 1)}% এর মধ্যে।`)}{" "}
                      {res.xp > 0 && <strong className="text-brand">+{n(res.xp)} XP</strong>}
                    </Note>
                  ) : (
                    <Note tone="warn">
                      {res.error_pct === null
                        ? t("Far off. Check the formula and the units.", "অনেক দূরে। সূত্র ও একক দেখো।")
                        : t(
                            `${res.error_pct}% off. Take more careful readings and average them.`,
                            `${n(res.error_pct, 1)}% ভুল। আরও যত্ন করে পাঠ নিয়ে গড় করো।`,
                          )}
                    </Note>
                  ))}
              </div>
            </Section>
          </>
        )}
      </Loading>
    </Page>
  );
}
