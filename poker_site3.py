from flask import Flask, request, render_template_string
from collections import Counter
from itertools import combinations
from math import comb

app = Flask(__name__)

# ======================
# 169 STARTKAARTEN
# ======================
hand_rank = {
    # Pocket pairs
    "AA":30,"KK":29,"QQ":28,"JJ":27,"TT":26,"99":25,"88":24,"77":23,"66":22,"55":21,"44":20,"33":19,"22":18,
    # Suited hands
    "AKs":29,"AQs":28,"AJs":27,"ATs":26,"A9s":25,"A8s":24,"A7s":23,"A6s":22,"A5s":21,"A4s":20,"A3s":19,"A2s":18,
    "KQs":27,"KJs":26,"KTs":25,"K9s":24,"K8s":23,"K7s":22,"K6s":21,"K5s":20,"K4s":19,"K3s":18,"K2s":17,
    "QJs":25,"QTs":24,"Q9s":23,"Q8s":22,"Q7s":21,"Q6s":20,"Q5s":19,"Q4s":18,"Q3s":17,"Q2s":16,
    "JTs":23,"J9s":22,"J8s":21,"J7s":20,"J6s":19,"J5s":18,"J4s":17,"J3s":16,"J2s":15,
    "T9s":21,"T8s":20,"T7s":19,"T6s":18,"T5s":17,"T4s":16,"T3s":15,"T2s":14,
    "98s":19,"97s":18,"96s":17,"95s":16,"94s":15,"93s":14,"92s":13,
    "87s":17,"86s":16,"85s":15,"84s":14,"83s":13,"82s":12,
    "76s":15,"75s":14,"74s":13,"73s":12,"72s":11,
    "65s":13,"64s":12,"63s":11,"62s":10,
    "54s":11,"53s":10,"52s":9,
    "43s":9,"42s":8,
    "32s":7,
    # Offsuit hands
    "AKo":28,"AQo":27,"AJo":26,"ATo":25,"A9o":24,"A8o":23,"A7o":22,"A6o":21,"A5o":20,"A4o":19,"A3o":18,"A2o":17,
    "KQo":26,"KJo":25,"KTo":24,"K9o":23,"K8o":22,"K7o":21,"K6o":20,"K5o":19,"K4o":18,"K3o":17,"K2o":16,
    "QJo":24,"QTo":23,"Q9o":22,"Q8o":21,"Q7o":20,"Q6o":19,"Q5o":18,"Q4o":17,"Q3o":16,"Q2o":15,
    "JTo":22,"J9o":21,"J8o":20,"J7o":19,"J6o":18,"J5o":17,"J4o":16,"J3o":15,"J2o":14,
    "T9o":20,"T8o":19,"T7o":18,"T6o":17,"T5o":16,"T4o":15,"T3o":14,"T2o":13,
    "98o":18,"97o":17,"96o":16,"95o":15,"94o":14,"93o":13,"92o":12,
    "87o":16,"86o":15,"85o":14,"84o":13,"83o":12,"82o":11,
    "76o":14,"75o":13,"74o":12,"73o":11,"72o":10,
    "65o":12,"64o":11,"63o":10,"62o":9,
    "54o":10,"53o":9,"52o":8,
    "43o":8,"42o":7,
    "32o":6
}

rank_order = "23456789TJQKA"
suits_symbols = {"h":"♥","d":"♦","c":"♣","s":"♠"}
max_rank = 30

# ======================
# Preflop strength
# ======================
def get_preflop_strength(c1, c2):
    r1,s1 = c1
    r2,s2 = c2
    if r1 == r2:
        return hand_rank.get(r1+r2, 15)
    high = max(r1,r2,key=lambda x:rank_order.index(x))
    low  = min(r1,r2,key=lambda x:rank_order.index(x))
    suited = "s" if s1==s2 else "o"
    return hand_rank.get(high+low+suited, 15)

# ======================
# Kansberekening
# ======================
def kans_met_outs(outs):
    if outs <= 0:
        return 0
    return round((outs/47 + ((47-outs)/47)*(outs/46))*100,1)

def kans_met_2outs(outs):
    if outs <= 1:
        return 0
    return round((comb(outs,2)/comb(47,2))*100,1)

# ======================
# Helpers voor straights en flush
# ======================
def flush_needed(hole, flop):
    suits = [s for r,s in hole+flop]
    counts = Counter(suits)
    suit, count = counts.most_common(1)[0]
    remaining = 13 - count
    if remaining == 0 or count>=5:
        return 0,0
    elif remaining == 1:
        return 1,1
    else:
        return remaining, min(2,remaining)

def straight_needed(hole, flop):
    all_ranks = set(rank_order.index(c[0]) for c in hole+flop)
    possible_needed = []
    for start in range(0,10):
        straight_set = set(range(start,start+5))
        missing = straight_set - all_ranks
        if len(missing) > 0 and len(missing) <=2:
            possible_needed.append(len(missing))
    if not possible_needed:
        return 0,0
    min_missing = min(possible_needed)
    if min_missing == 1:
        return 1,0
    else:
        return 2,0

# ======================
# Analyse hand
# ======================
hand_names = [
    "Royal Flush",
    "Straight Flush",
    "Vier-van-een-soort",
    "Full House",
    "Flush",
    "Straight",
    "Drie-van-een-soort",
    "Twee paar",
    "Een paar"
]

def analyse_hand(hole, flop):
    cards = hole + flop
    rc = Counter([c[0] for c in cards])
    sc = Counter([c[1] for c in cards])
    deck = [(r,s) for r in rank_order for s in "hdcs" if (r,s) not in cards]
    results = {}

    # Royal Flush
    outs = 0
    for suit in "hdcs":
        needed = {"T","J","Q","K","A"}
        missing = [r for r in needed if (r,suit) not in cards]
        if len(missing)==1:
            if any((r,suit) in deck for r in missing):
                outs +=1
        elif len(missing)==0:
            outs = 100
    results["Royal Flush"] = kans_met_outs(outs) if outs<100 else 100

    # Straight Flush
    s_needed, _ = straight_needed(hole,flop)
    f_needed, _ = flush_needed(hole,flop)
    if s_needed==0 or f_needed==0:
        results["Straight Flush"] = 0
    else:
        results["Straight Flush"] = kans_met_2outs(min(s_needed,f_needed)) if min(s_needed,f_needed)==2 else kans_met_outs(min(s_needed,f_needed))

    # Vier-van-een-soort
    outs = sum(4-rc[r] for r in rc if rc[r]>=2)
    missing_cards = [4-rc[r] for r in rc if rc[r]>=2]
    if any(v==4 for v in rc.values()):
        results["Vier-van-een-soort"] = 100
    elif any(v==3 for v in rc.values()):
        results["Vier-van-een-soort"] = kans_met_outs(1)
    elif sum(missing_cards)>=2:
        results["Vier-van-een-soort"] = kans_met_2outs(sum(missing_cards))
    else:
        results["Vier-van-een-soort"] = 0

    # Full House
    trips = [r for r,v in rc.items() if v==3]
    pairs = [r for r,v in rc.items() if v==2]
    outs = 0
    for r in trips+pairs:
        outs += sum(1 for c in deck if c[0]==r)
    results["Full House"] = kans_met_outs(outs) if outs>0 else 0

    # Flush
    f_needed, f_needed2 = flush_needed(hole,flop)
    if f_needed==0:
        results["Flush"] = 0
    elif f_needed==1:
        results["Flush"] = kans_met_outs(1)
    elif f_needed==2:
        results["Flush"] = kans_met_2outs(2)

    # Straight
    s_needed,_ = straight_needed(hole,flop)
    if s_needed==0:
        results["Straight"] = 0
    elif s_needed==1:
        results["Straight"] = kans_met_outs(1)
    elif s_needed==2:
        results["Straight"] = kans_met_2outs(2)

    # Drie-van-een-soort
    outs = sum(3-rc[r] for r,v in rc.items() if v==2)
    if any(v>=3 for v in rc.values()):
        results["Drie-van-een-soort"] = 100
    else:
        results["Drie-van-een-soort"] = kans_met_outs(outs) if outs>0 else 0

    # Twee paar
    pair_count = sum(1 for v in rc.values() if v==2)
    outs = sum(2-rc[r] for r,v in rc.items() if v==1)
    results["Twee paar"] = 100 if pair_count>=2 else (kans_met_2outs(outs) if outs>=2 else kans_met_outs(outs))

    # Een paar
    outs = sum(2-rc[r] for r,v in rc.items() if v==1)
    results["Een paar"] = 100 if any(v>=2 for v in rc.values()) else kans_met_outs(outs)

    return results

# ======================
# HTML
# ======================
HTML = """
<!doctype html>
<html>
<head>
<title>Poker Tool</title>
<style>
body { background:#0f172a; color:white; font-family:Arial; display:flex; justify-content:center; }
.container { width:650px; background:#020617; padding:25px; border-radius:12px; }
h2 { margin-top:25px; }
.bar { display:flex; margin:10px 0 }
.block { width:16px; height:16px; margin:1px; background:#334155 }
.active { background:#22c55e }
button { padding:8px 14px; background:#16a34a; border:none; color:white; border-radius:6px; cursor:pointer }
button:hover { background:#22c55e }
select { font-size:16px; margin:4px }
</style>
</head>
<body>
<div class="container">

<h2>Preflop</h2>
<form method="post">
{% for n in [1,2] %}
<select name="r{{n}}">
{% for r in ranks %}
<option value="{{r}}" {% if request.form.get('r'+n|string)==r %}selected{% endif %}>{{r}}</option>
{% endfor %}
</select>
<select name="s{{n}}">
{% for s,v in suits_symbols.items() %}
<option value="{{s}}" {% if request.form.get('s'+n|string)==s %}selected{% endif %}>{{v}}</option>
{% endfor %}
</select>
{% endfor %}
<button type="submit">Check</button>

{% if strength %}
<p><strong>Jouw preflop kaarten:</strong> {{r1}}{{suits_symbols[s1]}}, {{r2}}{{suits_symbols[s2]}}</p>
<div class="bar">
{% for i in range(30) %}
<div class="block {% if i < strength %}active{% endif %}"></div>
{% endfor %}
</div>
{% endif %}

<h2>Flop</h2>
{% for n in [1,2,3] %}
<select name="fr{{n}}">
{% for r in ranks %}
<option value="{{r}}" {% if request.form.get('fr'+n|string)==r %}selected{% endif %}>{{r}}</option>
{% endfor %}
</select>
<select name="fs{{n}}">
{% for s,v in suits_symbols.items() %}
<option value="{{s}}" {% if request.form.get('fs'+n|string)==s %}selected{% endif %}>{{v}}</option>
{% endfor %}
</select>
{% endfor %}
<button type="submit">Bereken flop</button>
</form>

{% if results %}
<h2>Flop resultaten</h2>
<p><strong>Jouw kaarten:</strong> {{r1}}{{suits_symbols[s1]}}, {{r2}}{{suits_symbols[s2]}}</p>
<p><strong>Flop kaarten:</strong> {{fr1}}{{suits_symbols[fs1]}}, {{fr2}}{{suits_symbols[fs2]}}, {{fr3}}{{suits_symbols[fs3]}}</p>
{% for h,k in results.items() %}
<p><strong>{{h}}</strong>: {{k}}%</p>
{% endfor %}
{% endif %}

</div>
</body>
</html>
"""

# ======================
# ROUTE
# ======================
@app.route("/", methods=["GET","POST"])
def index():
    strength = None
    results = None
    r1 = r2 = s1 = s2 = fr1 = fr2 = fr3 = fs1 = fs2 = fs3 = None

    if request.method=="POST":
        r1 = request.form.get("r1")
        s1 = request.form.get("s1")
        r2 = request.form.get("r2")
        s2 = request.form.get("s2")
        fr1 = request.form.get("fr1")
        fs1 = request.form.get("fs1")
        fr2 = request.form.get("fr2")
        fs2 = request.form.get("fs2")
        fr3 = request.form.get("fr3")
        fs3 = request.form.get("fs3")

        if r1 and s1 and r2 and s2:
            hole = [(r1, s1), (r2, s2)]
            strength = get_preflop_strength(*hole)
        else:
            hole = None

        if hole and fr1 and fs1 and fr2 and fs2 and fr3 and fs3:
            flop = [(fr1, fs1), (fr2, fs2), (fr3, fs3)]
            results = analyse_hand(hole, flop)

    return render_template_string(HTML, strength=strength, results=results, ranks=list("AKQJT98765432"),
                                  r1=r1, s1=s1, r2=r2, s2=s2,
                                  fr1=fr1, fs1=fs1, fr2=fr2, fs2=fs2, fr3=fr3, fs3=fs3,
                                  suits_symbols=suits_symbols)

if __name__ == "__main__":
    app.run(debug=True)
