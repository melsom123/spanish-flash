"""Generate the pronoun-combination flashcard grid.

Persons are always in this order: yo, tú, él/ella, nosotros, ellos.
Every Spanish form is written out by hand below (no automatic conjugation),
so irregulars are exactly as listed. Output: grid.json, a list of [es, note, en].
"""
import json

P = ["yo", "tú", "él/ella", "nosotros", "ellos"]
EN_SUBJ = ["I", "you", None, "we", "they"]      # él → he/she, chosen per card
TENSE = ["present", "past"]

def subj_en(p, k):
    return EN_SUBJ[p] if p != 2 else ("she" if k % 2 else "he")

def vform(v, p, t):
    """English verb form: v = (base, 3rd-singular, past)."""
    if t == 1:
        return v[2]
    return v[1] if p == 2 else v[0]

# ---------------------------------------------------------------- double object
# (name, present[5], preterite[5], english (base, 3s, past), template, DO nouns lo/la/los/las)
DITRANS = [
    ("dar", "doy das da damos dan", "di diste dio dimos dieron", ("give", "gives", "gave"),
     "{S} {V} {D} to {I}", ["el dinero", "la llave", "los papeles", "las llaves"]),
    ("decir", "digo dices dice decimos dicen", "dije dijiste dijo dijimos dijeron", ("tell", "tells", "told"),
     "{S} {V} {D} to {I}", ["el secreto", "la verdad", "los detalles", "las noticias"]),
    ("traer", "traigo traes trae traemos traen", "traje trajiste trajo trajimos trajeron", ("bring", "brings", "brought"),
     "{S} {V} {D} to {I}", ["el pan", "la comida", "los platos", "las bolsas"]),
    ("devolver", "devuelvo devuelves devuelve devolvemos devuelven", "devolví devolviste devolvió devolvimos devolvieron",
     ("give back", "gives back", "gave back"), "{S} {V0} {D} back to {I}", ["el libro", "la plata", "los zapatos", "las llaves"]),
    ("vender", "vendo vendes vende vendemos venden", "vendí vendiste vendió vendimos vendieron", ("sell", "sells", "sold"),
     "{S} {V} {D} to {I}", ["el carro", "la casa", "los muebles", "las entradas"]),
    ("leer", "leo lees lee leemos leen", "leí leíste leyó leímos leyeron", ("read", "reads", "read"),
     "{S} {V} {D} to {I}", ["el cuento", "la carta", "los mensajes", "las instrucciones"]),
    ("mandar", "mando mandas manda mandamos mandan", "mandé mandaste mandó mandamos mandaron", ("send", "sends", "sent"),
     "{S} {V} {D} to {I}", ["el mensaje", "la foto", "los documentos", "las fotos"]),
    ("prestar", "presto prestas presta prestamos prestan", "presté prestaste prestó prestamos prestaron", ("lend", "lends", "lent"),
     "{S} {V} {D} to {I}", ["el carro", "la bicicleta", "los libros", "las tijeras"]),
    ("explicar", "explico explicas explica explicamos explican", "expliqué explicaste explicó explicamos explicaron",
     ("explain", "explains", "explained"), "{S} {V} {D} to {I}", ["el problema", "la tarea", "los ejercicios", "las reglas"]),
    ("enseñar", "enseño enseñas enseña enseñamos enseñan", "enseñé enseñaste enseñó enseñamos enseñaron", ("show", "shows", "showed"),
     "{S} {V} {D} to {I}", ["el video", "la foto", "los mensajes", "las fotos"]),
    ("comprar", "compro compras compra compramos compran", "compré compraste compró compramos compraron", ("buy", "buys", "bought"),
     "{S} {V} {D} for {I}", ["el regalo", "la torta", "los juguetes", "las flores"]),
    ("pedir", "pido pides pide pedimos piden", "pedí pediste pidió pedimos pidieron", ("ask", "asks", "asked"),
     "{S} {V} {I} for {D}", ["el dinero", "la dirección", "los papeles", "las llaves"]),
    ("pasar", "paso pasas pasa pasamos pasan", "pasé pasaste pasó pasamos pasaron", ("pass", "passes", "passed"),
     "{S} {V} {D} to {I}", ["el azúcar", "la sal", "los cubiertos", "las servilletas"]),
    ("regalar", "regalo regalas regala regalamos regalan", "regalé regalaste regaló regalamos regalaron",
     ("give", "gives", "gave"), "{S} {V} {D} to {I} as a present", ["el reloj", "la casaca", "los aretes", "las entradas"]),
    ("llevar", "llevo llevas lleva llevamos llevan", "llevé llevaste llevó llevamos llevaron", ("take", "takes", "took"),
     "{S} {V} {D} to {I}", ["el paquete", "la torta", "los paquetes", "las bolsas"]),
    ("preparar", "preparo preparas prepara preparamos preparan", "preparé preparaste preparó preparamos prepararon",
     ("make", "makes", "made"), "{S} {V} {D} for {I}", ["el desayuno", "la cena", "los sándwiches", "las bebidas"]),
]

CLASH = {0: {0, 3}, 1: {1}, 3: {0, 3}}  # object owner → subjects that would make it reflexive
IO = [  # spanish clitic in a double-object combo, clitic alone, english object, owner person (for clash), label
    ("me", "me", "me", 0, "me → to me"),
    ("te", "te", "you", 1, "te → to you"),
    ("se", "le", None, None, "se (= le) → to him/her"),
    ("nos", "nos", "us", 3, "nos → to us"),
    ("se", "les", "them", None, "se (= les) → to them"),
]
DO = [("lo", "it"), ("la", "it"), ("los", "them"), ("las", "them")]

def cap(s):
    return s[0].upper() + s[1:]

def same_past(v):
    return v[2] == v[0]

def fill(tpl, S, v, p, t, I=None, D=None, O=None, X=None):
    V = vform(v, p, t)
    parts = V.split(" ", 1)
    s = tpl.replace("{V0}", parts[0] + ("" if len(parts) == 1 else "")).replace("{V}", V)
    if "{V0}" in tpl and len(parts) > 1:  # phrasal verb split: "give ... back"
        s = tpl.replace("{V0}", parts[0])
    out = cap(s.format(S=S, I=I or "", D=D or "", O=O or "", X=X or "").replace("  ", " ").strip())
    return out + (" yesterday" if t == 1 and same_past(v) else "")

cards, seen = [], set()

def add(es, note, en):
    assert es not in seen, es
    seen.add(es)
    cards.append([es, note, en])

def pick(pool, start, make):
    """Try verbs in rotation from `start` until the Spanish sentence is unused."""
    for j in range(len(pool)):
        v = pool[(start + j) % len(pool)]
        res = make(v)
        if res and res[0] not in seen:
            return res
    raise RuntimeError("no free verb")

k = 0
# A. both pronouns together: IO + DO
for ti in range(2):
    for ii, (io_es, io_alone, io_en, io_owner, io_label) in enumerate(IO):
        for di, (do_es, do_en) in enumerate(DO):
            for p in range(5):
                if p in CLASH.get(io_owner, ()):
                    continue  # reflexive-like (I…me, I…us, we…me, you…you)
                k += 1
                def make(v, p=p, ti=ti, k=k):
                    name, pres, pret, en, tpl, nouns = v
                    form = (pres if ti == 0 else pret).split()[p]
                    es = f"{cap(io_es)} {do_es} {form}."
                    S = subj_en(p, k)
                    I = io_en or ("her" if (k % 2 == 0 or S == "he") and S != "she" else "him")
                    if S == "he" and I == "him": I = "her"
                    if S == "she" and I == "her": I = "him"
                    Dn = f"{do_en} ({nouns[di]})"
                    if tpl == "{S} {V} {I} {D}" or tpl == "{S} {V} {I} for {D}":
                        e = fill(tpl, S, en, p, ti, I=I, D=Dn)
                    elif "{V0}" in tpl:
                        V = vform(en, p, ti); a, b = V.split(" ")
                        e = cap(f"{S} {a} {Dn} {b} to {I}")
                    else:
                        e = fill(tpl, S, en, p, ti, I=I, D=Dn)
                    note = f"{io_label} · {do_es} → {do_en} · {P[p]} · {TENSE[ti]} ({name})"
                    return es, note, e + "."
                add(*pick(DITRANS, k, make))

# B. accidental se: se + IO + verb (thing is the subject)
ACC = [  # name, pres sg/pl, past sg/pl, english past, english present (keep/keeps ... or is/are), nouns sg/pl
    ("olvidar", ("olvida", "olvidan"), ("olvidó", "olvidaron"), "forgot", ("keep forgetting", "keeps forgetting"),
     ("la llave", "the key"), ("las llaves", "the keys")),
    ("caer", ("cae", "caen"), ("cayó", "cayeron"), "dropped", ("keep dropping", "keeps dropping"),
     ("el vaso", "the glass"), ("los platos", "the plates")),
    ("perder", ("pierde", "pierden"), ("perdió", "perdieron"), "lost", ("keep losing", "keeps losing"),
     ("el celular", "the phone"), ("los lentes", "the glasses (los lentes)")),
    ("romper", ("rompe", "rompen"), ("rompió", "rompieron"), "broke", ("keep breaking", "keeps breaking"),
     ("el plato", "the plate"), ("las tazas", "the cups")),
    ("acabar", ("acaba", "acaban"), ("acabó", "acabaron"), "ran out of", ("am running out of", "is running out of"),
     ("la leche", "milk"), ("las pilas", "batteries")),
    ("quemar", ("quema", "queman"), ("quemó", "quemaron"), "burned", ("keep burning", "keeps burning"),
     ("el arroz", "the rice"), ("las tostadas", "the toast")),
]
ACC_IO = [("me", "I", 0), ("te", "you", 1), ("le", None, 2), ("nos", "we", 3), ("les", "they", 4)]
for ti in range(2):
    for ii, (io, who, p) in enumerate(ACC_IO):
        for num in range(2):
            for rep in range(2):  # two different verbs per combination
                k += 1
                def make(v, ti=ti, io=io, who=who, p=p, num=num, k=k):
                    name, pres, past, en_past, en_pres, sg, pl = v
                    noun_es, noun_en = (sg, pl)[num]
                    form = (pres, past)[ti][num]
                    es = f"Se {io} {form} {noun_es}."
                    W = who or ("she" if k % 2 else "he")
                    if ti == 1:
                        verb = en_past
                    else:
                        a, b = en_pres
                        if a.startswith("am"):
                            verb = {"I": "am running out of", "you": "are running out of", "we": "are running out of",
                                    "they": "are running out of"}.get(W, "is running out of")
                        else:
                            verb = b if W in ("he", "she") else a
                    pron = {"me": "le", "te": "le", "le": "le", "nos": "les", "les": "les"}
                    note = f"se + {io} (it happened to {({'me':'me','te':'you','le':'him/her','nos':'us','les':'them'})[io]}) · {'one thing' if num == 0 else 'several things'} → verb {'singular' if num == 0 else 'plural'} · {TENSE[ti]} ({name})"
                    tail = " by accident" if name == "romper" and ti == 1 else ""
                    return es, note, cap(f"{W} {verb} {noun_en}{tail}.")
                add(*pick(ACC, k, make))

# C1. single indirect object
IOV = [  # name, pres, pret, english, template
    ("hablar", "hablo hablas habla hablamos hablan", "hablé hablaste habló hablamos hablaron", ("talk", "talks", "talked"), "{S} {V} to {I}"),
    ("responder", "respondo respondes responde respondemos responden", "respondí respondiste respondió respondimos respondieron",
     ("reply", "replies", "replied"), "{S} {V} to {I}"),
    ("escribir", "escribo escribes escribe escribimos escriben", "escribí escribiste escribió escribimos escribieron",
     ("text", "texts", "texted"), "{S} {V} {I}"),
    ("creer", "creo crees cree creemos creen", "creí creíste creyó creímos creyeron", ("believe", "believes", "believed"), "{S} {V} {I}"),
    ("preguntar", "pregunto preguntas pregunta preguntamos preguntan", "pregunté preguntaste preguntó preguntamos preguntaron",
     ("ask", "asks", "asked"), "{S} {V} {I}"),
    ("mentir", "miento mientes miente mentimos mienten", "mentí mentiste mintió mentimos mintieron", ("lie", "lies", "lied"), "{S} {V} to {I}"),
    ("pagar", "pago pagas paga pagamos pagan", "pagué pagaste pagó pagamos pagaron", ("pay", "pays", "paid"), "{S} {V} {I}"),
    ("avisar", "aviso avisas avisa avisamos avisan", "avisé avisaste avisó avisamos avisaron", ("let", "lets", "let"), "{S} {V} {I} know"),
    ("contestar", "contesto contestas contesta contestamos contestan", "contesté contestaste contestó contestamos contestaron",
     ("answer", "answers", "answered"), "{S} {V} {I}"),
]
IO1 = [("me", "me", 0), ("te", "you", 1), ("le", None, None), ("nos", "us", 3), ("les", "them", None)]
for ti in range(2):
    for io, ien, owner in IO1:
        for p in range(5):
            if p in CLASH.get(owner, ()):
                continue
            k += 1
            def make(v, ti=ti, io=io, ien=ien, p=p, k=k):
                name, pres, pret, en, tpl = v
                form = (pres if ti == 0 else pret).split()[p]
                es = f"{cap(io)} {form}."
                S = subj_en(p, k)
                I = ien or ("him" if S == "she" else "her")
                lab = {"me": "to me", "te": "to you", "le": "to him/her", "nos": "to us", "les": "to them"}[io]
                note = f"{io} → {lab} (indirect) · {P[p]} · {TENSE[ti]} ({name})"
                return es, note, fill(tpl, S, en, p, ti, I=I) + "."
            add(*pick(IOV, k, make))

# C2. single direct object (people)
DOV = [
    ("ver", "veo ves ve vemos ven", "vi viste vio vimos vieron", ("see", "sees", "saw"), "{S} {V} {O}"),
    ("llamar", "llamo llamas llama llamamos llaman", "llamé llamaste llamó llamamos llamaron", ("call", "calls", "called"), "{S} {V} {O}"),
    ("entender", "entiendo entiendes entiende entendemos entienden", "entendí entendiste entendió entendimos entendieron",
     ("understand", "understands", "understood"), "{S} {V} {O}"),
    ("invitar", "invito invitas invita invitamos invitan", "invité invitaste invitó invitamos invitaron", ("invite", "invites", "invited"), "{S} {V} {O}"),
    ("conocer", "conozco conoces conoce conocemos conocen", "conocí conociste conoció conocimos conocieron", ("know", "knows", "met"), "{S} {V} {O}"),
    ("buscar", "busco buscas busca buscamos buscan", "busqué buscaste buscó buscamos buscaron", ("look for", "looks for", "looked for"), "{S} {V} {O}"),
    ("recoger", "recojo recoges recoge recogemos recogen", "recogí recogiste recogió recogimos recogieron", ("pick", "picks", "picked"), "{S} {V} {O} up"),
    ("esperar", "espero esperas espera esperamos esperan", "esperé esperaste esperó esperamos esperaron", ("wait for", "waits for", "waited for"), "{S} {V} {O}"),
    ("ayudar", "ayudo ayudas ayuda ayudamos ayudan", "ayudé ayudaste ayudó ayudamos ayudaron", ("help", "helps", "helped"), "{S} {V} {O}"),
    ("extrañar", "extraño extrañas extraña extrañamos extrañan", "extrañé extrañaste extrañó extrañamos extrañaron", ("miss", "misses", "missed"), "{S} {V} {O}"),
]
DO1 = [("me", "me", 0), ("te", "you", 1), ("lo", "him", None), ("la", "her", None), ("nos", "us", 3),
       ("los", "them (the boys)", None), ("las", "them (the girls)", None)]
for ti in range(2):
    for do, den, owner in DO1:
        for p in range(5):
            if p in CLASH.get(owner, ()):
                continue
            k += 1
            def make(v, ti=ti, do=do, den=den, p=p, k=k):
                name, pres, pret, en, tpl = v
                form = (pres if ti == 0 else pret).split()[p]
                es = f"{cap(do)} {form}."
                S = subj_en(p, k)
                if S == "he" and den == "him": S = "she"
                if S == "she" and den == "her": S = "he"
                lab = {"me": "me", "te": "you", "lo": "him", "la": "her", "nos": "us", "los": "them (m.)", "las": "them (f.)"}[do]
                note = f"{do} → {lab} (direct) · {P[p]} · {TENSE[ti]} ({name})"
                return es, note, fill(tpl, S, en, p, ti, O=den) + "."
            add(*pick(DOV, k, make))

# D. reflexive (pronoun follows the subject)
REF = [
    ("levantarse", "levanto levantas levanta levantamos levantan", "levanté levantaste levantó levantamos levantaron", ("get up", "gets up", "got up")),
    ("irse", "voy vas va vamos van", "fui fuiste fue fuimos fueron", ("leave", "leaves", "left")),
    ("acostarse", "acuesto acuestas acuesta acostamos acuestan", "acosté acostaste acostó acostamos acostaron", ("go to bed", "goes to bed", "went to bed")),
    ("despertarse", "despierto despiertas despierta despertamos despiertan", "desperté despertaste despertó despertamos despertaron", ("wake up", "wakes up", "woke up")),
    ("vestirse", "visto vistes viste vestimos visten", "vestí vestiste vistió vestimos vistieron", ("get dressed", "gets dressed", "got dressed")),
    ("sentarse", "siento sientas sienta sentamos sientan", "senté sentaste sentó sentamos sentaron", ("sit down", "sits down", "sat down")),
    ("quedarse", "quedo quedas queda quedamos quedan", "quedé quedaste quedó quedamos quedaron", ("stay", "stays", "stayed")),
    ("ducharse", "ducho duchas ducha duchamos duchan", "duché duchaste duchó duchamos ducharon", ("have a shower", "has a shower", "had a shower")),
    ("perderse", "pierdo pierdes pierde perdemos pierden", "perdí perdiste perdió perdimos perdieron", ("get lost", "gets lost", "got lost")),
]
RP = ["me", "te", "se", "nos", "se"]
for ti in range(2):
    for p in range(5):
        for rep in range(3):
            k += 1
            def make(v, ti=ti, p=p, k=k):
                name, pres, pret, en = v
                form = (pres if ti == 0 else pret).split()[p]
                es = f"{cap(RP[p])} {form}."
                S = subj_en(p, k)
                note = f"{RP[p]} = reflexive for {P[p]} · {TENSE[ti]} ({name})"
                return es, note, cap(f"{S} {vform(en, p, ti)}.")
            add(*pick(REF, k + rep * 3, make))

json.dump(cards, open("grid.json", "w"), ensure_ascii=False, indent=0)
print(len(cards), "cards")
