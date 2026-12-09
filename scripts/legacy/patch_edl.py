p = 'edl_build.py'; s = open(p).read()
Q1, Q2 = chr(92) + 'u201c', chr(92) + 'u201d'
R = [
('SH(4, "v:workshop_5967509@0.3", LL(0.3, "The engineer", "Karsten Solheim"))',
 'SH(4, "v:workshop_5967509@0.3", box(0.3, "The engineer", [["Karsten ", 0], ["Solheim", 1]]))'),
('SH(7, "p:depression_01|p:depression_02|v:workshop_5846664")\n', 'SH(7, "v:workshop_37655310@3", LL(0.3, "A shoemaker\'s son", "The family trade"))\n'),
('SH((7, "family"), "v:workshop_37655310@3", LL(0.3, "A shoemaker\'s son", "The family shoe shop"))\n', ''),
('anchor_ov={"ov_at": [(17,), (17,)]})', 'anchor_ov={"ov_at": [((16, "named"),), ((16, "named"),)]})'),
(f'LL(0.5, "Mizuno tour rep Jeff Cook", "{Q1}The least amount of offset{Q2}")', f'box(0.5, "Mizuno tour rep Jeff Cook", [["{Q1}The least amount of ", 0], ["offset{Q2}", 1]])'),
('LL(0.5, "1998", "Titleist sends Larry Bobka")', 'box(0.5, "1998", [["Titleist sends ", 0], ["Larry Bobka", 1]])'),
(f'LL(0.5, "Commissioner Deane Beman", "{Q1}Protecting the game{Q2}")', f'box(0.5, "Commissioner Deane Beman", [["{Q1}Protecting ", 0], ["the game{Q2}", 1]])'),
(f'"p:mccarron_01|p:mickelson_03", *([LL(0.4, "Scott McCarron", "{Q1}It\'s cheating{Q2}")] if True else [])', f'"p:mccarron_01|v:bag_9362183", LLP(0.4, "{Q1}It\'s cheating{Q2}", "Scott McCarron")'),
('"p:watson_01|v:green_7901373@10", LL(0.4, "8-time major winner", "Tom Watson")', '"p:watson_01|v:bag_6573575", LLP(0.4, "8-time major winner", "Tom Watson")'),
('"p:gotterup_01|v:range_6541858", LL(0.4,', '"p:gotterup_01|v:bag_6573582", LLP(0.4,'),
('"p:rose_01|v:sim_37995800", LL(0.4,', '"p:rose_01|v:bag_6573585", LLP(0.4,'),
('anchor_ov={"ov_at": [(177,), (177,)]})', 'anchor_ov={"ov_at": [((176, "remember"),), ((176, "remember"),)]})'),
('LL(0.5, "Golf Monthly club fitter", "Joe Ferguson")', 'box(0.5, "Golf Monthly club fitter", [["Joe ", 0], ["Ferguson", 1]])'),
('"p:cauley_01|v:green_38025719@6", LL(0.4,', '"p:cauley_01|v:bag_6573835", LLP(0.4,'),
('"p:fitzpatrick_01|v:sim_38053420@6", LL(0.4,', '"p:fitzpatrick_01|v:bag_9362182", LLP(0.4,'),
('def LOC(', 'def LLP(at, kicker, name, until=None):\n    return O("ll", at, until, kicker=kicker, main=name, person=True)\n\n\ndef LOC('),
('''        until = o["until_a"] if o["until_a"] is not None else dur - 0.35
        ovs.append({"kind": o["kind"],''', '''        until = o["until_a"] if o["until_a"] is not None else dur - 0.35
        args = dict(o["args"])
        if args.pop("person", None) and r["type"] != "photo":
            ovs.append({"kind": "box", "at": round(at, 3), "until": round(min(until, dur - 0.2), 3), "args": {"kicker": args["main"], "parts": [[args["kicker"], 1]]}}); continue
        o = dict(o, args=args)
        ovs.append({"kind": o["kind"],'''),
('''    r = pick(s["srcspec"], en - st)''', '''    r = pick(s["srcspec"], en - st)
    if r and r["type"] == "photo" and 7.0 < en - st < 9.6 and i + 1 < len(S):
        en = st + 6.9; anchors[i + 1] = en'''),
('''        cut = max(cands) if cands else st + 6.5''', '''        cands = [c for c in cands if en - c >= 2.5]
        cut = max(cands) if cands else st + 6.5'''),
]
for a, b in R:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(p, 'w').write(s)
print("patched")
