"""Original questions written for v2. Nothing is copied from board or Cambridge papers."""

O, S, H = "olevel", "ssc", "hsc"
T = {  # topic: (subject, English, Bangla)
    "motion": ("physics", "Motion", "গতি"), "forces": ("physics", "Forces", "বল"), "energy": ("physics", "Energy", "শক্তি"), "electricity": ("physics", "Electricity", "তড়িৎ"),
    "waves": ("physics", "Waves and light", "তরঙ্গ ও আলো"), "mole": ("chemistry", "Moles", "মোল"), "acids": ("chemistry", "Acids and bases", "অম্ল ও ক্ষার"), "bonding": ("chemistry", "Atoms and bonding", "পরমাণু ও বন্ধন"),
    "rates": ("chemistry", "Rates and equilibrium", "হার ও সাম্যাবস্থা"), "algebra": ("maths", "Algebra", "বীজগণিত"), "calculus": ("maths", "Calculus", "ক্যালকুলাস"), "trigonometry": ("maths", "Trigonometry", "ত্রিকোণমিতি"), "series": ("maths", "Series and logs", "ধারা ও লগ"),
}


def m(id, levels, topic, diff, answer, options, en, bn, options_bn=None):
    """en / bn = (stem, why, trap). Options stay shared when they are numbers or symbols."""
    k = ("stem", "why", "trap")
    return dict(id=id, levels=levels, subject=T[topic][0], topic=topic, kind="mcq", difficulty=diff, answer=answer, marks=1,
                en={**dict(zip(k, en)), "options": options}, bn={**dict(zip(k, bn)), "options": options_bn or options})


def w(id, levels, topic, diff, rubric, en, bn):
    """en / bn = (stem, model answer, trap)."""
    k = ("stem", "model", "trap")
    return dict(id=id, levels=levels, subject=T[topic][0], topic=topic, kind="written", difficulty=diff, answer=None, rubric=rubric,
                marks=sum(p["marks"] for p in rubric), en=dict(zip(k, en)), bn=dict(zip(k, bn)))


def p(id, en, bn, any=None, value=None, marks=1):
    out = {"id": id, "marks": marks, "en": en, "bn": bn}
    if any:
        out["any"] = any
    if value:
        out["value"] = value
    return out


MCQ = [
    m("ph-m1", [O, S, H], "motion", 1, 2, ["1.5 m/s²", "2.0 m/s²", "2.5 m/s²", "10 m/s²"],
      ("A rickshaw speeds up steadily from 2 m/s to 12 m/s in 4 s. What is its acceleration?", "a = (v − u) ÷ t = (12 − 2) ÷ 4 = 2.5 m/s².", "Using 12 ÷ 4 = 3 forgets that it was already moving at 2 m/s."),
      ("একটি রিকশা ৪ সেকেন্ডে সমহারে 2 m/s থেকে 12 m/s হলো। ত্বরণ কত?", "a = (v − u) ÷ t = (12 − 2) ÷ 4 = 2.5 m/s²।", "12 ÷ 4 = 3 করলে শুরুর 2 m/s বাদ পড়ে।")),
    m("ph-m2", [O, S, H], "motion", 2, 1, ["20 m", "45 m", "60 m", "90 m"],
      ("A stone falls from rest for 3 s. How far does it fall? Take g = 10 m/s² and ignore air resistance.", "s = ½gt² = ½ × 10 × 3² = 45 m.", "30 m/s is its final speed; 30 × 3 = 90 m wrongly uses that speed for the whole fall."),
      ("একটি পাথর স্থির অবস্থা থেকে ৩ সেকেন্ড পড়ল। কত দূর পড়ল? g = 10 m/s², বাতাসের বাধা নেই।", "s = ½gt² = ½ × 10 × 3² = 45 m।", "30 m/s শেষ বেগ; 30 × 3 = 90 m করলে পুরো সময় শেষ বেগ ধরা হয়।")),
    m("ph-m3", [O, S], "motion", 1, 0, ["the distance travelled", "the acceleration", "the average speed", "the force"],
      ("What does the area under a speed-time graph show?", "Speed × time = distance, and the area is that product.", "The gradient, not the area, gives acceleration."),
      ("দ্রুতি-সময় লেখের নিচের ক্ষেত্রফল কী বোঝায়?", "দ্রুতি × সময় = দূরত্ব, ক্ষেত্রফল সেই গুণফল।", "ত্বরণ পাওয়া যায় ঢাল থেকে, ক্ষেত্রফল থেকে নয়।"), ["অতিক্রান্ত দূরত্ব", "ত্বরণ", "গড় দ্রুতি", "বল"]),
    m("ph-f1", [O, S, H], "forces", 1, 3, ["0.33 m/s²", "2 m/s²", "2.5 m/s²", "3 m/s²"],
      ("A 4 kg box is pushed with 20 N while friction is 8 N. What is its acceleration?", "Resultant = 20 − 8 = 12 N, so a = 12 ÷ 4 = 3 m/s².", "20 ÷ 4 = 5 leaves friction out."),
      ("4 kg ভরের বাক্সে 20 N বল দেওয়া হলো, ঘর্ষণ 8 N। ত্বরণ কত?", "লব্ধি = 20 − 8 = 12 N, তাই a = 12 ÷ 4 = 3 m/s²।", "20 ÷ 4 = 5 করলে ঘর্ষণ বাদ পড়ে।")),
    m("ph-f2", [O, S, H], "forces", 2, 1, ["Its weight becomes zero", "Air resistance equals its weight", "Its acceleration is greatest", "Air resistance is zero"],
      ("A skydiver falls at terminal velocity. Which statement is true?", "Balanced forces give zero resultant, so the velocity stays constant.", "Weight never disappears; it is balanced."),
      ("একজন স্কাইডাইভার প্রান্তিক বেগে পড়ছেন। কোনটি সত্য?", "বলগুলো সমান ও বিপরীত, লব্ধি শূন্য, তাই বেগ অপরিবর্তিত।", "ওজন হারিয়ে যায় না, শুধু সমতা পায়।"), ["ওজন শূন্য হয়", "বাতাসের বাধা ওজনের সমান", "ত্বরণ সর্বোচ্চ", "বাতাসের বাধা শূন্য"]),
    m("ph-e1", [O, S, H], "energy", 1, 2, ["15 J", "30 J", "90 J", "180 J"],
      ("What is the kinetic energy of a 5 kg ball moving at 6 m/s?", "KE = ½mv² = ½ × 5 × 36 = 90 J.", "Square the speed, not the whole product. 180 J forgets the half."),
      ("5 kg ভরের একটি বল 6 m/s বেগে চলছে। গতিশক্তি কত?", "KE = ½mv² = ½ × 5 × 36 = 90 J।", "শুধু বেগের বর্গ হবে। ½ ভুললে 180 J আসে।")),
    m("ph-e2", [O, S, H], "energy", 2, 1, ["50%", "60%", "75%", "167%"],
      ("A pump uses 5000 J to give water 3000 J of potential energy. What is its efficiency?", "Efficiency = 3000 ÷ 5000 = 0.60 = 60%.", "Efficiency can never be above 100%; if you get 167% the division is upside down."),
      ("একটি পাম্প 5000 J খরচ করে পানিকে 3000 J বিভবশক্তি দেয়। কর্মদক্ষতা কত?", "কর্মদক্ষতা = 3000 ÷ 5000 = 60%।", "১০০%-এর বেশি হতে পারে না; 167% এলে ভাগ উল্টো হয়েছে।")),
    m("ph-c1", [O, S, H], "electricity", 2, 0, ["4 Ω", "9 Ω", "18 Ω", "0.25 Ω"],
      ("A 6 Ω and a 12 Ω resistor are joined in parallel. What is the combined resistance?", "1/R = 1/6 + 1/12 = 3/12, so R = 4 Ω.", "0.25 is 1/R. Turn it over at the end."),
      ("6 Ω ও 12 Ω রোধ সমান্তরালে যুক্ত। তুল্য রোধ কত?", "1/R = 1/6 + 1/12 = 3/12, তাই R = 4 Ω।", "0.25 হলো 1/R। শেষে উল্টে নিতে হবে।")),
    m("ph-c2", [O, S, H], "electricity", 1, 3, ["0.5 A", "1.0 A", "1.5 A", "2.0 A"],
      ("A 2 Ω and a 4 Ω resistor are in series with a 12 V battery. What current flows?", "R = 2 + 4 = 6 Ω, I = 12 ÷ 6 = 2.0 A.", "In series the current is the same everywhere; do not divide by each resistor separately."),
      ("2 Ω ও 4 Ω রোধ শ্রেণিতে 12 V ব্যাটারির সঙ্গে যুক্ত। তড়িৎপ্রবাহ কত?", "R = 2 + 4 = 6 Ω, I = 12 ÷ 6 = 2.0 A।", "শ্রেণিতে সবখানে তড়িৎ সমান; আলাদা করে ভাগ কোরো না।")),
    m("ph-w1", [O, S, H], "waves", 1, 2, ["0.15 m", "1.5 m", "0.75 m", "750 m"],
      ("A sound wave has frequency 440 Hz and speed 330 m/s. What is its wavelength?", "λ = v ÷ f = 330 ÷ 440 = 0.75 m.", "Dividing the other way gives 1.33, which has the wrong unit."),
      ("একটি শব্দ তরঙ্গের কম্পাঙ্ক 440 Hz, বেগ 330 m/s। তরঙ্গদৈর্ঘ্য কত?", "λ = v ÷ f = 330 ÷ 440 = 0.75 m।", "উল্টো ভাগ করলে 1.33 আসে, যার একক ভুল।")),
    m("ph-w2", [O, S, H], "waves", 2, 1, ["7.5 cm", "15 cm", "20 cm", "45 cm"],
      ("An object is 30 cm from a converging lens of focal length 10 cm. How far from the lens is the image?", "1/v = 1/10 − 1/30 = 2/30, so v = 15 cm.", "Subtract the fractions, not the distances: 30 − 10 = 20 is wrong."),
      ("10 cm ফোকাস দূরত্বের উত্তল লেন্স থেকে 30 cm দূরে বস্তু। প্রতিবিম্ব কত দূরে?", "1/v = 1/10 − 1/30 = 2/30, তাই v = 15 cm।", "ভগ্নাংশ বিয়োগ করো, দূরত্ব নয়: 30 − 10 = 20 ভুল।")),
    m("ch-m1", [O, S, H], "mole", 1, 1, ["0.25", "0.50", "2.0", "880"],
      ("How many moles are in 22 g of carbon dioxide? (C = 12, O = 16)", "Mr = 12 + 2 × 16 = 44, moles = 22 ÷ 44 = 0.50.", "Count both oxygen atoms."),
      ("22 g কার্বন ডাইঅক্সাইডে কত মোল আছে? (C = 12, O = 16)", "Mr = 12 + 2 × 16 = 44, মোল = 22 ÷ 44 = 0.50।", "দুটি অক্সিজেন পরমাণুই ধরতে হবে।")),
    m("ch-m2", [O, S, H], "mole", 2, 0, ["0.005 mol", "0.05 mol", "5 mol", "0.4 mol"],
      ("How many moles of solute are in 25 cm³ of a 0.20 mol/dm³ solution?", "0.20 × 25/1000 = 0.005 mol.", "Change cm³ to dm³ first by dividing by 1000."),
      ("0.20 mol/dm³ দ্রবণের 25 cm³-এ কত মোল দ্রব আছে?", "0.20 × 25/1000 = 0.005 mol।", "আগে ১০০০ দিয়ে ভাগ করে cm³ কে dm³ করো।")),
    m("ch-a1", [O, S, H], "acids", 1, 3, ["pink in acid", "yellow in alkali", "blue in acid", "colourless in acid"],
      ("What colour is phenolphthalein?", "It is pink in alkali and colourless in acid.", "Do not mix it up with litmus or methyl orange."),
      ("ফেনলফথ্যালিনের রং কেমন?", "ক্ষারে গোলাপি, অম্লে বর্ণহীন।", "লিটমাস বা মিথাইল অরেঞ্জের সঙ্গে গুলিয়ে ফেলো না।"), ["অম্লে গোলাপি", "ক্ষারে হলুদ", "অম্লে নীল", "অম্লে বর্ণহীন"]),
    m("ch-a2", [O, H], "acids", 3, 2, ["10 cm³", "20 cm³", "40 cm³", "80 cm³"],
      ("What volume of 0.05 mol/dm³ HCl neutralises 10 cm³ of 0.10 mol/dm³ Na₂CO₃ completely? Na₂CO₃ + 2HCl → 2NaCl + H₂O + CO₂", "Moles Na₂CO₃ = 0.001. HCl needed = 0.002 mol. Volume = 0.002 ÷ 0.05 = 0.040 dm³ = 40 cm³.", "20 cm³ comes from missing the 1 : 2 ratio."),
      ("10 cm³ 0.10 mol/dm³ Na₂CO₃ সম্পূর্ণ প্রশমনে 0.05 mol/dm³ HCl কত লাগবে? Na₂CO₃ + 2HCl → 2NaCl + H₂O + CO₂", "Na₂CO₃ = 0.001 মোল, HCl লাগবে 0.002 মোল। আয়তন = 0.002 ÷ 0.05 = 0.040 dm³ = 40 cm³।", "১ : ২ অনুপাত ভুললে 20 cm³ আসে।")),
    m("ch-b1", [O, S, H], "bonding", 1, 0, ["neutrons", "protons", "electrons", "electron shells"],
      ("Isotopes of an element have different numbers of", "Same protons and electrons, different neutrons.", "Change the protons and it becomes a different element."),
      ("একই মৌলের আইসোটোপে কোনটির সংখ্যা ভিন্ন?", "প্রোটন ও ইলেকট্রন সমান, নিউট্রন ভিন্ন।", "প্রোটন বদলালে মৌলটাই বদলে যায়।"), ["নিউট্রন", "প্রোটন", "ইলেকট্রন", "ইলেকট্রন স্তর"]),
    m("ch-b2", [O, S, H], "bonding", 2, 2, ["its electrons are free", "its atoms move", "its ions are free to move", "it becomes a metal"],
      ("Molten sodium chloride conducts electricity because", "Melting breaks up the lattice, so the ions can carry charge.", "The charge carriers are ions, not free electrons."),
      ("গলিত সোডিয়াম ক্লোরাইড তড়িৎ পরিবহন করে, কারণ", "গললে ল্যাটিস ভেঙে যায়, তাই আয়ন আধান বহন করতে পারে।", "আধান বহন করে আয়ন, মুক্ত ইলেকট্রন নয়।"), ["ইলেকট্রন মুক্ত থাকে", "পরমাণু চলে", "আয়ন চলাচল করতে পারে", "এটি ধাতু হয়ে যায়"]),
    m("ch-r1", [O, S, H], "rates", 2, 3, ["raises the temperature", "gives particles more energy", "increases the yield at equilibrium", "lowers the activation energy"],
      ("How does a catalyst speed up a reaction?", "It offers another route with a lower activation energy, so more collisions succeed.", "It does not give energy to the particles, nor change the yield."),
      ("প্রভাবক কীভাবে বিক্রিয়ার গতি বাড়ায়?", "কম সক্রিয়ণ শক্তির অন্য পথ দেয়, তাই বেশি সংঘর্ষ সফল হয়।", "এটি কণাকে শক্তি দেয় না, উৎপাদের পরিমাণও বদলায় না।"), ["তাপমাত্রা বাড়ায়", "কণাকে বেশি শক্তি দেয়", "সাম্যাবস্থায় উৎপাদ বাড়ায়", "সক্রিয়ণ শক্তি কমায়"]),
    m("ch-r2", [O, H], "rates", 3, 1, ["It moves left", "It moves right", "It does not move", "The reaction stops"],
      ("N₂(g) + 3H₂(g) ⇌ 2NH₃(g). What happens to the equilibrium when the pressure is raised?", "Four moles of gas on the left, two on the right: higher pressure favours fewer moles.", "Count gas moles only."),
      ("N₂(g) + 3H₂(g) ⇌ 2NH₃(g)। চাপ বাড়ালে সাম্যাবস্থার কী হয়?", "বামে ৪ মোল, ডানে ২ মোল গ্যাস: বেশি চাপে কম মোলের দিকে সরে।", "শুধু গ্যাসীয় মোল গুনবে।"), ["বাম দিকে সরে", "ডান দিকে সরে", "সরে না", "বিক্রিয়া থেমে যায়"]),
    m("ma-a1", [O, S, H], "algebra", 1, 1, ["x = 2, 5", "x = −2, 5", "x = 2, −5", "x = −2, −5"],
      ("Solve x² − 3x − 10 = 0.", "(x − 5)(x + 2) = 0, so x = 5 or x = −2.", "The roots have the opposite signs to the numbers in the brackets."),
      ("সমাধান করো: x² − 3x − 10 = 0", "(x − 5)(x + 2) = 0, তাই x = 5 বা −2।", "বন্ধনীর সংখ্যার বিপরীত চিহ্নে মূল হয়।")),
    m("ma-a2", [O, H], "algebra", 3, 0, ["k ≤ −6 or k ≥ 6", "−6 ≤ k ≤ 6", "k ≥ 6 only", "k ≤ 36"],
      ("For which values of k does x² + kx + 9 = 0 have real roots?", "Need k² − 4 × 1 × 9 ≥ 0, so k² ≥ 36: k ≤ −6 or k ≥ 6.", "k² ≥ 36 has two parts. Do not lose the negative one."),
      ("k-এর কোন মানে x² + kx + 9 = 0 সমীকরণের মূল বাস্তব?", "k² − 36 ≥ 0, তাই k ≤ −6 বা k ≥ 6।", "k² ≥ 36-এর দুটি অংশ। ঋণাত্মকটি বাদ দিও না।"), ["k ≤ −6 বা k ≥ 6", "−6 ≤ k ≤ 6", "শুধু k ≥ 6", "k ≤ 36"]),
    m("ma-c1", [O, H], "calculus", 1, 2, ["3x² − 4", "x³ − 4", "6x² − 4", "6x² − 4x"],
      ("If y = 2x³ − 4x + 7, what is dy/dx?", "2 × 3x² − 4 + 0 = 6x² − 4.", "A constant differentiates to zero, and 4x gives 4."),
      ("y = 2x³ − 4x + 7 হলে dy/dx কত?", "2 × 3x² − 4 + 0 = 6x² − 4।", "ধ্রুবকের অন্তরজ শূন্য, 4x-এর 4।")),
    m("ma-c2", [O, H], "calculus", 2, 3, ["(0, 5)", "(4, 5)", "(2, 5)", "(2, 1)"],
      ("Find the minimum point of y = x² − 4x + 5.", "dy/dx = 2x − 4 = 0 gives x = 2, then y = 4 − 8 + 5 = 1.", "Put x back into y, not into dy/dx."),
      ("y = x² − 4x + 5-এর লঘুমান বিন্দু কোনটি?", "dy/dx = 2x − 4 = 0, x = 2, তখন y = 1।", "x-এর মান y-তে বসাও, dy/dx-এ নয়।")),
    m("ma-t1", [O, S, H], "trigonometry", 1, 1, ["5 cm", "13 cm", "17 cm", "169 cm"],
      ("A right-angled triangle has shorter sides 5 cm and 12 cm. How long is the hypotenuse?", "√(25 + 144) = √169 = 13 cm.", "Take the square root at the end."),
      ("সমকোণী ত্রিভুজের ছোট দুই বাহু 5 cm ও 12 cm। অতিভুজ কত?", "√(25 + 144) = √169 = 13 cm।", "শেষে বর্গমূল নিতে ভুলো না।")),
    m("ma-t2", [O, S, H], "trigonometry", 2, 0, ["20 cm²", "34.6 cm²", "40 cm²", "80 cm²"],
      ("Two sides of a triangle are 8 cm and 10 cm, with 30° between them. What is its area?", "½ × 8 × 10 × sin 30° = 40 × 0.5 = 20 cm².", "34.6 comes from using cos 30°."),
      ("ত্রিভুজের দুই বাহু 8 cm ও 10 cm, মাঝের কোণ 30°। ক্ষেত্রফল কত?", "½ × 8 × 10 × sin 30° = 20 cm²।", "cos 30° ব্যবহার করলে 34.6 আসে।")),
    m("ma-s1", [O, S, H], "series", 2, 2, ["57", "300", "610", "1220"],
      ("Find the sum of the first 20 terms of 2, 5, 8, 11, ...", "S = 20/2 × (2 × 2 + 19 × 3) = 10 × 61 = 610.", "Use n − 1 = 19, not 20."),
      ("2, 5, 8, 11, ... ধারার প্রথম ২০ পদের যোগফল কত?", "S = 20/2 × (2 × 2 + 19 × 3) = 610।", "n − 1 = 19 হবে, 20 নয়।")),
    m("ma-s2", [O, H], "series", 2, 1, ["12", "16", "24", "It has no sum"],
      ("What is the sum to infinity of 8 + 4 + 2 + 1 + ...?", "a ÷ (1 − r) = 8 ÷ (1 − 0.5) = 16.", "It adds up to a limit because |r| < 1."),
      ("8 + 4 + 2 + 1 + ... অসীম ধারার যোগফল কত?", "a ÷ (1 − r) = 8 ÷ 0.5 = 16।", "|r| < 1 বলে যোগফল সসীম।"), ["12", "16", "24", "যোগফল নেই"]),
]

WRITTEN = [
    w("wr-e1", [O, S, H], "energy", 2, [
        p("M1", "Uses PE = mgh", "PE = mgh ব্যবহার", any=[["mgh", "m*g*h", "10*9.8*50", "10*50*9.8", "mass * g * height"]]),
        p("A1", "4900 J, with the unit", "4900 J, এককসহ", value={"n": 4900, "tol": .021, "unit": ["J", "joule", "জুল", "kJ"]}),
        p("B1", "States that total energy is conserved", "মোট শক্তি অপরিবর্তিত বলা", any=[["conserv", "total energy is constant", "total energy", "energy is constant", "শক্তির সংরক্ষণ", "সংরক্ষণ", "মোট শক্তি", "pe + ke", "ke + pe"]]),
        p("A2", "Height is 25 m", "উচ্চতা 25 m", value={"n": 25, "tol": .001, "unit": ["m", "metre", "meter", "মি"]})],
      ("A 10 kg body is raised 50 m. (a) Calculate its potential energy. (b) It is then dropped. At what height are its kinetic and potential energies equal? Explain. Take g = 9.8 m/s².",
       "(a) PE = mgh = 10 × 9.8 × 50 = 4900 J. (b) Total energy is conserved, so KE + PE = 4900 J. When KE = PE, PE is half the total, so the height is half: 25 m.", "Say why. A bare 25 m loses the explanation mark."),
      ("10 kg ভরের বস্তুকে 50 m ওপরে তোলা হলো। (ক) বিভবশক্তি কত? (খ) ছেড়ে দিলে কত উচ্চতায় গতিশক্তি ও বিভবশক্তি সমান হবে? ব্যাখ্যা করো। g = 9.8 m/s²।",
       "(ক) PE = mgh = 10 × 9.8 × 50 = 4900 J। (খ) মোট শক্তি অপরিবর্তিত: KE + PE = 4900 J। KE = PE হলে PE মোটের অর্ধেক, তাই উচ্চতাও অর্ধেক: 25 m।", "কারণ লেখো। শুধু 25 m লিখলে ব্যাখ্যার নম্বর যাবে।")),
    w("wr-c1", [O, S, H], "electricity", 2, [
        p("M1", "Uses 1/R = 1/R1 + 1/R2 for the parallel pair", "সমান্তরাল অংশে 1/R = 1/R1 + 1/R2", any=[["1/r", "1/3 + 1/6", "1/6 + 1/3", "3*6", "6*3", "product over sum"]]),
        p("A1", "Parallel pair is 2 Ω", "সমান্তরাল অংশ 2 Ω", value={"n": 2, "tol": .001, "unit": ["ohm", "Ω", "ω", "ওহম"]}),
        p("A2", "Total resistance is 6 Ω", "মোট রোধ 6 Ω", any=[["total", "series", "2 + 4", "4 + 2", "2+4", "4+2", "মোট"]], value={"n": 6, "tol": .001, "unit": ["ohm", "Ω", "ω", "ওহম"]}),
        p("A3", "Battery current is 2 A", "ব্যাটারির তড়িৎ 2 A", value={"n": 2, "tol": .001, "unit": ["A", "amp", "অ্যাম্পিয়ার"]})],
      ("A 3 Ω and a 6 Ω resistor are in parallel. The pair is in series with a 4 Ω resistor and a 12 V battery. Find the total resistance and the current from the battery. Show your working.",
       "1/R = 1/3 + 1/6 = 1/2, so the pair is 2 Ω. Total = 2 + 4 = 6 Ω. I = V/R = 12/6 = 2 A.", "The 6 Ω in the question is not the answer: show the total as a result."),
      ("3 Ω ও 6 Ω রোধ সমান্তরালে, তার সঙ্গে শ্রেণিতে 4 Ω রোধ ও 12 V ব্যাটারি। মোট রোধ ও ব্যাটারির তড়িৎপ্রবাহ বের করো। হিসাব দেখাও।",
       "1/R = 1/3 + 1/6 = 1/2, তাই অংশটি 2 Ω। মোট = 2 + 4 = 6 Ω। I = 12/6 = 2 A।", "হিসাবের প্রতিটি ধাপ ও একক লেখো।")),
    w("wr-f1", [O, S, H], "forces", 2, [
        p("B1", "At first, weight is greater than air resistance", "শুরুতে ওজন বাতাসের বাধার চেয়ে বেশি", any=[["weight", "gravity", "ওজন", "অভিকর্ষ"], ["greater", "more than", "larger", "bigger", "accelerat", "বেশি", "ত্বরণ"]]),
        p("B2", "Air resistance grows with speed", "দ্রুতি বাড়লে বাতাসের বাধা বাড়ে", any=[["air resistance", "drag", "বাতাসের বাধা", "বায়ুর বাধা"], ["increase", "grow", "rises", "gets bigger", "বাড়ে", "বাড়তে"]]),
        p("B3", "Forces become equal, resultant is zero", "বল সমান হয়, লব্ধি শূন্য", any=[["equal", "balance", "resultant force is zero", "zero resultant", "no resultant", "সমান", "লব্ধি শূন্য", "লব্ধি বল শূন্য"]]),
        p("B4", "So speed stays constant", "তাই দ্রুতি অপরিবর্তিত", any=[["constant", "terminal", "no acceleration", "zero acceleration", "acceleration is zero", "সমবেগ", "প্রান্তিক", "অপরিবর্তিত", "ত্বরণ শূন্য"]])],
      ("Explain why a parachutist who jumps from a plane reaches a steady speed before opening the parachute.",
       "At first weight is greater than air resistance, so she accelerates. As speed increases, air resistance increases. When it equals her weight, the resultant force is zero, so there is no acceleration and she falls at constant (terminal) velocity.", "Name the forces and compare them at each stage."),
      ("বিমান থেকে লাফ দেওয়া প্যারাশুটার ছাতা খোলার আগে কেন স্থির দ্রুতিতে পৌঁছান, ব্যাখ্যা করো।",
       "শুরুতে ওজন বাতাসের বাধার চেয়ে বেশি, তাই ত্বরণ হয়। দ্রুতি বাড়লে বাতাসের বাধা বাড়ে। ওজনের সমান হলে লব্ধি বল শূন্য, ত্বরণ শূন্য, তাই প্রান্তিক সমবেগে পড়েন।", "প্রতিটি ধাপে বলের নাম ও তুলনা লেখো।")),
    w("wr-a1", [O, H], "acids", 3, [
        p("M1", "Moles of NaOH = 0.0025", "NaOH-এর মোল = 0.0025", value={"n": .0025, "tol": .01}),
        p("M2", "Uses the 2 : 1 ratio, 0.00125 mol acid", "২ : ১ অনুপাত, অম্ল 0.00125 মোল", value={"n": .00125, "tol": .01}),
        p("A1", "0.0625 mol/dm³ (allow 0.063)", "0.0625 mol/dm³", value={"n": .0625, "tol": .012})],
      ("25.0 cm³ of 0.100 mol/dm³ NaOH is neutralised by 20.0 cm³ of sulfuric acid. 2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O. Calculate the concentration of the acid.",
       "Moles NaOH = 0.100 × 25/1000 = 0.0025. Moles H₂SO₄ = 0.0025 ÷ 2 = 0.00125. Concentration = 0.00125 ÷ 0.0200 = 0.0625 mol/dm³.", "Halve the moles: two NaOH react with one H₂SO₄."),
      ("25.0 cm³ 0.100 mol/dm³ NaOH প্রশমনে 20.0 cm³ সালফিউরিক অম্ল লাগে। 2NaOH + H₂SO₄ → Na₂SO₄ + 2H₂O। অম্লের ঘনমাত্রা বের করো।",
       "NaOH = 0.0025 মোল। H₂SO₄ = 0.00125 মোল। ঘনমাত্রা = 0.00125 ÷ 0.0200 = 0.0625 mol/dm³।", "মোল অর্ধেক করতে হবে: ২টি NaOH-এর সঙ্গে ১টি H₂SO₄।")),
    w("wr-r1", [O, S, H], "rates", 2, [
        p("B1", "Particles move faster or have more energy", "কণা দ্রুত চলে বা শক্তি বেশি", any=[["faster", "more energy", "kinetic energy", "more kinetic", "দ্রুত", "গতিশক্তি", "বেশি শক্তি"]]),
        p("B2", "They collide more often", "বেশি ঘন ঘন সংঘর্ষ", any=[["collide", "collision", "সংঘর্ষ", "ধাক্কা"], ["more often", "frequen", "more collisions", "more", "ঘন ঘন", "বেশি"]]),
        p("B3", "More collisions reach the activation energy", "বেশি সংঘর্ষ সক্রিয়ণ শক্তি পায়", any=[["activation energy", "successful", "effective", "সক্রিয়ণ শক্তি", "সফল"]])],
      ("Explain, using collision theory, why raising the temperature speeds up a reaction.",
       "Particles gain kinetic energy and move faster, so they collide more often. More of the collisions have at least the activation energy, so more are successful each second.", "The activation energy point carries its own mark."),
      ("সংঘর্ষ তত্ত্ব দিয়ে ব্যাখ্যা করো, তাপমাত্রা বাড়লে বিক্রিয়ার হার কেন বাড়ে।",
       "কণার গতিশক্তি বাড়ে, দ্রুত চলে, তাই ঘন ঘন সংঘর্ষ হয়। বেশি সংঘর্ষ সক্রিয়ণ শক্তি পায়, তাই সফল সংঘর্ষ বাড়ে।", "সক্রিয়ণ শক্তির কথা আলাদা নম্বর পায়।")),
    w("wr-m1", [O, H], "calculus", 3, [
        p("M1", "Differentiates: 3x² − 6x − 9", "অন্তরীকরণ: 3x² − 6x − 9", any=[["3x^2 - 6x - 9", "3x2 - 6x - 9", "3x^2-6x-9", "3x2-6x-9"]]),
        p("M2", "Sets it equal to zero", "শূন্যের সমান বসানো", any=[["= 0", "=0", "equal to zero", "শূন্য"]]),
        p("A1", "x = 3 and x = −1", "x = 3 ও x = −1", any=[["x = 3", "x=3"], ["x = -1", "x=-1", "or -1", "and -1", ", -1"]]),
        p("A2", "Uses the second derivative or a sign test to say which is which", "দ্বিতীয় অন্তরজ বা চিহ্ন দিয়ে সিদ্ধান্ত", any=[["6x - 6", "6x-6", "second derivative", "d2y", "d^2y", "sign", "দ্বিতীয় অন্তরজ"], ["max", "min", "গুরুমান", "লঘুমান"]])],
      ("Find the x-values of the stationary points of y = x³ − 3x² − 9x + 4 and say which is a maximum and which is a minimum.",
       "dy/dx = 3x² − 6x − 9 = 0, so x² − 2x − 3 = 0, (x − 3)(x + 1) = 0, x = 3 or x = −1. d²y/dx² = 6x − 6: at x = 3 it is 12, a minimum; at x = −1 it is −12, a maximum.", "Show the test, not just the words maximum and minimum."),
      ("y = x³ − 3x² − 9x + 4-এর স্থির বিন্দুর x-এর মান বের করো এবং কোনটি গুরুমান, কোনটি লঘুমান বলো।",
       "dy/dx = 3x² − 6x − 9 = 0, x = 3 বা x = −1। d²y/dx² = 6x − 6: x = 3-এ 12, লঘুমান; x = −1-এ −12, গুরুমান।", "শুধু নাম নয়, পরীক্ষাটাও দেখাও।")),
]
