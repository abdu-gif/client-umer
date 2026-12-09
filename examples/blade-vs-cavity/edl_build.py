"""Build edl.json from a shot list keyed to the aligned voiceover sentences.
Anchors: int k = start of sentence k; (k, 'word') = start of that word inside sentence k; float = absolute seconds.
Sources: 'v:name[@ss]' stock clip, 'p:file' photo, 'd:name' diagram; 'a|b' = first that exists."""
import json, os, re, sys  # run with DOC_ROOT set to the project folder

ROOT = os.environ.get("DOC_ROOT", os.getcwd()).replace("\\", "/")
AL = json.load(open(sys.argv[1]))
SENT, WORDS = AL["sentences"], AL["words"]
END = 1747.16
EXCLUDE = set(open(os.path.join(ROOT, "render", "exclude.txt")).read().split()) if os.path.exists(os.path.join(ROOT, "render", "exclude.txt")) else set()
WARN = []
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def T(a):
    if isinstance(a, float): return a
    if isinstance(a, int): return max(0.0, SENT[a]["start"] - 0.12) if a else 0.0
    k, w = a
    s0 = SENT[k]["start"] - 0.3; s1 = (SENT[k + 1]["start"] if k + 1 < len(SENT) else END) + 0.2
    for ws, we, ww in WORDS:
        if s0 <= ws <= s1 and ww.startswith(norm(w)):
            return ws - 0.08
    txt = SENT[k]["text"].lower(); pos = txt.find(w.lower())
    if pos < 0: raise KeyError(f"word {w!r} not in sentence {k}: {SENT[k]['text']}")
    e = SENT[k]["end"]; WARN.append(f"word {w!r} in {k} interpolated")
    return SENT[k]["start"] + (e - SENT[k]["start"]) * pos / max(1, len(txt)) - 0.08


def resolve(src):
    for alt in src.split("|"):
        kind, name = alt.split(":", 1)
        if kind == "v":
            nm, _, ss = name.partition("@")
            p = f"{ROOT}/stock_pexels/{nm}.mp4"
            if os.path.exists(p) and nm not in EXCLUDE:
                return {"type": "video", "src": p, "ss": float(ss or 0.5), "key": nm}
        elif kind == "p":
            for ext in ("", ".jpg", ".png"):
                p = f"{ROOT}/photos/{name}{ext}"
                if os.path.exists(p) and os.path.isfile(p) and name not in EXCLUDE:
                    return {"type": "photo", "src": p, "key": name}
        elif kind == "d":
            return {"type": "diagram", "name": name, "key": "diag:" + name}
    return None


def O(kind, at, until=None, **args):
    return {"kind": kind, "at_a": at, "until_a": until, "args": args}


def dimtitle(at, kicker, main, until=None, amount=0.38, **kw):
    return [O("dim", at, until, amount=amount), O("title", at, until, kicker=kicker, main=main, **kw)]


def box(at, kicker, parts, until=None):
    return O("box", at, until, kicker=kicker, parts=parts)


def LL(at, kicker, main, until=None):
    return O("ll", at, until, kicker=kicker, main=main)


def LLP(at, kicker, name, until=None):
    return O("ll", at, until, kicker=kicker, main=name, person=True)


def LOC(at, name, sub=None, until=None):
    return O("loc", at, until, name=name, sub=sub)


def CNT(at, kicker, final, until=None, dim=0.42, **kw):
    return [O("dim", at, until, amount=dim), O("counter", at, until, kicker=kicker, final=final, **kw)]


def CHECK(at, kicker, items, upto):
    out = [O("dim", 0.0, None, amount=0.3), O("check", 0.0, None, kicker=kicker, items=items, idx=0)]
    for i in range(upto):
        out.append(O("check", 0.0 if i < upto - 1 else at, None, kicker=kicker, items=items, idx=i + 1))
    return out


def BARS(at, title, kicker, labels, values, hl, fmt="{:.0f}", unit="", note=None, vmax=None):
    return [O("dim", at, None, amount=0.55), O("bars", at, None, title_parts=title, kicker=kicker, labels=labels, values=values,
                                               highlight=hl, value_fmt=fmt, unit=unit, note=note, vmax=vmax)]


S = []
def SH(anchor, src, *ov, **opt):
    ovs = []
    for o in ov:
        ovs += o if isinstance(o, list) else [o]
    S.append({"anchor": anchor, "srcspec": src, "ov": ovs, **opt})


GI = "game improvement"
# ---------------- COLD OPEN ----------------
SH(0, "v:aerial_38829955@2", *dimtitle(1.0, "PGA Tour, 2026", "The first five events", sub="all won with blades", until=5.8), fade_in=0.8)
SH(1, "v:bag_6573571@0.5")
SH(2, "d:blade_vs_cavity")
# ---------------- KARSTEN ----------------
SH(3, "p:ge_01|p:ge_02|v:aerial_10755051", *dimtitle(0.4, "Upstate New York", "1954"), trans="dissolve")
SH((3, "needed"), "v:sim_38053420@1")
SH(4, "v:workshop_5967509@0.3", box(0.3, "The engineer", [["Karsten ", 0], ["Solheim", 1]]))
SH(5, "v:range_3780161@6")
SH(6, "p:bergen_01|p:bergen_02|v:aerial_18138326", LOC(0.5, "Bergen, Norway", "Born 1911"))
SH((6, "seattle"), "p:seattle_01|p:seattle_02|v:aerial_7827576", LOC(0.3, "Seattle, Washington"))
SH(7, "v:workshop_37655310@3", LL(0.3, "A shoemaker's son", "The family trade"))
SH((7, "university"), "p:uw_01|p:uw_02|v:workshop_20184480", LL(0.3, "One year of engineering", "University of Washington"))
SH(8, "p:convair_01|p:convair_02|v:cast_6997592", LOC(0.4, "San Diego, California", "Wartime aircraft parts"))
SH((8, "convair"), "p:ge_02|p:ge_03|v:cast_6997690", LL(0.3, "Engineering career", "Convair, then General Electric"))
SH(9, "v:workshop_5846664@2")
SH(10, "v:workshop_35687472@1")
SH(11, "v:putt_6573629@0.2")
SH(13, "v:workshop_5967519@0.3")
SH((14, "moved"), "p:sugar_01|v:workshop_35170034@4")
SH(15, "p:redwood_01|p:redwood_02|v:aerial_10755050", LOC(0.4, "Redwood City, California", "The garage workshop, 1959"))
SH(16, "v:putt_6573628@1", *dimtitle(None, "The company", "PING", main_size=80), anchor_ov={"ov_at": [((16, "named"),), ((16, "named"),)]})
SH(18, "p:ping_putter_01|v:putt_6573630@0.5", box(0.6, "Louise Solheim's name", [["The ", 0], ["Anser", 1]]))
SH(19, "v:putt_37996470@2")
SH(20, "v:tennis_10340714@1")
SH(21, "d:heel_toe")
SH(22, "v:bag_6573572@1")
# ---------------- FORGED BLADES ----------------
SH(23, "v:forge_5846389@2", LL(0.4, "Traditional irons", "Forged carbon steel blades"))
SH((23, "mass"), "d:blade_mass")
SH(24, "v:indoor_6573613@0.3")
SH(25, "d:strike_twist")
SH((25, "sting"), "v:indoor_6573614@0.3")
SH(26, "v:phoenix_15822615@2", LOC(0.4, "Phoenix, Arizona", "The family moves, 1961"))
SH((26, "unfinished"), "v:forge_5846319@1", *CNT(0.3, "Unfinished forged heads", 100, suffix=" sets"))
SH(27, "v:forge_5846383@3", LL(0.4, "According to MyGolfSpy", "Heads from Golfcraft"))
SH(28, "v:workshop_35687470@0.5")
SH((28, "short"), "d:ping69")
SH(30, "v:green_38025676@0.5", box(0.5, "1961", [["The ", 0], ["Ping 69", 1]]))
SH(31, "v:sim_6573581@1")
SH(32, "v:forge_5846379@1", *dimtitle(0.4, "The detail nobody mentions", "The first cavity back\nwas forged"))
SH(34, "v:forge_38103752@1")
SH((34, "starting"), "v:forge_5846586@1")
SH(35, "v:workshop_36392509@2", LL(0.4, "1967", "Karsten goes full-time"))
SH(36, "p:apollo_01|p:apollo_02|v:aerial_12944872", LL(0.5, "July 1969", "A month after Apollo 11"))
SH(37, "v:cast_33938968@1")
SH(39, "v:cast_5121750@0.5", box(0.5, "Investment cast", [["17-4 ", 1], ["stainless steel", 0]]))
SH((39, "every"), "v:cast_33939016@2", box(0.4, "Out of the mold", [["Every head ", 0], ["identical", 1]]))
SH(40, "v:sim_9208366@1")
SH(41, "v:bag_6573574@1", *dimtitle(None, "A club professional", "\u201cKeep those ugly irons\nout of my shop.\u201d", main_size=52), anchor_ov={"ov_at": [(42,), (42,)]})
SH(43, "v:putt_6573644@1")
SH(44, "p:minnesota_01|p:minnesota_02|v:aerial_32742696", LOC(0.4, "Minnesota", "Club pro Bud Timbrook"))
SH((44, "bought"), "v:bag_6573570@1", *CNT(0.4, "Bud Timbrook's order", 30, suffix=" sets"))
SH(46, "v:walk_38053417@0.5", *dimtitle(None, "Bud Timbrook", "\u201cMy members' handicaps\nare going down.\u201d", main_size=52), anchor_ov={"ov_at": [(47,), (47,)]})
SH(48, "v:range_6542255@1")
SH(49, "v:aerial_30781373@3")
# ---------------- COMMENT PROMPT ----------------
SH(50, "v:sim_6573580@0.5")
SH((50, "color"), "v:bag_6573573@0.5", box(0.6, "The hosel", [["Where the shaft ", 0], ["meets the head", 1]]))
SH(51, "v:bag_6573502@1")
SH(52, "p:dollar_01|p:dollar_02|v:green_6573631", box(1.0, "The groove fight", [["No thicker than ", 0], ["a dollar bill", 1]]))
SH((52, "paying"), "v:court_29188239@2")
SH(53, "v:aerial_32742697@1")
# ---------------- TIGER ----------------
SH(54, "v:sim_6573584@0.5")
SH((54, "greatest"), "p:masters_01|p:masters_02|v:aerial_4784177")
SH(55, "p:masters_02|p:masters_03|v:green_34466810", *dimtitle(0.4, "The Masters", "April 1997"))
SH((55, "tiger"), "p:tiger_09", LL(0.4, "Won by 12 shots", "Tiger Woods"))
SH(56, "v:sim_9362181@1", box(1.2, "Tiger's 1997 bag", [["Two different ", 0], ["Mizuno blades", 1]]))
SH(57, "d:split_set")
SH(59, "p:tiger_12", box(0.5, "Mizuno tour rep Jeff Cook", [["\u201cThe least amount of ", 0], ["offset\u201d", 1]]))
SH((59, "offset"), "v:ballslow_6573568@1", box(0.8, "Offset", [["Face sits ", 0], ["behind the shaft", 1]]))
SH(60, "p:tiger_06", box(0.5, "1998", [["Titleist sends ", 0], ["Larry Bobka", 1]]))
SH(61, "v:range_27946187@0.5", LL(0.5, "Isleworth, per Golf Magazine", "90 minutes of watching"))
SH(62, "v:walk_6573486@1")
SH((62, "pick"), "v:indoor_9240968@1")
SH(63, "p:tiger_05")
SH(64, "p:hogan_02|p:hogan_01", LL(0.4, "Ben Hogan Apex", "The sole Tiger asked for"))
SH(65, "p:tiger_11", *dimtitle(0.6, "2000 \u2013 2001", "Four majors in a row"))
SH(66, "p:tiger_14", LL(0.5, "Forged blades", "Titleist \u2192 Nike \u2192 TaylorMade"))
SH((66, "2019"), "p:masters_03|p:masters_04|v:aerial_32742700", *CNT(0.4, "Masters 2019", 15, sub="major championships"))
SH(67, "p:tiger_01", LL(0.5, "Tiger Woods, to Golf Magazine", "\u201cVery simple\u201d about his blades"))
SH(68, "v:range_6541467@0.5")
SH(70, "v:ballslow_6541461@1")
# ---------------- THE BELIEF ----------------
SH(71, "v:sim_28224067@0.5")
SH(72, "v:sim_6573583@0.5", *dimtitle(0.3, "The old belief", "A real player plays blades"))
SH(73, "v:range_6573427@1")
SH(74, "v:bunker_6256763@2", box(0.6, "The belief", [["The blade is ", 0], ["a diploma", 1]]))
SH(75, "v:aerial_32742701@1")
SH(78, "v:green_38025719@0.5", *CHECK(0.4, "Why blades made sense", ["The people", "The feedback", "The control"], 1), blur=True)
SH((79, "decades"), "p:hogan_01|v:aerial_31746930", LL(0.5, "From Hogan to Woods", "The best ball strikers"))
SH(80, "p:mickelson_02", LL(0.5, "Tour players", "Reaching for the same tool"))
SH(81, "v:green_38053408@0.5", *CHECK(0.4, "Why blades made sense", ["The people", "The feedback", "The control"], 2), blur=True)
SH(82, "d:blade_mass|v:ballslow_6541466", n=30)
SH(83, "v:ballslow_9362316@0.5")
SH(84, "v:range_6573616@1")
SH(85, "v:ballslow_6541680@0.5")
SH(86, "v:sunset_6256818@0.5", *CHECK(0.4, "Why blades made sense", ["The people", "The feedback", "The control"], 3), blur=True)
SH(87, "v:bunker_5428587@1")
SH(88, "v:ballslow_6541857@1", O("track", 0.6, None, points=[[1700, 1650], [1900, 1100], [2150, 760], [2450, 560], [2780, 520], [3050, 620]]))
SH(89, "v:sim_37996469@2")
SH(90, "d:blade_vs_cavity|v:bag_38025726", )
SH(91, "v:bunker_8065879@3")
SH(92, "p:scheffler_01", LL(0.5, "The tool of the best", "Forged blades"))
SH(94, "v:aerial_30781370@1")
# ---------------- PING EYE ERA ----------------
SH(95, "p:ping_eye2_01|p:irons_01|v:sim_6573580", LL(0.5, "1978", "The original Ping Eye"))
SH(96, "p:irons_02|v:bag_31533963", *dimtitle(0.4, "Fall 1982", "The Ping Eye 2"))
SH(97, "p:irons_03|v:sim_9362307")
SH(98, "v:cast_5121753@1", *CNT(0.5, "Clubs per day, per MyGolfSpy", 5000, comma=True))
SH(99, "v:green_6573635@0.5")
SH((99, "eighteen"), "d:blade_vs_cavity|v:bag_36243907", n=1)
SH(101, "p:hogan_01|v:aerial_6573402", LL(0.5, "Hogan's market share", "Nearly 15% \u2192 5.4%"))
SH(102, "v:range_6573535@0.5")
SH(103, "p:irons_04|v:bag_6541459", box(0.6, "The Hogan Edge, 1988", [["Perimeter weighted, ", 0], ["low CG", 1]]))
SH(104, "v:aerial_32742700@1")
SH(105, "v:putt_37996468@1")
SH(106, "v:indoor_33511561@1")
# ---------------- GROOVE WAR ----------------
SH(107, "d:grooves")
SH(109, "v:cast_5121743@1")
SH(110, "v:golf_ball_close|p:golfball_01|v:range_6573554@1", LL(0.5, "Beryllium copper Eye 2", "Tearing up balata covers"))
SH(111, "v:putt_38025721@0.5")
SH(112, "v:workshop_35687470@6|v:workshop_5759818@1")
SH(113, "v:workshop_5972110@1")
SH(114, "v:court_39071580@3", *dimtitle(0.3, "One tiny radius", "A seven-year war"))
SH(115, "d:groove_spacing")
SH(117, "v:workshop_20663018@2", box(0.8, "A Ping insider, to MyGolfSpy", [["The thickness of ", 0], ["a dollar bill", 1]]))
SH(118, "p:usga_01|p:usga_02|v:court_28122932", LL(0.5, "The ruling", "Eye 2: non-conforming"))
SH(119, "v:range_6573547@0.5", box(0.8, "The USGA's own testing", [["No real ", 0], ["advantage", 1]]))
SH(120, "v:bunker_6256766@1", LL(0.6, "PGA Tour testing", "Better from wet rough"))
SH(121, "p:pgatour_01|p:pgatour_02|v:aerial_33024007", LL(0.5, "PGA Tour", "Ban from the 1990 season"))
SH(122, "v:court_28388728@0.3|v:court_5597180", )
SH((122, "hundred"), "v:court_6079434@3", *CNT(0.4, "Asked from the USGA and the Tour, each", 100, prefix="$", suffix="M"))
SH(123, "v:court_39072934@2")
SH(124, "v:court_4809347@0.5", *dimtitle(0.4, "Per Kermit Zarley", "December 1, 1989"))
SH((124, "nine"), "v:green_10822853@5", LL(0.5, "Karsten's company and", "9 PGA Tour pros sue"))
SH(125, "p:pgatour_02|p:pgatour_03|v:aerial_38109206", box(0.5, "Commissioner Deane Beman", [["\u201cProtecting ", 0], ["the game\u201d", 1]]))
SH(126, "v:sunset_6256816@0.5")
SH(128, "v:range_6573618@0.5")
SH(129, "v:range_6573539@0.5")
SH(130, "d:legal_timeline")
SH(131, "p:standrews_01|p:standrews_02|v:aerial_18138326", LOC(0.5, "St Andrews, Scotland", "The R&A never signed on"))
SH(132, "v:court_19384326@0.5")
SH(134, "v:court_20001948@20")
SH(135, "v:aerial_3140211@5", *dimtitle(1.0, "April 1993", "The Tour paid Ping's legal fees", main_size=56))
SH(136, "v:bag_6573574@8")
SH(137, "v:sim_9362304@1")
# ---------------- KARSTEN'S LEGACY / 2010 ----------------
SH(138, "v:sunset_37996257@2", *dimtitle(0.5, "Karsten Solheim", "1911 \u2013 2000"), trans="dissolve")
SH(139, "p:hof_01|p:hof_02|v:aerial_30781373@15", LL(0.5, "2001", "World Golf Hall of Fame"))
SH(140, "v:putt_6573521@0.2")
SH(141, "v:putt_38053404@0.5", LL(0.5, "2010 groove rule", "Pre-1990 Eye 2 still legal"))
SH(142, "p:mickelson_01", LL(0.4, "Puts an Eye 2 wedge in play", "Phil Mickelson"))
SH(143, "p:mccarron_01|v:bag_9362183", LLP(0.4, "\u201cIt's cheating\u201d", "Scott McCarron"))
SH(144, "p:watson_01|v:bag_6573575", LLP(0.4, "8-time major winner", "Tom Watson"))
SH(145, "p:mickelson_03|p:mickelson_02", LL(0.4, "Mickelson's answer", "\u201cApproved for play\u201d"))
SH(146, "v:putt_37996477@0.3", box(0.6, "From March 29, 2010", [["Ping waives the right ", 0], ["on Tour", 1]]))
SH((146, "making"), "v:putt_38053418@1")
# ---------------- TOUR TODAY ----------------
SH(147, "v:forge_5846381@1", *dimtitle(0.3, "", "But the blade refused to die", main_size=56))
SH(149, "v:forge_5846387@2")
SH(150, "v:aerial_38829955@14|v:bunker_37996255@2")
SH(151, "v:green_38025680@0.5", *CNT(3.0, "Blade wins, 2026 regular season", 17, suffix=" of 37"))
SH(152, "v:green_36243909@1", box(0.5, "Per Golf Magazine", [["First five events: ", 0], ["all blades", 1]]))
SH(153, "p:rory_03", LL(0.4, "The exception", "Rory McIlroy"))
SH(154, "v:bag_6541456@1", box(0.8, "Start of 2026", [["TaylorMade ", 0], ["P7CB cavity backs", 1]]))
SH(155, "p:rory_01", LL(0.4, "Rory McIlroy", "\u201cIf there's help to be had\u2026\u201d"))
SH(156, "v:ballslow_6541683@2", *CNT(2.5, "His mishit 5-irons, coming up short", 15, prefix="10\u2013", suffix=" yds"))
SH(157, "p:pebble_01|p:pebble_02|v:aerial_38829955@8", LOC(0.4, "Pebble Beach, California", "\u201cThat experiment's over\u201d"))
SH(158, "p:rory_02", *dimtitle(0.4, "Back in blades", "Back-to-back Masters"))
SH(159, "p:scheffler_02", LL(0.4, "3 wins \u2022 TaylorMade P7TW blades", "Scottie Scheffler"))
SH(160, "p:gotterup_01|v:bag_6573582", LLP(0.4, "3 wins \u2022 Bridgestone muscle backs", "Chris Gotterup"))
SH(161, "p:rose_01|v:bag_6573585", LLP(0.4, "Miura muscle backs", "Justin Rose"))
SH(162, "v:bunker_6101752@1")
SH(163, "v:sim_6541674@0.5", *CNT(0.5, "Ping iron wins this season", 6, sub="none of them with a blade"))
SH(165, "v:range_6573612@1")
SH(166, "v:aerial_32742701@4")
# ---------------- INCENTIVES ----------------
SH(167, "v:cast_5121754@2", *dimtitle(0.5, "Part two", "Follow the incentives"))
SH(169, "d:loft_7iron")
SH(172, "v:sim_6573580@6", box(0.6, "Loft creep", [["Today's 7-iron, ", 0], ["yesterday's 5-iron", 1]]))
SH(173, "v:range_6541858@1")
SH((174, "launch"), "v:range_6573542@0.5")
SH(175, "v:range_6573537@0.5")
SH(176, "v:range_6573556@0.5", *dimtitle(None, "The number you remember", "CARRY", main_size=90), anchor_ov={"ov_at": [((176, "remember"),), ((176, "remember"),)]})
SH(178, "v:indoor_6573614@4", box(0.8, "Golf Digest", [["The 7-iron is ", 0], ["the fitting club", 1]]))
SH(179, "v:bag_6573572@8")
SH(181, "v:walk_6541464@0.5")
SH(182, "d:launch")
SH(184, "v:ballslow_6541465@1", LL(0.5, "Golf Magazine warns", "Strong lofts can hurt slower swings"))
SH(185, "v:range_6573619@0.5", *CHECK(0.3, "How it played out", ["Design saved launch", "The number stopped meaning anything", "A new club to buy"], 1), blur=True)
SH(187, "v:range_6573543|v:ballslow_6573543@0.5", *CHECK(0.3, "How it played out", ["Design saved launch", "The number stopped meaning anything", "A new club to buy"], 2), blur=True)
SH(188, "v:sim_9362307@6")
SH(189, "v:ballslow_6573546@0.5", *CHECK(0.3, "How it played out", ["Design saved launch", "The number stopped meaning anything", "A new club to buy"], 3), blur=True)
SH(190, "d:loft_pw")
SH(192, "p:wedge_01|p:wedge_02|v:bunker_6541970", box(1.0, "The club you now have to buy", [["The ", 0], ["gap wedge", 1]]))
SH(193, "v:cast_5121742@1")
SH(194, "v:forge_5846313@1", LL(0.5, "Golf Digest", "Thinner faces, tungsten weighting"))
SH(195, "v:workshop_5846664@14", LL(0.5, "Golf Magazine", "Centre of gravity, placed precisely"))
SH(196, "v:bunker_4198770@2")
SH(198, "v:aerial_32742696@4")
SH(199, "p:ulster_01|p:ulster_02|v:sim_6573583@5", LOC(0.5, "Ulster University", "Blade vs cavity back 5-iron, peer reviewed"))
SH(200, "v:ballslow_6541466@3", LL(0.5, "Robot testing", "More effective loft, more consistent"))
SH(201, "v:range_6541858@6|v:range_6573540@2")
SH(202, "v:putt_9208361@2", box(0.5, "Ulster University", [["Forgiveness, ", 0], ["measured", 1]]))
SH(203, "v:aerial_10755051@3", *dimtitle(None, "The researchers", "Skill level mattered\nmore than the club", main_size=56), anchor_ov={"ov_at": [(204,), (204,)]})
SH(205, "v:range_6573427@8")
SH(206, "v:forge_5846305@1")
SH(207, "p:vt_01|p:vt_02|v:cast_6263479", LL(0.5, "Virginia Tech paper, via GolfWRX", "No real difference in feel"))
SH(208, "v:bag_6573571@4", *CNT(0.5, "Tour staff who picked the forged iron", 1, suffix=" of 15"))
SH(210, "v:forge_5846307@1", box(0.6, "Blind test", [["1 in 3: \u201cforged\u201d ", 0], ["felt softer", 1]]))
SH(211, "v:forge_5846308@1")
SH(212, "v:range_6573547@4")
# ---------------- THE COSTS ----------------
SH(214, "v:sunset_17482067@1", *dimtitle(0.6, "Part three", "Both irons cost you something"))
SH(216, "v:ballslow_6541451@0.5")
SH((217, "taylormade"), "v:sim_37995785@1", LL(0.4, "MyGolfSpy lab test", "10 golfers \u2022 scratch to 12"))
SH(218, "v:bag_36221256", *BARS(0.2, [["Ball ", 0], ["speed", 1], [" (mph)", 0]], "MyGolfSpy stock 6-iron test", ["P7MB blade 30\u00b0", "Stealth GI 24\u00b0"], [111.3, 117.5], 1, "{:.1f}"))
SH(220, "v:aerial_4784177@3", *BARS(0.2, [["Carry ", 0], ["(yards)", 1]], "Same number on the sole", ["P7MB blade", "Stealth GI"], [160, 177], 1, "{:.0f}+"))
SH(222, "v:workshop_35687472@8")
SH(224, "v:bunker_6541964@1", *CNT(0.5, "Matched lofts, blade still slower", 2.4, decimals=1, suffix=" mph", sub="and about 7 yards shorter"))
SH(225, "p:rory_04|p:rory_03", LL(0.4, "Remember Rory", "10\u201315 yards lost on a mishit"))
SH(227, "v:range_6573618@3")
SH(228, "v:putt_6573523@0.5", *dimtitle(0.4, "Now the other side", "What a cavity back costs you", main_size=56))
SH(229, "v:green_5200688@0.3")
SH(230, "d:descent")
SH(231, "v:putt_6573525@0.5")
SH(233, "v:putt_38172545@1")
SH(234, "d:dispersion")
SH(236, "v:workshop_5973224@0.5")
SH(237, "v:range_6541858@1|v:sim_37996469@10", box(0.5, "Golf Monthly club fitter", [["Joe ", 0], ["Ferguson", 1]]))
SH((237, "same"), "v:sim_6541674@6", box(0.6, "P7TW 6-iron vs P790 7-iron", [["Both at ", 0], ["30.5\u00b0", 1]]))
SH(238, "v:bag_8065880@2", *BARS(0.2, [["Ball speed ", 0], ["(mph)", 1]], "Joe Ferguson, Golf Monthly", ["P7TW blade", "P790 hollow"], [129.5, 129.7], 0, "{:.1f}", vmax=135))
SH(239, "v:green_38053408@8", *dimtitle(0.5, "Joe Ferguson", "A demanding iron\nteaches you", main_size=56))
SH(241, "v:walk_37995792@0.3", *dimtitle(0.4, "", "Both tribes have been sold something", main_size=50))
SH(242, "v:aerial_6573413@1")
SH(243, "v:bunker_13671326@5", LL(0.5, "Shot Scope via MyGolfSpy", "Approaches from 50+ yards"))
SH(244, "v:bag_6573570@6", *BARS(0.2, [["Approach shots ", 0], ["missed short", 1]], "Shot Scope data via MyGolfSpy", ["Scratch", "10 hcp", "15 hcp", "25 hcp"], [25, 42, 54, 69], 3, "{:.0f}", unit="%", vmax=80))
SH(246, "v:green_38025676@4", box(0.5, "Every level", [["Long only ", 0], ["4\u20136%", 1], [" of the time", 0]]))
SH(247, "v:putt_6573629@4")
SH(248, "v:putt_6573636@1")
SH(249, "v:bunker_6256768@0.3")
SH(250, "v:aerial_32742703@1|v:bunker_38025622@2")
SH(251, "v:bunker_37996255@10", *CNT(0.5, "Greenside sand & water in front", 72, suffix="%"))
SH(252, "v:bunker_6256763@8")
SH(253, "v:bunker_6101751@1")
# ---------------- VERDICT ----------------
SH(254, "v:sunset_6256819@1", *dimtitle(0.5, "The honest verdict", "Match the iron to the strike", main_size=56), trans="dissolve")
SH(255, "v:ballslow_6573534@1", LL(0.5, "Strikes spread, misses short", "Play a cavity back"))
SH(256, "v:range_6573540@4")
SH(257, "v:indoor_6573613@4", LL(0.5, "Ask your fitter", "High-launch, extra-loft versions"))
SH(258, "v:sim_6573584@5", LL(0.5, "Golf Magazine on Ping's G430", "Let the head do the work"))
SH(259, "v:range_6542255@9")
SH(260, "v:green_6541844@1")
SH(261, "v:ballslow_6573611@1", LL(0.5, "Single digit to low double digit", "The players cavity back"))
SH((262, "ping"), "p:snedeker_01", LL(0.4, "Won with Ping's i240", "Brandt Snedeker"))
SH(263, "v:sim_9208366@8", box(0.5, "Players cavity back", [["Compact head, ", 0], ["safety net", 1]]))
SH(264, "v:indoor_33511561@6", LL(0.5, "Centre strikes, need height control", "The blade earns its place"))
SH((265, "bud"), "p:cauley_01|v:bag_6573835", LLP(0.4, "Titleist 620 MB", "Bud Cauley"))
SH(266, "v:putt_37996471@0.5")
SH(267, "v:range_6573612@6", *dimtitle(0.4, "", "One great range session\nis not a season", main_size=52))
SH(269, "v:walk_9362375@1")
SH(270, "v:bag_6573573@4", *CNT(0.6, "2026 winners using mixed sets", 28, sub="15 with a forgiving 4-iron only"))
SH(271, "p:morikawa_01", LL(0.4, "P730 blades + P7CB", "Collin Morikawa"))
SH(272, "p:fitzpatrick_01|v:bag_9362182", LLP(0.4, "13-year-old Ping S55s + i210 4-iron", "Matt Fitzpatrick"))
SH(273, "p:masters_04|p:masters_05|v:aerial_12944872@14")
SH(274, "p:tiger_08", LL(0.4, "Augusta, 1997", "The original split set"))
SH(275, "v:sunset_6256823@1", *dimtitle(0.5, "", "Forgiveness where you need it,\nprecision where you can use it", main_size=46))
# ---------------- HOW TO KNOW ----------------
SH(277, "v:range_6573616@6")
SH(278, "d:strike_tight", n=40)
SH(280, "d:strike_spread", n=40)
SH(281, "v:range_6541467@5", LL(0.5, "On a launch monitor", "Best strike vs worst strike"))
SH(283, "p:irons_05|v:bag_6573574@4", LL(0.5, "Still legal for amateurs (USGA)", "Pre-April 1990 Ping Eye 2"))
# ---------------- FINAL TWIST ----------------
SH(284, "v:aerial_30781370@8", *dimtitle(0.3, "", "The final twist", main_size=56), trans="dissolve")
SH(285, "p:tiger_07", LL(0.5, "His famous stinger", "Tiger Woods"))
SH(286, "p:irons_06|v:sim_6573580@3", box(0.6, "Borrowed from Earl Woods", [["A ", 0], ["Ping Eye 2", 1], [" 1-iron", 0]]))
SH(287, "p:tiger_13", *dimtitle(0.5, "", "The greatest blade player\nlearned on a cavity back", main_size=48))
SH(288, "v:walk_6541464@6")
SH(289, "v:workshop_35687470@10|v:workshop_11903829@3")
SH(290, "v:aerial_31746930@10")
SH(291, "v:forge_5846389@14|v:forge_5846396@1", trans="dissolve")
SH(292, "v:cast_5121751@1")
SH(293, "v:ballslow_6573568@6")
SH(294, "v:sunset_6256819@8|v:sunset_9362119@2", *dimtitle(0.8, "", "Choose the iron that matches\nyour strike, not your ego", main_size=46))
SH(295, "v:green_38053408@12|v:putt_37996470@12")
SH(296, "v:bag_6573572@11|v:sim_9362181@10")
SH(298, "v:aerial_38109206@2", fade_out=1.5)

# ---------------- assemble ----------------
DUR = {l.split()[0]: float(l.split()[1]) for l in open(f"{ROOT}/render/durations.txt") if l.strip()}
DIM = {}
for l in open(f"{ROOT}/render/dims.txt"):
    q = l.split()
    if len(q) == 2:
        w, h = q[1].split("x")[:2]; DIM[q[0]] = (int(w), int(h))
OKV = lambda k: k in DIM and DIM[k][0] > DIM[k][1] and DIM[k][0] >= 1280
GROUP = {"golf": ["range", "sim", "bag", "ballslow", "indoor", "putt", "green", "bunker", "walk", "aerial", "sunset"],
         "make": ["forge", "cast", "workshop"], "court": ["court"], "phoenix": ["phoenix"], "tennis": ["tennis"]}
CAT2G = {c: g for g, cs in GROUP.items() for c in cs}
NEAR = {"range": ["ballslow", "sim", "indoor", "walk"], "sim": ["indoor", "bag", "ballslow", "range"], "bag": ["sim", "indoor", "walk", "putt"],
        "ballslow": ["range", "sim", "bunker"], "indoor": ["sim", "bag", "range"], "putt": ["green", "bag", "walk"],
        "green": ["putt", "aerial", "bunker", "sunset"], "bunker": ["green", "aerial", "ballslow"], "walk": ["green", "bag", "range", "aerial"],
        "aerial": ["sunset", "green", "bunker"], "sunset": ["aerial", "green", "walk"], "forge": ["cast", "workshop"], "cast": ["forge", "workshop"],
        "workshop": ["forge", "cast"], "court": ["aerial", "sunset"], "phoenix": ["aerial"], "tennis": ["sim"]}
used = set()


def auto_video(cat, need):
    for c in [cat] + NEAR.get(cat, []) + GROUP.get(CAT2G.get(cat, "golf"), []):
        pool = sorted((k for k in DUR if k.startswith(c + "_") and k not in used and k not in EXCLUDE and OKV(k)), key=lambda k: -DUR[k])
        good = [k for k in pool if DUR[k] >= need * 0.55] or pool
        if good:
            k = good[0]
            return {"type": "video", "src": f"{ROOT}/stock_pexels/{k}.mp4", "ss": min(1.0, max(0.0, DUR[k] - need - 0.2)), "key": k}
    return None


def pick(spec, need):
    alts = spec.split("|"); firstcat = None
    for alt in alts:
        r = resolve(alt)
        if alt.startswith("v:") and firstcat is None: firstcat = alt[2:].split("_")[0]
        if r and r["key"] not in used and (r["type"] != "video" or OKV(r["key"])):
            if r["type"] == "video" and DUR.get(r["key"], 99) - r["ss"] < need * 0.45:
                r["ss"] = max(0.0, DUR[r["key"]] - need - 0.2)
            return r
    if firstcat: return auto_video(firstcat, need)
    return None


anchors = [T(s["anchor"]) for s in S]
WSTART = sorted(w[0] for w in WORDS)
SSTART = sorted(x["start"] for x in SENT)
plan = []
for i, s in enumerate(S):
    st = anchors[i]; en = anchors[i + 1] if i + 1 < len(S) else END
    r = pick(s["srcspec"], en - st)
    if r and r["type"] == "photo" and 7.0 < en - st < 9.6 and i + 1 < len(S):
        en = st + 6.9; anchors[i + 1] = en
    if r is None:
        if plan: plan[-1]["en"] = en; WARN.append(f"shot @{st:.1f} merged into previous ({s['srcspec']})")
        continue
    used.add(r["key"])
    plan.append({"s": s, "r": r, "st": st, "en": en})
    if r["type"] == "photo" and en - st > 7.0:
        cands = [x - 0.12 for x in SSTART if st + 3.0 <= x - 0.12 <= st + 6.8] or [x - 0.05 for x in WSTART if st + 4.0 <= x - 0.05 <= st + 6.8]
        cands = [c for c in cands if en - c >= 2.5]
        cut = max(cands) if cands else st + 6.5
        plan[-1]["en"] = cut
        cat = s.get("then", "sim")
        r2 = auto_video(cat, en - cut)
        used.add(r2["key"])
        plan.append({"s": {"srcspec": "", "ov": []}, "r": r2, "st": cut, "en": en})

edl, problems = [], []
for i, p_ in enumerate(plan):
    s, r, st, en = p_["s"], p_["r"], p_["st"], p_["en"]
    shot = {"id": i, "start": round(st, 3), "end": round(en, 3), **{k: v for k, v in r.items() if k != "key"}, "asset": r["key"]}
    for k in ("trans", "fade_in", "fade_out", "blur", "kb", "focus"):
        if k in s: shot[k] = s[k]
    if r["type"] == "diagram": shot["n"] = s.get("n", 45)
    dur = en - st
    ova = s.get("anchor_ov", {}).get("ov_at")
    ovs = []
    for j, o in enumerate(s["ov"]):
        at = o["at_a"]
        if at is None and ova: at = T(ova[min(j, len(ova) - 1)][0]) - st + 0.1
        at = max(0.0, at or 0.0)
        if at > dur - 1.5: problems.append(f"shot {i} @{st:.1f}: overlay {o['kind']} starts too late ({at:.1f}/{dur:.1f})"); continue
        until = o["until_a"] if o["until_a"] is not None else dur - 0.35
        args = dict(o["args"])
        if args.pop("person", None) and r["type"] != "photo":
            ovs.append({"kind": "box", "at": round(at, 3), "until": round(min(until, dur - 0.2), 3), "args": {"kicker": args["main"], "parts": [[args["kicker"], 1]]}}); continue
        o = dict(o, args=args)
        ovs.append({"kind": o["kind"], "at": round(at, 3), "until": round(min(until, dur - 0.2), 3), "args": o["args"]})
    if ovs: shot["overlays"] = ovs
    if r["type"] == "photo" and dur > 7.05: problems.append(f"shot {i} @{st:.1f}: still {dur:.1f}s > 7s")
    if dur < 1.2: problems.append(f"shot {i} @{st:.1f}: very short {dur:.2f}s")
    edl.append(shot)
json.dump(edl, open(sys.argv[2], "w"), indent=1)
kinds = {}
for e in edl: kinds[e["type"]] = kinds.get(e["type"], 0) + (e["end"] - e["start"])
tot = sum(kinds.values())
print(len(edl), "shots;", {k: f"{v / tot * 100:.0f}%" for k, v in kinds.items()}, f"covered {tot:.1f}s", "unused clips:", len([k for k in DUR if k not in used and k not in EXCLUDE]))
print("\n".join(problems + WARN) or "no problems")
