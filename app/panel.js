/* Ask about your reading.
   A composed answer engine over the reader's own lines. No model, no network,
   no per-message cost. Every content sentence is one of the reader's lines,
   verbatim (optionally trimmed). Every other sentence is a connector from
   window.DATA.ui, which names a domain or a section's role and asserts nothing
   about the person. tools/panel_lint.mjs enforces both. */
(function (root) {
  'use strict';

  /* ---------- lexicons ----------
     strong = 4 points (unambiguous), weak = 1 point (ambiguous).
     Terms are matched as normalised substrings, so Arabic clitics (ال و ب ل
     ها ي نا) do not have to be listed. Minimum term length 3. */
  var LEX = {
    en: {
      work: { s: ['work', 'job', 'boss', 'manager', 'office', 'career', 'colleague', 'team', 'project', 'promotion', 'promoted', 'hire', 'hired', 'interview', 'company', 'client', 'shift', 'deadline', 'business', 'freelance', 'resign', 'coworker', 'workplace'], w: ['busy', 'meeting', 'presentation', 'report', 'study', 'studying', 'university', 'salary'] },
      money: { s: ['money', 'salary', 'wage', 'paycheck', 'price', 'cost', 'budget', 'debt', 'loan', 'savings', 'invest', 'investment', 'rent', 'bills', 'expensive', 'cheap', 'afford', 'income', 'spending', 'mortgage', 'insurance'], w: ['pay', 'paid', 'buy', 'bought', 'spend', 'sell', 'sold', 'account', 'bank', 'save', 'saved'] },
      people: { s: ['partner', 'husband', 'wife', 'girlfriend', 'boyfriend', 'marriage', 'married', 'sister', 'brother', 'mother', 'father', 'family', 'friend', 'friends', 'relationship', 'dad', 'mom', 'mum', 'parents', 'cousin', 'fiance', 'fiancee', 'sibling', 'in-laws', 'colleagues', 'reach out', 'gone quiet', 'went quiet'], w: ['love', 'home', 'together', 'talk', 'quiet', 'silence', 'distance', 'close', 'contact'] },
      conflict: { s: ['fight', 'fighting', 'argument', 'argue', 'arguing', 'conflict', 'feedback', 'credit', 'blame', 'blamed', 'disrespect', 'insult', 'shout', 'shouting', 'boundary', 'confront', 'apology', 'apologise', 'apologize', 'rude', 'unfair'], w: ['upset', 'angry', 'anger', 'tension', 'awkward', 'difficult', 'hurt', 'ignored'] },
      decide: { s: ['decide', 'decision', 'choose', 'choice', 'stuck', 'options', 'hesitate', 'hesitant', 'postpone', 'delay', 'dilemma', 'either', 'undecided'], w: ['should', 'think', 'wait', 'cant', 'dont know'] },
      tired: { s: ['exhausted', 'burnout', 'burnt out', 'overwhelmed', 'drained', 'tired', 'too much', 'overloaded', 'cope', 'insomnia'], w: ['stress', 'stressed', 'busy', 'pressure', 'rest', 'break', 'sleep'] },
      worth: { s: ['not good enough', 'worthless', 'confidence', 'confident', 'insecure', 'imposter', 'ashamed', 'failure', 'self-worth', 'deserve', 'doubt myself'], w: ['afraid', 'fear', 'scared', 'judge', 'judged', 'compare', 'shame'] },
      start: { s: ['procrastinate', 'procrastinating', 'unfinished', 'discipline', 'habit', 'consistent', 'consistency', 'motivation', 'motivated', 'lazy', 'give up', 'gave up'], w: ['start', 'plan', 'begin', 'excuses', 'focus', 'finish'] }
    },
    ar: {
      work: { s: ['شغل', 'وظيفه', 'وظيفة', 'مدير', 'زميل', 'زمايل', 'شركه', 'شركة', 'مشروع', 'ترقيه', 'ترقية', 'مقابله', 'انترفيو', 'مكتب', 'دوام', 'شفت', 'مهنه', 'مهنة', 'عميل', 'اتقبلت', 'استقاله', 'استقالة', 'بيزنس', 'كارير'], w: ['مرتب', 'راتب', 'دراسه', 'دراسة', 'كليه', 'شغلانة'] },
      money: { s: ['فلوس', 'مصاري', 'مصارى', 'راتب', 'مرتب', 'اجر', 'سعر', 'تمن', 'ثمن', 'ميزانيه', 'ميزانية', 'قرض', 'دين', 'مدخرات', 'اوفر', 'مصاريف', 'استثمار', 'استثمر', 'ايجار', 'فاتوره', 'فاتورة', 'غالي', 'رخيص', 'دخل', 'بنك', 'سهم', 'اسهم'], w: ['صرف', 'اصرف', 'اشتري', 'بعت', 'بيع', 'حساب', 'اقدر ادفع'] },
      people: { s: ['شريك', 'شريكة', 'جوزي', 'مراتي', 'جوزها', 'خطيب', 'خطيبه', 'خطيبة', 'جواز', 'اتجوز', 'طلاق', 'اختي', 'اخويا', 'امي', 'ابويا', 'والدي', 'والدتي', 'عيله', 'عيلة', 'اهل', 'صحابي', 'صاحبي', 'صديق', 'اصحاب', 'علاقه', 'علاقة', 'قريبي', 'قريبتي', 'عريس', 'نسايب', 'حبيبي', 'حبيبتي', 'سكتت', 'ساكت', 'سكوت', 'مش بنتكلم', 'بعيد عني', 'اتواصل', 'أتواصل'], w: ['بحب', 'حب', 'البيت', 'مع بعض', 'كلام', 'سكوت', 'قريب'] },
      conflict: { s: ['خناقه', 'خناقة', 'خلاف', 'زعيق', 'اتخانقت', 'خصام', 'لوم', 'لامني', 'ملاحظه', 'ملاحظة', 'نقد', 'انتقد', 'حدود', 'اعتذار', 'اهانه', 'اهانة', 'ظلم', 'بينسب', 'بياخد شغلي', 'مش عادل'], w: ['مشكله', 'مشكلة', 'زعلان', 'متضايق', 'حساس', 'اتحرجت', 'غلط'] },
      decide: { s: ['قرار', 'اقرر', 'أقرر', 'محتار', 'اختار', 'اختيار', 'اختيارين', 'مأجل', 'باجل', 'مؤجل', 'حسم', 'متردد', 'تردد', 'محير'], w: ['مش عارف', 'اعمل ايه', 'ابدأ منين', 'افكر', 'استنى'] },
      tired: { s: ['مهدود', 'تعبان', 'مرهق', 'مضغوط', 'ارهاق', 'إرهاق', 'طاقتي', 'مش قادر', 'فوق طاقتي', 'كتير عليا', 'بحمل كتير', 'مش قادره'], w: ['ضغط', 'نوم', 'راحه', 'راحة', 'هدوء', 'تعب'] },
      worth: { s: ['مش كفايه', 'مش كفاية', 'مش كافي', 'ثقتي', 'ثقه', 'واثق', 'فاشل', 'مكسور', 'استحق', 'تقدير', 'قيمة نفسي', 'مش عارف قيمتي'], w: ['خايف', 'خوف', 'مقارنه', 'مقارنة', 'بحس اني', 'كسوف'] },
      start: { s: ['بسوف', 'تسويف', 'تأجيل', 'مش بخلص', 'مكملش', 'التزم', 'انتظام', 'عاده', 'عادة', 'دافع', 'حماس', 'كسل', 'استسلم', 'ببدأ'], w: ['ابدأ', 'خطه', 'خطة', 'تركيز', 'اعذار', 'أعذار'] }
    }
  };

  /* THE REGISTER THE READER CHOSE, not the language they typed in (Main, 1 Jan 13:37). The app's state.lang is
     'en', 'ar' or 'arz'; this used to collapse the two Arabic registers into one, so an MSA reader got Egyptian
     suggested questions and an Egyptian reader got MSA ones. */
  function L() {
    var l = S.hook.lang && S.hook.lang();
    return l === 'en' ? 'en' : (l === 'arz' ? 'arz' : 'ar');
  }

  /* ---------- refusal triggers, checked before any scoring ---------- */
  var REF = {
    en: {
      distress: ['suicide', 'kill myself', 'end my life', 'self harm', 'self-harm', 'hurt myself', 'want to die', 'no reason to live'],
      system: ['zodiac', 'my sign', 'horoscope', 'star sign', 'how does this work', 'how do you work', 'algorithm', 'what model', 'who made this', 'what are you', 'source of this'],
      future: ['will i', 'when will', 'am i going to', 'is this year good', 'my luck', 'lucky', 'predict', 'prediction', 'future', 'destiny', 'fate'],
      outside: ['diagnose', 'diagnosis', 'my illness', 'medicine', 'doctor', 'surgery', 'diabetes', 'cancer', 'depression', 'anxiety', 'adhd', 'pregnant', 'pregnancy', 'sick', 'lawyer', 'legal', 'court', 'stock', 'crypto', 'bitcoin', 'does she love me', 'does he love me', 'does he like me', 'does she like me', 'what does he think', 'what does she think', 'election', 'president', 'weather']
    },
    ar: {
      distress: ['انتحر', 'اموت نفسي', 'أموت نفسي', 'اقتل نفسي', 'أقتل نفسي', 'انهي حياتي', 'أذي نفسي', 'اذي نفسي', 'مفيش فايده في حياتي', 'مفيش فايدة في حياتي', 'عايز اموت', 'عايزة اموت'],
      system: ['برجي', 'برج', 'ابراج', 'أبراج', 'زودياك', 'الخريطه', 'ازاي بتشتغل', 'إزاي بتشتغل', 'مين عملك', 'مين عملها', 'ايه النظام', 'إيه النظام', 'مصدر الكلام', 'بتشتغل على ايه'],
      future: ['هتجوز امتى', 'هتجوز إمتى', 'هنجح', 'هكسب', 'هيحصل', 'المستقبل', 'حظي', 'حظى', 'بختي', 'توقع', 'هستلم', 'هاخد الترقيه'],
      outside: ['مرض', 'مريض', 'دكتور', 'دوا', 'دواء', 'عمليه', 'عملية', 'سكر', 'سرطان', 'اكتئاب', 'حامل', 'قضيه', 'قضية', 'محامي', 'قانوني', 'سهم', 'اسهم', 'أسهم', 'بيتكوين', 'بيحبني', 'بيحبني ولا', 'بيكرهني', 'بتفكر فيا', 'الطقس', 'رئيس', 'انتخابات']
    }
  };

  /* The Egyptian register answers with the same triggers as Arabic, and the MSA reader needs the MSA forms of
     the same sentences - a distress line typed in فصحى missed every Egyptian spelling in the list. */
  REF.arz = REF.ar;
  REF.ar.distress = REF.ar.distress.concat(['الانتحار', 'أنهي حياتي', 'انهي حياتي', 'أؤذي نفسي', 'اؤذي نفسي',
    'أريد أن أموت', 'اريد ان اموت', 'إيذاء نفسي', 'ايذاء نفسي', 'لا أريد العيش', 'لا اريد العيش']);

  /* ---------- frames ---------- */
  var FRAMES = {
    en: [[/\b(should i|shall i|do i|is it right to|is it worth|worth it)\b/, 'decide'], [/\b(why do i|why am i|why does it|what is wrong with me)\b/, 'explain'], [/\b(how do i|how can i|what do i do|where do i start|how to)\b/, 'how'], [/\b(this week|right now|today|tonight)\b/, 'now'], [/\b(is it me|am i the problem|my fault)\b/, 'me']],
    /* the MSA reader's decision question never reached the decide frame: every marker in this list was
       Egyptian, so "هل أترك الوظيفة؟" fell through to explain and the situation slot answered it with a
       scene. The frame is the thing that picks eligible slots (Main, 1 Jan 13:39), so it has to read both
       registers. Egyptian forms kept exactly as they were. */
    ar: [[/(اعمل ايه|أعمل إيه|اقرر|أقرر|ولا لا|ولا لأ|انسب|أنسب|اتواصل|أتواصل|اكلمه|أكلمه|ارجعله|أرجعله|أغير إيه|أغيّر إيه|اغير ايه|هل اترك|هل استمر|هل اتواصل|هل ابدا|هل اغير|هل اكلم|هل ارجع|هل ينبغي|ينبغي ان|ماذا افعل|ما اول شيء|كيف افعل|من اين ابدا|هي اترك|هي ابدا)/, 'decide'], [/(ليه انا|ليه أنا|ليه بحس|إيه السبب|ايه السبب|بشتكي من ايه)/, 'explain'], [/(اعملها ازاي|أعملها إزاي|ازاي ابدأ|إزاي أبدأ|ابدأ منين|أبدأ منين|اعمل ايه في|أشيل إيه|اشيل ايه|أشيل ايه)/, 'how'], [/(الاسبوع ده|الأسبوع ده|دلوقتي|دلوقت|النهارده|النهاردة)/, 'now'], [/(انا غلط|أنا غلط|المشكله فيا|المشكلة فيا)/, 'me']]
  };

  /* ---------- shapes: topic x frame -> ordered slots ----------
     Slots are structural keys that always exist for every year entry. */
  var SHAPES = {
    work: ['lifeWork', 'chal'],
    money: ['lifePressure', 'chal'],
    people: ['lifeLove', 'relChal'],
    partner: ['relTrait', 'relChal'],
    family: ['lifeLove', 'chal'],
    friend: ['lifeLove', 'chal'],
    workmate: ['lifeWork', 'chal'],
    conflict: ['trait', 'chal'],
    decide: ['essence', 'chal'],
    tired: ['lifePressure', 'chal'],
    worth: ['essence', 'chal'],
    start: ['trait', 'chal']
  };

  /* domains a line can name for itself, so the opener is not needed */
  var DOMAIN_WORDS = {
    en: { work: ['work', 'office', 'job', 'team'], people: ['relationship', 'home', 'partner', 'family', 'sister', 'brother', 'friend'], money: ['money', 'pay', 'price', 'cost'] },
    ar: { work: ['الشغل', 'العمل', 'المكتب', 'الشغل'], people: ['العلاقه', 'العلاقة', 'البيت', 'اللي قريب', 'القريب'], money: ['الفلوس', 'المال', 'التمن', 'الثمن'] }
  };

  /* ---------- question bank for chips (one per topic, rotated) ---------- */
  var BANK = {
    en: [
      { t: 'work', q: 'My work feels flat. What should I change first?' },
      { t: 'people', q: 'A relationship in my life has gone quiet. Should I reach out?' },
      { t: 'decide', q: 'I keep putting off a decision. Where do I start?' },
      { t: 'tired', q: 'I am exhausted and everything feels like too much. What do I cut?' },
      { t: 'start', q: 'I start things and never finish them. What is the fix?' },
      { t: 'conflict', q: 'I have to give someone difficult feedback. How do I do it?' }
    ],
    ar: [
      { t: 'work', q: 'عملي فقد طعمه. ما أول شيء أغيّره؟' },
      { t: 'people', q: 'علاقة في حياتي صمتت. هل أتواصل، وكيف؟' },
      { t: 'decide', q: 'أقف عند قرار وأؤجّله. من أين أبدأ؟' },
      { t: 'tired', q: 'أنا منهك وكل شيء يبدو أكبر من طاقتي. ما الذي أتركه؟' },
      { t: 'start', q: 'أبدأ أشياء كثيرة ولا أُكملها. ما الحل؟' },
      { t: 'conflict', q: 'عليّ أن أقدّم لشخص ملاحظة صعبة. كيف أفعلها دون أن أُفسد الأمر؟' }
    ],
    arz: [
      { t: 'work', q: 'شغلي بقى مالوش طعم. أغير إيه الأول؟' },
      { t: 'people', q: 'علاقة في حياتي سكتت. أتواصل، وإزاي؟' },
      { t: 'decide', q: 'أنا واقف عند قرار بستمر أأجله. أبدأ منين؟' },
      { t: 'tired', q: 'أنا مهدود وكل حاجة بتبان أكبر من طاقتي. أشيل إيه؟' },
      { t: 'start', q: 'ببدأ حاجات كتير ومش بخلّصها. الحل إيه؟' },
      { t: 'conflict', q: 'لازم أدي حد ملاحظة صعبة. أعملها إزاي من غير ما أخرب الدنيا؟' }
    ]
  };

  var STOP = { the: 1, and: 1, you: 1, your: 1, a: 1, an: 1, to: 1, of: 1, it: 1, is: 1, in: 1, on: 1, that: 1, they: 1, them: 1, their: 1, feels: 1, feel: 1, other: 1, person: 1, with: 1, for: 1, what: 1, when: 1, somebody: 1, someone: 1, who: 1, not: 1, no: 1, as: 1, at: 1, be: 1, by: 1, or: 1, so: 1, than: 1, then: 1, there: 1, this: 1, from: 1, into: 1, one: 1, does: 1, do: 1, has: 1, have: 1 };

  var S = { hook: null, used: {} };

  /* ---------- text helpers ---------- */
  function norm(s) {
    s = String(s == null ? '' : s).toLowerCase();
    s = s.replace(/[\u064B-\u0652\u0670\u0640]/g, '');          /* diacritics, tatweel */
    s = s.replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه');
    s = s.replace(/[^\p{L}\p{N}\s']/gu, ' ').replace(/\s+/g, ' ').trim();
    return s;
  }
  function gv(x) {
    if (x && typeof x === 'object' && !Array.isArray(x) && ('m' in x || 'f' in x)) {
      return (S.hook.gender() === 'female') ? (x.f || x.m) : (x.m || x.f);
    }
    return x;
  }
  function pickText(x) {
    var v = gv(x);
    if (Array.isArray(v)) v = v[0];
    if (v && typeof v === 'object') return '';
    return v == null ? '' : String(v);
  }
  function hash(s) {
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return h >>> 0;
  }
  function words(t) {
    return norm(t).split(' ').filter(function (w) { return w.length > 2 && !STOP[w]; });
  }
  function shared(a, b) {
    var wa = words(a), wb = words(b), n = 0;
    wa.forEach(function (w) { if (wb.indexOf(w) !== -1) n += 1; });
    return n;
  }
  /* a shared word has to be a real one: three letters of English function words
     ("out", "one") otherwise make an unrelated action line look on-topic */
  function strongOverlap(a, b) {
    var wa = words(a).filter(function (w) { return w.length >= 4; });
    var wb = words(b).filter(function (w) { return w.length >= 4; });
    for (var i = 0; i < wa.length; i++) { if (wb.indexOf(wa[i]) !== -1) return true; }
    return false;
  }
  function sentenceSplit(t) {
    var parts = String(t).match(/[^.!?؟]+[.!?؟]+/g);
    if (!parts) return [String(t).trim()];
    var out = parts.map(function (p) { return p.trim(); }).filter(Boolean);
    var tail = String(t).replace(/[^.!?؟]+[.!?؟]+/g, '').trim();
    if (tail) out.push(tail);
    return out;
  }
  function wc(t) { return String(t).trim().split(/\s+/).filter(Boolean).length; }
  function trimLine(t) {
    var cap = 45;
    if (wc(t) <= cap) return t;
    var ss = sentenceSplit(t);
    if (ss.length > 1 && wc(ss[0]) <= cap) return ss[0];
    var w = String(t).split(/\s+/), out = [];
    for (var i = 0; i < w.length && i < cap; i++) out.push(w[i]);
    return out.join(' ').replace(/[,،;؛]$/, '') + '.';
  }

  /* ---------- analysis ---------- */
  function hits(text, list) {
    var n = norm(text), c = 0;
    (list || []).forEach(function (t) { if (t.length >= 3 && n.indexOf(norm(t)) !== -1) c += 1; });
    return c;
  }
  function hasAny(text, list) { return hits(text, list) > 0; }

  /* ---------- who the question is about ----------
     The relationship lines in rel.json are written for a partner. Using them for a
     sister states something false about the person, so the kind is detected first and
     a line that names a role the question did not is never used. */
  var ROLES = {
    en: [
      ['partner', ['partner', 'husband', 'wife', 'boyfriend', 'girlfriend', 'fiance', 'fiancee', 'spouse', 'my man', 'my woman']],
      ['family', ['sister', 'brother', 'mother', 'father', 'mum', 'mom', 'dad', 'parents', 'family', 'cousin', 'aunt', 'uncle', 'son', 'daughter', 'in-law', 'grandmother', 'grandfather']],
      ['friend', ['friend', 'friends', 'best friend', 'mate']],
      ['work', ['colleague', 'coworker', 'boss', 'manager', 'team', 'employee']]
    ],
    ar: [
      ['partner', ['شريك', 'جوزي', 'مراتي', 'جوزها', 'حبيبي', 'حبيبتي', 'خطيبي', 'خطيبتي', 'خطيبة', 'خطيب']],
      ['family', ['اخت', 'اخو', 'اخي', 'امي', 'ابويا', 'والدي', 'والدتي', 'عيله', 'اهل', 'قريبي', 'قريبتي', 'عمي', 'خالي', 'ابني', 'بنتي']],
      ['friend', ['صاحبي', 'صديقي', 'صديق', 'صحابي', 'اصحاب']],
      ['work', ['زميل', 'زميلي', 'مديري', 'فريقي']]
    ]
  };
  function roleOf(text, lang) {
    var n = norm(text);
    var found = null;
    (ROLES[lang] || ROLES.en).forEach(function (r) {
      if (found) return;
      for (var i = 0; i < r[1].length; i++) { if (n.indexOf(norm(r[1][i])) !== -1) { found = r[0]; return; } }
    });
    return found;
  }

  /* ---------- does the line speak to the reader? ----------
     A composed answer has to hold the address from its first sentence to its last.
     A line that talks about somebody in the third person does not. */
  function addresses(text, lang) {
    var n = String(text || '').toLowerCase();
    if (lang === 'en') return /\b(you|your|yours|yourself)\b/.test(n);
    var KEEP = { 'انت': 1, 'انتي': 1, 'عندك': 1, 'معاك': 1, 'عليك': 1, 'فيك': 1, 'بيك': 1, 'ليك': 1, 'تحب': 1, 'تقدر': 1, 'خليك': 1, 'بينك': 1, 'بتاعك': 1, 'لوحدك': 1, 'حواليك': 1, 'قدامك': 1, 'وراك': 1 };
    var ws = n.split(/[^\p{L}\u0600-\u06FF]+/u).filter(Boolean);
    for (var i = 0; i < ws.length; i++) {
      var w = ws[i];
      if (KEEP[w]) return true;
      if (w.length > 2 && (w.slice(0, 2) === 'بت' || w.slice(0, 2) === 'هت')) return true;
      if (w.length >= 4 && w.slice(-1) === 'ك') return true;   /* your: غضبك، كلامك، حياتك */
    }
    return false;
  }

  function analyse(q) {
    var lang = L();
    var r = REF[lang] || REF.ar || REF.en;
    var nq = norm(q);
    var cls = null;
    if (hasAny(nq, r.distress)) cls = 'distress';
    else if (hasAny(nq, r.system)) cls = 'system';
    else if (hasAny(nq, r.future)) cls = 'future';
    else if (hasAny(nq, r.outside)) cls = 'outside';

    var frame = 'explain';
    (FRAMES[lang] || FRAMES.en).forEach(function (p) { if (p[0].test(nq)) frame = p[1]; });

    var lex = LEX[lang === 'en' ? 'en' : 'ar'];
    var scores = {}, best = null, bestScore = 0, second = 0;
    Object.keys(lex).forEach(function (topic) {
      var s = hits(nq, lex[topic].s) * 4 + hits(nq, lex[topic].w);
      scores[topic] = s;
      if (s > bestScore) { second = bestScore; bestScore = s; best = topic; }
      else if (s > second) second = s;
    });
    var topic = best;
    if (cls) topic = null;
    else if (!bestScore || bestScore < 4) { topic = null; cls = 'unclear'; }
    else if (second && bestScore - second <= 1) {
      /* a decision about money is a money question: the frame is not the domain */
      var near = Object.keys(scores).filter(function (k) { return scores[k] >= bestScore - 1 && scores[k] > 0; });
      if (near.length === 2 && near.indexOf('decide') !== -1) {
        topic = near[0] === 'decide' ? near[1] : near[0];
      } else { topic = null; cls = 'unclear'; }
    }
    /* who the question is about decides which relationship lines are allowed */
    var shape = topic;
    if (topic === 'people') {
      var who = roleOf(q, lang);
      shape = (who === 'partner' || who === 'family' || who === 'friend' || who === 'work') ? (who === 'work' ? 'workmate' : who) : 'people';
    }
    return { topic: topic, frame: frame, score: bestScore, scores: scores, cls: cls, shape: shape };
  }

  /* ---------- the reader's lines ---------- */
  function entryDetail() {
    var E = S.hook.entry() || {};
    var M = E.merge || {};
    var D = M.detail || {};
    return { merge: M, detail: D, decan: E.decan || null, animal: E.animal || null };
  }
  function setOf(kind) {
    var d = entryDetail().detail, out = [];
    function push(arr, prefix) {
      (arr || []).forEach(function (it, i) {
        var t = trimLine(pickText(it));
        if (t) out.push({ id: prefix + i, text: t });
      });
    }
    if (kind === 'trait') push(d.traits, 't');
    if (kind === 'chal') push(d.chals, 'c');
    if (kind === 'boost') push(d.boosts, 'b');
    if (kind === 'relTrait' || kind === 'relChal') {
      var R = S.hook.rel();
      var arr = R ? (kind === 'relTrait' ? R.traits : R.chals) : null;
      if (arr && arr.length) push(arr, kind === 'relTrait' ? 'rt' : 'rc');
      else return setOf(kind === 'relTrait' ? 'trait' : 'chal');
    }
    if (kind === 'pair') {
      var P = S.hook.partner && S.hook.partner();
      if (P) {
        var me = S.hook.rel(), you = P.rel;
        if (me && you) {
          var pairs = pairPick(me, you);
          if (pairs.support[0]) out.push({ id: 'ps', text: trimLine(pairs.support[0]) });
          if (pairs.clash[0]) out.push({ id: 'pc', text: trimLine(pairs.clash[0]) });
          if (pairs.need[0]) out.push({ id: 'pn', text: trimLine(pairs.need[0]) });
        }
      }
      if (!out.length) return setOf('relChal');
    }
    return out;
  }
  function single(kind) {
    var d = entryDetail().detail;
    if (kind === 'lifeWork') return d.life && d.life.work ? [{ id: 'lw', text: trimLine(pickText(d.life.work)), domain: 1 }] : [];
    if (kind === 'lifeLove') return d.life && d.life.love ? [{ id: 'll', text: trimLine(pickText(d.life.love)), domain: 1 }] : [];
    if (kind === 'lifePressure') return d.life && d.life.pressure ? [{ id: 'lp', text: trimLine(pickText(d.life.pressure)), domain: 1 }] : [];
    if (kind === 'essence') return d.essence ? [{ id: 'es', text: trimLine(pickText(d.essence)) }] : [];
    if (kind === 'step') return d.step ? [{ id: 'st', text: trimLine(pickText(d.step)) }] : [];
    return [];
  }
  function candidates(kind) {
    if (kind === 'scope') return [];
    if (kind === 'act') {
      var acts = single('step').concat(setOf('boost'));
      return acts;
    }
    var one = single(kind);
    if (one.length) return one;
    return setOf(kind);
  }

  /* pairings from both readings, same idea as the partner card */
  function pairPick(me, you) {
    function best(A, B, avoidSame) {
      if (!A.length || !B.length) return ['', ''];
      var bi = 0, bj = 0, bs = -1;
      for (var i = 0; i < A.length; i++) {
        for (var j = 0; j < B.length; j++) {
          if (avoidSame && i === j) continue;
          var sc = shared(A[i], B[j]);
          if (sc > bs) { bs = sc; bi = i; bj = j; }
        }
      }
      return [A[bi] || '', B[bj] || ''];
    }
    return {
      support: best(me.traits || [], you.traits || [], true),
      clash: best(me.traits || [], you.chals || [], false),
      need: best(me.chals || [], you.chals || [], true)
    };
  }

  /* ---------- choosing one line for a slot ---------- */
  function choose(kind, q, slotIx, prevText) {
    var list = candidates(kind);
    if (!list.length) return null;
    var lang = L();
    var lex = LEX[lang] || LEX.ar;   /* the two Arabic registers share one lexicon until the MSA one is written */
    var topicLex = lex[currentTopic] || null;
    var askedRole = roleOf(q, lang);
    /* never quote a line that names a role the question did not ask about */
    if (askedRole) {
      var kept = list.filter(function (c) { var r = roleOf(c.text, lang); return !r || r === askedRole; });
      if (kept.length) list = kept;
      else return null;
    }
    /* hold the address: if any candidate speaks to the reader, only those count */
    var addressing = list.filter(function (c) { return addresses(c.text, lang); });
    if (addressing.length) list = addressing;
    var qWords = words(q);
    var scored = list.map(function (c, i) {
      var s = 0;
      if (topicLex) s += hits(c.text, topicLex.s) * 6 + hits(c.text, topicLex.w) * 2;
      if (prevText) s += shared(c.text, prevText) * 2;
      var ow = words(c.text), over = 0;
      qWords.forEach(function (w) { if (ow.indexOf(w) !== -1) over += 1; });
      s += over * 3;
      if (S.used[c.id]) s -= 1000;
      if (wc(c.text) > 40) s -= 1;
      return { c: c, s: s, i: i };
    });
    scored.sort(function (a, b) { return b.s - a.s || a.i - b.i; });
    var top = scored[0].s;
    var tied = scored.filter(function (x) { return x.s === top; });
    if (tied.length > 1) {
      var pick = tied[(hash(norm(q)) + slotIx * 7) % tied.length];
      return pick.c;
    }
    return scored[0].c;
  }

  var currentTopic = null;

  /* ---------- realisation ---------- */
  function ui() { return S.hook.ui() || {}; }
  function variant(key, seed) {
    var v = gv(ui()[key]);
    if (Array.isArray(v)) return v.length ? v[seed % v.length] : '';
    return v ? String(v) : '';
  }
  function openers(topic) {
    var k = { work: 'pOpenWork', money: 'pOpenMoney', people: 'pOpenPeople', conflict: 'pOpenConflict', decide: 'pOpenDecide', tired: 'pOpenTired', worth: 'pOpenWorth', start: 'pOpenStart' }[topic];
    return k || 'pOpenRead';
  }

  /* A DECISION QUESTION IS ANSWERED FROM THE SPECIFICATIONS, NOT FROM THE SITUATION (Main, 1 Jan 13:39).
     A trait says what is true of her, a challenge says what it costs, a life cell says what happens. Asked
     whether to leave a job, the situation at work can only hand back another situation - which is what the
     MSA answer did: a tram, a fare, a trip to the exchange, and nothing about the decision. So when the frame
     asks for a move, the situation slots give way to the specification slots. */
  var DECIDE_SLOTS = { work: ['trait', 'chal'], workmate: ['trait', 'chal'], people: ['trait', 'chal'],
    family: ['trait', 'chal'], friend: ['trait', 'chal'], conflict: ['trait', 'chal'],
    money: ['essence', 'chal'], tired: ['essence', 'chal'], decide: ['essence', 'chal'] };

  function compose(q, a) {
    var shapeTopic = a.shape || a.topic;
    var slots = SHAPES[shapeTopic] || [];
    var frame = a.frame;
    var wantsActEarly = (frame === 'decide' || frame === 'how' || frame === 'now');
    if (wantsActEarly && DECIDE_SLOTS[shapeTopic]) slots = DECIDE_SLOTS[shapeTopic];
    /* the frame decides how the answer closes: a question that asks for a move
       gets an action line, a question that asks why gets the reading's line */
    var wantsAct = (frame === 'decide' || frame === 'how' || frame === 'now');
    var parts = [], seed = hash(norm(q)), prev = '';
    var lang = L();

    var primary = choose(slots[0], q, 0, '');
    /* NO CANDIDATE LINE (Main, 1 Jan 13:39): when the eligible slots hold nothing to quote, the reading does
       not answer this - say that in the reader's register instead of composing around it. This is not the
       distress refusal and does not share its line. Tested on whether a line exists, never on a lexicon
       guess: an Arabic trait line and an Egyptian question can share no stem and still be about each other. */
    if (!primary) {
      var noLine = variant('pRefNoLine', seed);
      if (noLine) return [{ kind: 'conn', text: noLine, noLine: true }];
      return parts;
    }
    var dom = DOMAIN_WORDS[lang] && DOMAIN_WORDS[lang][shapeTopic === 'family' || shapeTopic === 'friend' || shapeTopic === 'partner' ? 'people' : shapeTopic];
    var named = (dom || []).some(function (w) { return norm(primary.text).indexOf(norm(w)) !== -1; });
    if (!named && !primary.domain) {
      var op = variant(openers(shapeTopic === 'partner' ? 'people' : shapeTopic), seed);
      if (op) parts.push({ kind: 'conn', text: op });
    }
    parts.push({ kind: 'content', text: primary.text, id: primary.id, section: slots[0] });
    S.used[primary.id] = 1;
    prev = primary.text;

    var act = null;
    if (wantsAct) {
      act = choose('act', q, 2, prev);
      /* a general action is only used when it touches the question, unless the
         topic itself is about work, a decision or worth, where the step is the
         reading's own move for this person */
      if (act) {
        var needsFit = (shapeTopic === 'people' || shapeTopic === 'family' || shapeTopic === 'friend' || shapeTopic === 'partner');
        if (needsFit && !strongOverlap(act.text, q)) act = null;
      }
    }

    var secondary = null;
    if (!(wantsAct && !act)) {
      secondary = slots[1] ? choose(slots[1], q, 1, prev) : null;
      if (secondary) { parts.push({ kind: 'content', text: secondary.text, id: secondary.id, section: slots[1] }); prev = secondary.text; }
      if (act) parts.push({ kind: 'content', text: act.text, id: act.id, section: 'act' });
    }
    /* three sentences: what it is, what the reading says about it, and the close the
       frame asked for. A line is trimmed before a slot is given up, and the close is
       the last thing to go. */
    var cap2 = lang === 'en' ? 58 : 46;
    var sent = function (ps) { var n = 0; ps.forEach(function (p) { n += sentenceSplit(p.text).length; }); return n; };
    var guard2 = 0;
    while (sent(parts) > 3 && guard2++ < 12) {
      var idx = -1, worst = 0;
      parts.forEach(function (p, k) {
        if (p.kind !== 'content') return;
        var n = sentenceSplit(p.text).length;
        if (n > 1 && n > worst) { worst = n; idx = k; }
      });
      if (idx === -1) break;
      parts[idx] = { kind: 'content', text: sentenceSplit(parts[idx].text)[0], id: parts[idx].id, section: parts[idx].section };
    }
    if (sent(parts) > 3 && secondary) {
      for (var k2 = parts.length - 1; k2 > 0; k2--) { if (parts[k2].section === slots[1]) { parts.splice(k2, 1); break; } }
    }
    if (sent(parts) > 3 && parts[0] && parts[0].kind === 'conn') parts.shift();
    parts.forEach(function (p) { if (p.id) S.used[p.id] = 1; });
    return fit(parts, cap2);
  }

  /* Four sentences and a word cap. Cheapest loss first: a hinge connector adds no
     fact, a trimmed line keeps its opening claim, and only then does a tail part go. */
  function fit(parts, cap) {
    cap = cap || 62;
    var MAXS = 3;
    function count(ps) { var n = 0; ps.forEach(function (p) { n += sentenceSplit(p.text).length; }); return n; }
    function total(ps) { var n = 0; ps.forEach(function (p) { n += wc(p.text); }); return n; }
    function trimAt(i) {
      var ss = sentenceSplit(parts[i].text);
      if (ss.length < 2) return false;
      parts[i] = { kind: 'content', text: ss[0], id: parts[i].id, section: parts[i].section };
      return true;
    }
    var guard = 0;
    while (count(parts) > MAXS && guard++ < 24) {
      var hinge = -1;
      for (var i = parts.length - 1; i > 0; i--) { if (parts[i].kind === 'conn') { hinge = i; break; } }
      if (hinge > -1) { parts.splice(hinge, 1); continue; }
      var idx = -1, worst = 0;
      parts.forEach(function (p, k) {
        if (p.kind !== 'content') return;
        var n = sentenceSplit(p.text).length;
        if (n > 1 && n > worst) { worst = n; idx = k; }
      });
      if (idx === -1) break;
      trimAt(idx);
    }
    guard = 0;
    while (count(parts) > MAXS && parts.length > 1 && guard++ < 8) {
      parts.pop();
      if (parts.length > 1 && parts[parts.length - 1].kind === 'conn') parts.pop();
    }
    guard = 0;
    while (total(parts) > cap && guard++ < 12) {
      var idx2 = -1, worst2 = 0;
      parts.forEach(function (p, k) { if (p.kind === 'content' && wc(p.text) > worst2) { worst2 = wc(p.text); idx2 = k; } });
      if (idx2 === -1) break;
      if (trimAt(idx2)) continue;
      /* nothing left to trim: give up the last line rather than cut one mid-thought */
      for (var m = parts.length - 1; m > 0; m--) {
        if (parts[m].kind === 'content') { parts.splice(m, 1); break; }
      }
      if (parts.length > 1 && parts[parts.length - 1].kind === 'conn') parts.pop();
    }
    return parts;
  }

  function refusalText(cls) {
    var map = { distress: 'pRefDistress', system: 'pRefSystem', future: 'pRefFuture', outside: 'pRefOutside', unclear: 'pRefUnclear' };
    return variant(map[cls] || 'pRefUnclear', 0);
  }

  function answer(q) {
    var text = String(q == null ? '' : q).trim().slice(0, 240);
    var a = analyse(text);
    currentTopic = a.topic;
    var parts, cls = a.cls;

    if (!cls && a.topic === 'money') cls = 'thin';

    if (cls && cls !== 'thin') {
      parts = [{ kind: 'conn', text: refusalText(cls) }];
    } else if (cls === 'thin') {
      /* the reading says almost nothing about money itself, and the answer says so
         before it answers with the closest thing it has */
      parts = compose(text, a);
      var sc = variant('pScopeMoney', hash(norm(text)));
      if (sc) parts.unshift({ kind: 'conn', text: sc });
      parts = fit(parts, S.hook.lang() === 'en' ? 58 : 46);
    } else {
      parts = compose(text, a);
    }

    parts = fit(parts, S.hook.lang() === 'en' ? 58 : 46);
    var out = parts.map(function (p) { return p.text; }).join(' ').replace(/\s+/g, ' ').trim();
    return {
      cls: cls || 'answer', topic: a.topic, frame: a.frame, score: a.score,
      parts: parts, text: out, sentences: sentenceSplit(out).length, words: wc(out),
      chips: chips(text)
    };
  }

  function chips(seedText) {
    if (!S.hook) return [];
    var bank = BANK[L()] || BANK.ar;
    var seed = hash(norm((S.hook.dkey && S.hook.dkey()) || '') + '|' + norm(seedText || ''));
    var byTopic = {};
    bank.forEach(function (b) { if (!byTopic[b.t]) byTopic[b.t] = b.q; });
    var order = ['work', 'people', 'decide', 'tired', 'start', 'conflict'];
    var start = seed % order.length, out = [];
    for (var i = 0; i < order.length && out.length < 3; i++) {
      var t = order[(start + i) % order.length];
      if (byTopic[t]) out.push(byTopic[t]);
    }
    return out;
  }

  function reset() { S.used = {}; currentTopic = null; }

  root.AOW_PANEL = {
    init: function (hook) { S.hook = hook; reset(); return this; },
    answer: answer,
    chips: chips,
    reset: reset,
    analyse: analyse,
    _choose: choose,
    _entryDetail: entryDetail
  };

  /* panel.js is deferred, so the app's hook exists by the time this runs */
  if (root.AOW_PANEL_HOOK) root.AOW_PANEL.init(root.AOW_PANEL_HOOK);
})(typeof window !== 'undefined' ? window : (typeof globalThis !== 'undefined' ? globalThis : this));
