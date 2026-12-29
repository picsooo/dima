#!/usr/bin/env python3
"""Génère le site Dima Machinery dans ../public
   Contenus : machines.json (catalogue), textes.py (présentations), fiches.json (données techniques), config.json (coordonnées)
   Lancer : python3 build.py && node pack.js"""
import json,os,re,html,hashlib,glob,unicodedata,datetime
from urllib.parse import quote
import textes
os.chdir(os.path.dirname(os.path.abspath(__file__)))
P="../public";D=json.load(open("machines.json"));CF=json.load(open("config.json"));FI=json.load(open("fiches.json"))
LN={l["i"]:l for l in D["l"]};M={x["i"]:x for x in D["m"]};O=[x["i"] for x in D["m"]]
slug=lambda t:re.sub(r"[^a-z0-9]+","-",unicodedata.normalize("NFD",t.lower()).encode("ascii","ignore").decode()).strip("-")
SL_={}
for x in D["m"]:SL_["m-"+x["i"]]=x["u6"]=slug(x["n"])
for x in D["s"]:SL_["s-"+x["i"]]="secteur-"+slug(x["n"])
for x in D["l"]:SL_["l-"+x["i"]]="ligne-"+slug(x["n"])
assert len(set(SL_.values()))==len(SL_)
HD={f[:-5] for f in os.listdir(P+"/a/hd")}
VW={i:[v for v in(i,i+"-2",i+"-3") if v in HD] for i in M}
PDF=lambda i:os.path.exists(f"{P}/fiches/{M[i]['u6']}.pdf")
SITE=CF["domaine"];ANNEE=datetime.date.today().year
for f in glob.glob(P+"/*.html"):os.remove(f)
A="a/"
im=lambda i,a="",x="":f'<img src="a/m/{i}.webp" alt="{a}" loading="lazy" draggable="false"{x}>'
ph=lambda f,a="",x="":f'<img src="a/p/{f}.webp" alt="{a}" loading="lazy" draggable="false"{x}>'
tl=lambda n:f'<a href="tel:+213{n[1:]}">{n[:4]} {n[4:6]} {n[6:8]} {n[8:]}</a>'
ma=lambda m:f'<a href="mailto:{m}">{m}</a>'
TEL,TE2=map(tl,CF["telephones"]);ML,ML2=map(ma,CF["emails"]);ADR="Groupe de propriétés n° 361, section 03, partie n° 17, Khraicia, Alger"
N=[("machines.html","Machines"),("index.html#secteurs","Secteurs"),("index.html#ligne","Lignes"),("entreprise.html","Entreprise"),("entreprise.html#sav","Après-vente")]
import subprocess
VER=hashlib.md5((open("src/style.css").read()+open("src/site.js").read()+open("src/base.js").read()+open("src/protect.js").read()+json.dumps(D)).encode()).hexdigest()[:8]
META={"index":("Dima Machinery : machines agroalimentaires en Algérie","Vente, installation et entretien de machines agroalimentaires en Algérie : conditionnement, mise en bouteille, process lait, fromage et sauces. Opack, Sezmak, STK Makina."),
"machines":("Nos machines","Le catalogue Dima Machinery : %d machines de conditionnement, de mise en bouteille et de process pour l'agroalimentaire, à l'unité ou en ligne complète."%len(O)),
"entreprise":("L'entreprise et le service après-vente","Dima Machinery conseille, installe, forme les opérateurs et assure l'après-vente et les pièces de rechange partout où ses machines tournent."),
"contact":("Contact et demande de devis","Demandez un devis pour une machine ou une ligne complète. Dima Machinery, Khraicia, Alger."),
"404":("Page introuvable","Cette page n'existe pas ou a été déplacée.")}
for x in D["m"]:META["m-"+x["i"]]=(x["n"]+(" "+x["b"] if x["b"]!="Nouvel arrivage" else ""),x["t"]+" Fiche technique et devis chez Dima Machinery, Alger.")
for x in D["s"]:META["s-"+x["i"]]=("Machines pour "+x["n"].lower(),x["t"]+" Machines, installation et après-vente en Algérie.")
for x in D["l"]:META["l-"+x["i"]]=("Ligne de production "+x["n"].lower(),x["t"]+" Ligne complète en %d étapes, installée en Algérie par Dima Machinery."%len(x["s"]))
PAGES=[]
def lien(h):return re.sub(r'(["\'])([msl]-[a-z0-9-]+)\.html',lambda m:m[1]+SL_[m[2]]+".html" if m[2] in SL_ else m[0],h)
def page(name,body,on="",end=True,ld=None,cls=""):
    t,de=META[name];fic=SL_.get(name,name)+".html";url=SITE+"/"+("" if name=="index" else fic)
    ti=t if name=="index" else t+" | Dima Machinery";q=lambda v:html.escape(v,quote=True)
    if name!="404":PAGES.append(url)
    nav="".join(f'<a href="{a}"{" class=on" if a==on else ""}>{x}</a>' for a,x in N)
    e=f'<section class="end"><div class="w"><h2>On parle de votre ligne ?</h2><a class="bt" href="contact.html">Demander un devis</a></div><img src="a/hd/bouchonneuse.webp" alt="" loading="lazy" draggable="false"></section>' if end else ""
    j="".join(f'<script type="application/ld+json">{json.dumps(o,ensure_ascii=False)}</script>' for o in (ld or []))
    h=f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{q(ti)}</title><meta name="description" content="{q(de)}">{'<meta name="robots" content="noindex"><base href="/">' if name=="404" else f'<link rel="canonical" href="{url}">'}<meta property="og:type" content="website"><meta property="og:site_name" content="Dima Machinery"><meta property="og:locale" content="fr_DZ"><meta property="og:title" content="{q(t)}"><meta property="og:description" content="{q(de)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/a/partage.jpg"><meta name="theme-color" content="#ffffff"><link rel="icon" href="a/fav.png"><link rel="preload" href="a/mona.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="a/style.css?v={VER}">{j}</head><body{f' class="{cls}"' if cls else ""}><header><div class="w"><a class="lg" href="./"><img src="a/logo.webp" alt="Dima Machinery"></a><nav>{nav}<a class="mo" href="contact.html">Contact</a></nav><button class="sb">Ma sélection<b>0</b></button><button class="bg" aria-expanded="false">Menu</button><a class="bt" href="contact.html">Demander un devis</a></div></header><main>{body}</main>{e}<footer><div class="w"><div><img src="a/logo.webp" alt="Dima Machinery"><p>Votre partenaire en solutions agroalimentaires.</p><p style="margin-top:14px">{ADR}</p><p style="margin-top:14px">© {ANNEE} EURL Dima Machinery</p></div><ul>{"".join(f'<li><a href="{a}">{x}</a></li>' for a,x in N)}<li><a href="entreprise.html#recrutement">Recrutement</a></li></ul><ul>{"".join(f'<li><a href="s-{x["i"]}.html">{x["n"]}</a></li>' for x in D["s"])}</ul><ul><li>{TEL}</li><li>{TE2}</li><li>{ML}</li><li>{ML2}</li><li><a href="https://www.facebook.com/EURL-DIMA-Machinery-112404353458104/" rel="noopener" target="_blank">Facebook</a></li></ul></div><div class="w sig"><a href="https://www.webminds.dz" target="_blank" rel="noopener">Développé par Webminds</a></div></footer><a class="wa" href="https://wa.me/{CF["whatsapp"]}" target="_blank" rel="noopener">WhatsApp</a><script src="a/site.js?v={VER}"></script></body></html>'''
    h=re.sub(r" ([:?])(?=[ <])","\u00a0\\1",h) if False else h
    a,b_=h.split("<body",1);b_=re.sub(r" ([:?])(?=[ <])","\u00a0\\1",b_)
    open(f"{P}/{fic}","w").write(lien(a+"<body"+b_))

low=lambda t:t[0].lower()+t[1:]
W2={"qz-maxi":3,"qz-midi":2,"vis":2,"qt":2,"lineaire":2,"separateur":2,"pasteurisateur":2,"monobloc":2,"etiqueteuse":2,"fondu-ligne":2,"compresseur":3,"sauces":3}
def card(i,w=0):
    x=M[i];q=" ".join([x["n"],x["b"],D["c"][x["c"]],x["t"]]+x["u"]+x["p"])
    return f'<article class="mc{" x%d"%w if w else ""}" data-q="{q}"><a href="m-{i}.html"><div class="im{" b" if x["c"] in ("sauc","air") else ""}">{im(i,x["n"])}</div><div class="t"><h3><span>{x["n"]}</span></h3><small>{x["b"]}</small><p>{x["t"]}</p></div></a><button class="ad" data-ad="{i}">Ajouter</button></article>'
STP=[("Étude de votre produit","Produit, cadence, emballage : nous partons de vos besoins."),("Choix des machines","Une machine seule ou une ligne complète, chez nos fabricants partenaires."),("Installation","Nos ingénieurs montent et mettent en service sur votre site."),("Formation","Vos opérateurs apprennent à conduire et à entretenir la machine."),("Suivi et pièces","Assistance en ligne et sur site, pièces de rechange disponibles.")]
stp='<ol class="et">'+"".join(f"<li><h3>{a}</h3>{b}</li>" for a,b in STP)+"</ol>"
sav=f'''<section class="sv" id="sav"><div class="in"><h2>Votre ligne ne doit pas attendre</h2><dl><div><dt>Consommables</dt><dd>Quelques heures</dd></div><div><dt>Autres pièces</dt><dd>Quelques jours</dd></div><div><dt>Assistance</dt><dd>En ligne et sur site</dd></div><div><dt>Opérateurs</dt><dd>Formés par nous</dd></div></dl><a class="bt" href="contact.html">Demander une intervention</a></div>{ph("tech","Technicien sur une installation inox")}</section>'''
salon=f'''<section class="sec"><div class="w"><div class="sl"><div class="a">{ph("fb010","Le stand Dima Machinery au salon")}</div><div class="tx"><h2>Les machines se jugent sur place</h2><p>Retrouvez-nous au Djazagro à Alger, avec les équipements Opack, Sezmak et STK Makina en exposition.</p></div><div class="d">{ph("fb066","Machine de conditionnement exposée")}{ph("fb050","Visiteurs sur le stand")}</div></div></div></section>'''
SL=[("bouteille","monobloc","Mise en bouteille","Remplir, boucher, étiqueter","Le monobloc remplit et bouche vos bouteilles sur une seule machine.","machines.html#bout","Voir la mise en bouteille"),
("sauce","sauces","Sauces","Une cuisine à l'échelle de l'usine","Cuves, mélange et commande réunis dans un seul ensemble.","m-sauces.html","Voir le process sauces"),
("pot","lineaire","Conditionnement","Du produit au pot fermé","Thermoformeuses, operculeuses, remplisseuses : adaptées à votre emballage.","machines.html#cond","Voir le conditionnement"),
("lait","pasteurisateur","Process laitier","Du lait cru au produit fini","Stockage, séparation, pasteurisation, homogénéisation.","machines.html#lait","Voir le process lait"),
("from","cuiseur","Fromage","Du caillé au fromage emballé","Gouda, mozzarella, fromage fondu : cuves, cuiseurs et formatrices.","machines.html#from","Voir le process fromage")]
src=lambda i:("a/hd/" if i in HD else "a/m/")+i+".webp"
hero='<section class="ac" aria-label="Nos métiers">'+"".join(f'<div class="pn {c}{" on" if k==0 else ""}" aria-label="{n}"><span class="vl">{n}</span><div class="pc"><{"h1" if k==0 else "h2"} class="h">{t}</{"h1" if k==0 else "h2"}><p>{p}</p><div><a class="bt k" href="{h}">{b}</a><a class="bt o" href="contact.html">Demander un devis</a></div></div><img class="mch" src="{src(i)}" alt="{M[i]["n"]}" draggable="false"></div>' for k,(c,i,n,t,p,h,b) in enumerate(SL))+'</section><div class="hb"><i><b></b></i><button>Pause</button></div>'
# plongée dans la machine : x,y en fraction de l'image, z = zoom
PL=[(.5,.5,1,"Entrez dans la machine","Le monobloc full automatique, vu de près. Défilez pour suivre le trajet de la bouteille."),
(.075,.44,2.5,"L'arrivée","Une soufflerie pousse les bouteilles vides sur le convoyeur d'entrée."),
(.33,.2,2.3,"Les bouchons montent","L'élévateur prend les bouchons dans la trémie et les amène au-dessus de la machine."),
(.55,.46,2.7,"Le remplissage","Le carrousel remplit les bouteilles derrière un carter vitré."),
(.785,.44,3,"La commande","Écran tactile et boutons de marche au même endroit, côté opérateur."),
(.9,.6,2.4,"La sortie","Les bouteilles bouchées partent sur le convoyeur, prêtes à étiqueter.")]
plong='<section class="pz" aria-label="Le monobloc en détail"><div class="ps6"><div class="cam"><img src="a/hd/monobloc.webp" alt="Monobloc full automatique Sezmak" draggable="false"></div><div class="cap">'+"".join(f'<div class="cp{" on" if k==0 else ""}" data-x="{x}" data-y="{y}" data-z="{z}"><h2>{t}</h2><p>{p}</p>{"""<a class="bt" href="m-monobloc.html">Voir la fiche</a>""" if k==5 else ""}</div>' for k,(x,y,z,t,p) in enumerate(PL))+'</div><div class="dots" aria-hidden="true">'+"<i></i>"*len(PL)+'</div></div></section>'
FC=[("bout","monobloc","bouteille","Remplir, boucher et étiqueter bouteilles et flacons."),("cond","lineaire","pot","Pots, barquettes, sachets et sticks, du formage au scellage."),("sauc","sauces","sauce","Préparer et mélanger les sauces dans un seul ensemble."),("lait","pasteurisateur","sauce","De la réception du lait au yaourt prêt à conditionner."),("from","cuiseur","bouteille","Du caillé à la mozzarella, au gouda et au fromage fondu."),("air","compresseur","pot","L'air comprimé qui alimente vos machines.")]
nb=lambda c:sum(x["c"]==c for x in D["m"])
fcs="".join(f'<a class="fcd {t}" href="{"machines.html#"+c if nb(c)>1 else "m-"+i+".html"}"><div class="fi6">{im(i,D["c"][c])}</div><div class="ft"><h3>{D["c"][c]}</h3><p>{p}</p><span class="fl6">{str(nb(c))+" machines" if nb(c)>1 else "1 machine"}</span></div></a>' for c,i,t,p in FC)
lcs="".join(f'<a class="fcd" href="l-{l["i"]}.html"><div class="fi6 ph6">{ph(l["f"],l["n"])}</div><div class="ft"><h3>{l["n"]}</h3><p>{l["t"]}</p><span class="fl6">{len(l["s"])} étapes</span></div></a>' for l in D["l"])
cu="cuiseur"
SP={"sauces":("tom","Des sauces prêtes en un seul ensemble",[("3 cuves","une centrale, deux d'appoint"),("Mélange","dans la cuve centrale"),("Écran","de commande"),("Full auto","tout le process")]),
"etiqueteuse":("men","L'étiquette tombe juste, à chaque fois",[("Convoyeur","intégré à la machine"),("Volants","pour régler la hauteur"),("Écran","de commande"),("Roulettes","pour la déplacer")]),
"lineaire":("bou","Des pots remplis et scellés en ligne",[("Liquide","ou pâteux"),("Morceaux","avec ou sans"),("Opercule","prédécoupé ou film en bobine"),("Écran","de commande")]),
"rotative":("fra","Un tour de plateau, un pot fermé",[("Plateau","tournant"),("Pots","et barquettes préformés"),("Opercule","prédécoupé ou film en bobine"),("Table","de réception en sortie")]),
"cuiseur":("jau","Le nouveau cuiseur est arrivé",[("200 kg","de capacité"),("20 ch","de puissance moteur"),("Vapeur","directe et indirecte"),("Sous vide","grâce à la pompe intégrée")])}
def spot(i,rev=False):
    c,t,f=SP[i];g=f'<img src="{src(i)}" alt="{M[i]["n"]}" draggable="false">'
    return f'<section class="spo {c}{" rev" if rev else ""}"><div class="w nw"><div class="tx6"><h2>{t}</h2><p>{M[i]["t"]}</p><a class="bt" href="m-{i}.html">Voir la fiche</a></div><a class="c" href="m-{i}.html" aria-label="Voir la fiche : {M[i]["n"]}">{g}</a><dl>{"".join(f"<div><dd>{a}</dd><dt>{b}</dt></div>" for a,b in f)}</dl></div></section>'
page("index",hero+f'''<section class="sec fc" id="familles"><div class="w"><div class="sh"><h2>Nos familles de machines</h2><p>Choisissez votre métier, nous avons la machine qui va avec.</p></div><div class="fcg">{fcs}</div><p class="all"><a class="bt" href="machines.html">Voir les {len(O)} machines</a></p></div></section>
{spot("sauces")}
<section class="sec fc li6" id="ligne"><div class="w"><div class="sh"><h2>Que voulez-vous produire ?</h2><p>Choisissez votre produit, nous vous montrons la ligne complète.</p></div><div class="fcg">{lcs}</div></div></section>
{spot("etiqueteuse",True)}
{plong}
{spot("lineaire")}
<section class="sec" id="secteurs"><div class="w"><div class="sh"><h2>Dix secteurs, un même savoir-faire</h2><p>Chaque produit a son emballage. Trouvez les machines qui correspondent au vôtre.</p></div><div class="sc">{"".join(f'<a href="s-{x["i"]}.html"><div class="im">{ph(x["f"],x["n"])}</div><h3><span>{x["n"]}</span></h3><p>{x["t"]}</p></a>' for x in D["s"])}</div></div></section>
{spot("rotative",True)}
{spot("cuiseur")}
<section class="sec" style="padding-top:20px"><div class="w"><div class="sh"><h2>De votre idée à la production</h2><p>Le même interlocuteur du premier rendez-vous au dépannage.</p></div>{stp}</div></section>{sav}{salon}
<section class="sec" style="padding-top:0"><div class="w"><div class="sh"><h2>Quatre partenaires, un seul interlocuteur</h2><p>Nous représentons Opack, Sezmak et STK Makina en exclusivité en Algérie : vous achetez, installez et entretenez avec la même équipe.</p></div><div class="mk"><div><img src="{A}l-opack.webp" alt="Opack"><p>Thermoformeuses et operculeuses.</p></div><div><img src="{A}l-sezmak.webp" alt="Sezmak Makina"><p>Machines de remplissage, de scellage et machines spéciales.</p></div><div><img src="{A}l-stk.webp" alt="STK Makina"><p>Process du lait, du yaourt et du fromage.</p></div><div><img src="a/l-vikoser.png" alt="Vikoser"><p>Compresseurs à vis pour l'air comprimé.</p></div></div></div></section>''')
page("machines",f'''<section class="tp"><div class="w"><h1>Nos machines</h1><p>De la réception du lait au pot operculé : {len(O)} machines à l'unité ou en ligne complète.</p></div></section><div class="fb"><div class="w"><button data-c="">Toutes</button>{"".join(f'<button data-c="{k}">{v}</button>' for k,v in D["c"].items())}<input type="search" placeholder="Yaourt, sous vide, Opack" aria-label="Rechercher une machine"></div></div><div class="w" id="cat" style="padding-bottom:clamp(60px,7vw,120px)">{"".join(f'<section class="cg" id="{k}"><h2>{v}</h2><div class="gr">'+"".join(card(i,W2.get(i,0)) for i in O if M[i]["c"]==k)+"</div></section>" for k,v in D["c"].items())}<p class="nr" hidden>Aucune machine ne correspond. Essayez un produit (yaourt, gouda) ou une marque (Opack, Sezmak).</p></div>''',"machines.html")
for z in D["s"]:
    ln="".join(f'<a class="bt o" href="l-{l}.html">Ligne {low(LN[l]["n"])}</a>' for l in z["l"])
    page("s-"+z["i"],f'''<section class="w sx"><div><h1>{z["n"]}</h1><p>{z["t"]}</p><div class="a"><a class="bt" href="contact.html">Demander un devis</a>{ln}</div></div><div class="im">{ph(z["f"],z["n"])}</div></section><section class="sec"><div class="w"><h2 style="font-size:clamp(30px,3.2vw,50px);margin-bottom:30px">Les machines pour ce secteur</h2><div class="gr">{"".join(card(i) for i in z["m"])}</div></div></section><section class="sec pl" style="padding:70px 0"><div class="w"><h3>Autres secteurs</h3><div class="ot">{"".join(f"""<a class="tl" href="s-{y["i"]}.html">{y["n"]}</a>""" for y in D["s"] if y is not z)}</div></div></section>''',"index.html#secteurs")
F=lambda mid,l,b:f'<form><input class="hp" name="site_web" tabindex="-1" autocomplete="off" aria-hidden="true"><label>Nom et prénom<input name="nom" required autocomplete="name"></label><label>Société<input name="societe" autocomplete="organization"></label><label>Téléphone<input name="tel" type="tel" required autocomplete="tel"></label><label>E-mail<input name="email" type="email" autocomplete="email"></label>{mid}<label class="f">{l}<textarea name="message"></textarea></label><button class="bt">{b}</button></form>'
page("entreprise",f'''<section class="tp"><div class="w"><h1>Du conseil au dépannage</h1><p>Dima Machinery fournit et met en service les machines de l'industrie agroalimentaire algérienne.</p></div></section>{ph("fb009","Le stand Dima Machinery"," class=wide")}<section class="sec"><div class="w cl"><p class="ld">Nous aidons les producteurs à choisir leurs équipements, puis nous les installons et nous les suivons.</p><p class="ld" style="color:var(--tx)">Vos projets peuvent être financés dans le cadre de l'ANAD ou en leasing.</p></div></section><section class="sec" style="padding-top:0"><div class="w"><div class="sh"><h2>Cinq étapes, une seule équipe</h2></div>{stp}</div></section>{sav}{salon}<section class="sec" id="recrutement" style="padding-top:0"><div class="w cl"><div><h2>Rejoindre l'équipe</h2></div><div>{F('<label>Poste souhaité<input name="poste"></label><label>CV (PDF)<input type="file" name="cv" accept=".pdf,application/pdf"></label>',"Votre message","Envoyer ma candidature")}</div></div></section>''',"entreprise.html")
page("contact",f'''<section class="tp"><div class="w"><h1>Parlons de votre projet</h1><p>Un produit, une quantité par jour, un type d'emballage : cela suffit pour commencer.</p></div></section><section class="sec" style="padding-top:30px"><div class="w cl"><div>{F('<label class="f">Machine ou ligne<select name="machine"><option value="">Je ne sais pas encore</option></select></label>',"Votre projet","Envoyer la demande")}</div><div class="co"><h3>Nous joindre directement</h3><ul><li><span>Téléphone</span>{TEL}<br>{TE2}</li><li><span>E-mail</span>{ML}<br>{ML2}</li><li><span>Adresse</span><a href="https://maps.app.goo.gl/SSmDMd6b1ZkhCjTj7" target="_blank" rel="noopener">{ADR}</a></li></ul></div></div></section>''',"",False)
TN=["bouteille","sauce","pot"]
for l in D["l"]:
    st="".join(f'<a class="fcd {TN[k%3]}" href="m-{q}.html"><div class="fi6"><b class="nu">{k+1}</b>{im(q,M[q]["n"])}</div><div class="ft"><h3>{M[q]["n"]}</h3><p>{M[q]["t"]}</p><span class="fl6">Voir</span></div></a>' for k,q in enumerate(l["s"]))
    ot="".join(f'<a class="tl" href="l-{o["i"]}.html">{o["n"]}</a>' for o in D["l"] if o is not l)
    page("l-"+l["i"],f'''<section class="w sx"><div><h1>Ligne {low(l["n"])}</h1><p>{l["t"]}</p><div class="a"><a class="bt" href="contact.html?l={l["i"]}">Chiffrer cette ligne</a></div></div><div class="im">{ph(l["f"],l["n"])}</div></section><section class="sec fc"><div class="w"><div class="sh"><h2>La ligne, étape par étape</h2><p>Chaque machine s'achète aussi à l'unité.</p></div><div class="fcg">{st}</div></div></section><section class="sec pl" style="padding:70px 0"><div class="w"><h3>Autres lignes</h3><div class="ot">{ot}</div></div></section>''',"index.html#ligne")

# ===== une fiche détaillée par machine =====
FAQ=[("Puis-je l'acheter seule, sans la ligne complète ?","Oui. Chaque machine s'achète à l'unité ou dans une ligne complète."),("Qui installe la machine ?","Nos ingénieurs la montent et la mettent en service sur votre site."),("Mes opérateurs seront-ils formés ?","Oui, à la conduite et à l'entretien de la machine."),("Et pour les pièces ?","Les consommables sont disponibles en quelques heures, les autres pièces en quelques jours."),("Existe-t-il des solutions de financement ?","Vos projets peuvent être financés dans le cadre de l'ANAD ou en leasing.")]
faq='<div class="fq6">'+"".join(f"<details{' open' if k==0 else ''}><summary>{q}</summary><p>{a}</p></details>" for k,(q,a) in enumerate(FAQ))+"</div>"
def fiche(i):
    x=M[i];pres,etapes,_=textes.T[i];f=FI.get(i,{});ls=[l for l in D["l"] if i in l["s"]];ss=[z for z in D["s"] if i in z["m"]];n=O.index(i);pv,nx=O[n-1],O[(n+1)%len(O)];v=VW[i]
    new=x["b"]=="Nouvel arrivage"
    th="".join(f'<button data-v="{q}" aria-pressed="{"true" if k==0 else "false"}" aria-label="Vue {k+1}"><img src="a/m/{q}.webp" alt="" draggable="false"></button>' for k,q in enumerate(v)) if len(v)>1 else ""
    vu=f'<div class="vu p1v">{th}<button class="lp">Agrandir</button></div>' if v else ""
    # données clés : les valeurs connues d'abord
    connues=[(r,f[r]) for _,rs in textes.gabarit(i) for r in rs if f.get(r) and len(f[r])<=28][:2]
    cles=connues+[("Arrivage","Nouveau") if new else ("Fabricant",x["b"]),("Utilisée pour",", ".join(x["u"]).capitalize())]
    if len(cles)<4:cles.append(("Ligne",", ".join(l["n"] for l in ls)) if ls else ("Achat","À l'unité ou en ligne"))
    ligne=lambda a,b:f'<tr><th scope=row>{a}</th><td>{b if b else "<span class=sd>Sur demande</span>"}</td></tr>'
    extra=[(a,b) for a,b in f.items() if a not in {r for _,rs in textes.gabarit(i) for r in rs}]
    tb="".join(f"<table><caption>{g}</caption><tbody>"+"".join(ligne(r,f.get(r)) for r in rs)+"</tbody></table>" for g,rs in textes.gabarit(i))
    if extra:tb+="<table><caption>Autres données</caption><tbody>"+"".join(ligne(a,b) for a,b in extra)+"</tbody></table>"
    if x["k"]!="Données techniques":tb+=f'<table class="t1"><caption>{x["k"]}</caption><tbody>{"".join(f"<tr><td>{p}</td></tr>" for p in x["p"])}</tbody></table>'
    doc=f'<a class="bt" href="fiches/{x["u6"]}.pdf" target="_blank">Télécharger la fiche PDF</a>' if PDF(i) else f'<a class="bt o" href="contact.html?m={i}&n=fiche">Recevoir la fiche technique</a>'
    us="".join(f'<a href="s-{z["i"]}.html">{ph(z["f"],z["n"])}<b>{z["n"]}</b></a>' for z in ss[:6])
    lines="".join(f'<div class="ln"><h3><a href="l-{l["i"]}.html">Ligne {low(l["n"])}</a></h3><div class="ps">'+"".join(f'<a href="m-{q}.html"{" class=on aria-current=true" if q==i else ""}><b>{k+1}</b>{im(q)}{M[q]["n"]}</a>' for k,q in enumerate(l["s"]))+"</div></div>" for l in ls)
    fam=[q for q in O if M[q]["c"]==x["c"] and q!=i];k0=fam.index(nx) if nx in fam else 0;fam=(fam[k0:]+fam[:k0])[:3]
    if len(fam)<3:fam+=[q for l in ls for q in l["s"] if q!=i and q not in fam][:3-len(fam)]
    if len(fam)<3:fam+=[q for q in ("monobloc","lineaire","qp") if q!=i and q not in fam][:3-len(fam)]
    rel="".join(f'<a class="fcd {t}" href="m-{q}.html"><div class="fi6">{im(q,M[q]["n"])}</div><div class="ft"><h3>{M[q]["n"]}</h3><p>{M[q]["t"]}</p><span class="fl6">Voir</span></div></a>' for q,t in zip(fam,("sauce","bouteille","pot")))
    tabs='<a href="#pres">Présentation</a><a href="#tech">Fiche technique</a><a href="#fonc">Fonctionnement</a>'+('<a href="#sect">Secteurs</a>' if ss else "")+('<a href="#place">Dans la ligne</a>' if ls else "")+'<a href="#quest">Questions</a>'
    ld=[{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Machines","item":SITE+"/machines.html"},{"@type":"ListItem","position":2,"name":D["c"][x["c"]],"item":SITE+"/machines.html#"+x["c"]},{"@type":"ListItem","position":3,"name":x["n"]}]}]
    page("m-"+i,f"""<section class="w p1"><div class="p1g"><div class="p1i{" zm" if v else ""}"{f' data-hd="a/hd/{i}.webp"' if v else ""}><img src="{src(i)}" alt="{x["n"]}" draggable="false" style="view-transition-name:mach"></div>{vu}</div>
<div class="p1d"><p class="br"><a class="tl" href="machines.html#{x["c"]}">{D["c"][x["c"]]}</a></p><h1>{x["n"]}</h1><p class="p1t">{x["t"]}</p><dl class="p1k">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a,b in cles)}</dl><div class="p1a"><a class="bt" href="contact.html?m={i}">Demander un devis</a><button class="bt o" data-ad="{i}" data-l="Ajouter à ma sélection">Ajouter à ma sélection</button></div><ul class="p1s"><li>Installation par nos ingénieurs</li><li>Formation des opérateurs</li><li>Pièces disponibles en Algérie</li></ul></div></section>
<nav class="tb6" aria-label="Sections de la fiche"><div class="w">{tabs}</div></nav>
<section class="w b6" id="pres"><h2>Présentation</h2><p class="ld">{pres}</p></section>
<section class="b6g"><div class="w b6" id="tech"><h2>Fiche technique</h2><div><div class="tt6">{tb}</div>{doc}</div></div></section>
<section class="w b6" id="fonc"><h2>Comment elle fonctionne</h2><ol class="co6">{"".join(f"<li><p>{e}</p></li>" for e in etapes)}</ol></section>"""+(f'<section class="w b6" id="sect" style="padding-top:10px"><h2>Elle travaille pour</h2><div class="us6 u0">{us}</div></section>' if ss else "")+(f'<section class="sec pl" id="place"><div class="w"><div class="sh"><h2>Sa place dans la ligne</h2></div>{lines}</div></section>' if ls else "")+f'<section class="w b6" id="quest"><h2>Questions fréquentes</h2>{faq}</section><section class="sec fc" style="padding-top:20px"><div class="w"><div class="sh"><h2>À voir aussi</h2></div><div class="fcg">{rel}</div></div></section>',"machines.html",ld=ld,cls="pp")
for i in O:fiche(i)

page("404",'<section class="tp" style="padding-bottom:120px"><div class="w"><h1>Cette page n\'existe pas</h1><p>Elle a peut-être changé d\'adresse. Retrouvez toutes nos machines dans le catalogue.</p><p style="margin-top:30px"><a class="bt" href="machines.html">Voir les machines</a></p></div></section>',"",False)

# ===== fichiers techniques =====
open(P+"/a/style.css","w").write(open("src/style.css").read())
J=dict(D);J["m"]=[{k:x[k] for k in("i","n","t","b","c","u6")} for x in D["m"]];J["s"]=[];J.pop("n",0)
open(P+"/a/site.js","w").write(open("src/protect.js").read()+"var D="+json.dumps(J,ensure_ascii=False)+";"+open("src/base.js").read()+open("src/site.js").read())
j=datetime.date.today().isoformat()
open(P+"/sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"<url><loc>{u}</loc><lastmod>{j}</lastmod></url>\n" for u in PAGES)+"</urlset>\n")
open(P+"/robots.txt","w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
man=sum(1 for i in O for _,rs in textes.gabarit(i) for r in rs if not FI.get(i,{}).get(r))
print(len(PAGES),"pages,",len(O),"fiches,",man,"données techniques en attente")
