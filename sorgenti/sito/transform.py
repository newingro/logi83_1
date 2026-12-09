import re
SP = '/tmp/claude-0/s/824075182483/scratchpad/'
P = '/home/user/logi83-prototipo/src.html'
s = open(SP + 'src.before-prerender.html', encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:90])
    s = s.replace(old, new)

def cut(a, b, new, keep_b=True):
    """replace text from marker a (inclusive) to marker b (exclusive if keep_b)"""
    global s
    i = s.index(a); j = s.index(b, i)
    assert s.count(a) == 1, a
    s = s[:i] + new + (s[j:] if keep_b else s[j + len(b):])

# ---- head ----
rep("""In home un magazzino 3D in WebGL segue un pallet dal ricevimento alla spedizione mentre si scorre; le landing hanno moduli a passi che qualificano e smistano il contatto. Mockup di sito web, scroll storytelling 3D, landing page di lead generation.""",
    """In home un video renderizzato di un magazzino, guidato dallo scorrimento dopo una breve schermata di caricamento, segue un pallet dal ricevimento alla spedizione; seguono numeri, servizi, settori, sedi e risultati. Le landing hanno moduli a passi che qualificano e smistano il contatto. Mockup di sito web, scroll storytelling, landing page di lead generation.""")
rep("""   PICTURE sticky WebGL warehouse on the home; the same scene framed differently on each landing page""",
    """   PICTURE path-traced warehouse frames (rendered offline) scrubbed by scroll on the home; stills of the same scene on the sections and landing pages""")
rep("""numbers, services, sectors, network, proof, routes, footer; landing: hero + 3D""",
    """brief with numbers, services, sectors, network, proof, routes, footer; landing: hero + still""")
rep('<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">', '<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">\n<link rel="preload" as="image" href="f/d/000.webp" media="(min-width:701px) and (min-aspect-ratio:3/4)">\n<link rel="preload" as="image" href="f/m/000.webp" media="(max-width:700px), (max-aspect-ratio:3/4)">')
# ---- CSS ----
rep(""".stage canvas,.lp3d canvas{position:absolute;inset:0;width:100%;height:100%;display:block}""",
    """.stage video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;background:#dbe6ee}
html.loading{overflow:hidden}
.load{position:fixed;inset:0;z-index:200;display:grid;place-items:center;background:var(--panel);transition:opacity .6s ease,visibility .6s}
.load.out{opacity:0;visibility:hidden}
.ldb{text-align:center;padding:24px}
.ldb .logo{justify-content:center}
.load p{margin:18px 0 0;color:var(--mut);font-size:15px}
.lbar{width:min(300px,72vw);height:4px;border-radius:4px;background:var(--line);overflow:hidden;margin:14px auto 8px}
.lbar i{display:block;height:100%;width:0;background:var(--blue);transition:width .25s ease}
.lpc{font-size:13px;color:var(--mut);font-variant-numeric:tabular-nums}
@media(prefers-reduced-motion:reduce){.load,.lbar i{transition:none}}
.lp3d img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}""")
rep(""".tag{position:absolute;z-index:3;left:0;top:0;transform:translate(-50%,-100%);""", """.tag{position:absolute;z-index:3;left:0;top:0;opacity:0;transform:translate(-50%,-100%);""")
rep(""".no3d{display:grid;place-items:center;color:var(--mut);font-size:15px;text-align:center;padding:24px}\n""", "")
cut("/* numbers */", "/* footer */", open(SP + 'new_css.css', encoding='utf-8').read())
rep(""".lp3d{position:relative;aspect-ratio:4/3;border-radius:20px;overflow:hidden;background:#dbe6ee}""",
    """.lp3d{position:relative;aspect-ratio:4/3;border-radius:20px;overflow:hidden;background:#dfe6ea;box-shadow:0 18px 48px rgba(10,58,92,.12)}
.lp3d .cap{top:auto;bottom:14px}""")
rep(""".foot b{color:#fff;display:block;margin-bottom:6px}""", """.foot b{color:#fff;display:block;margin-bottom:6px}
.fl{display:flex;flex-wrap:wrap;gap:2px 16px;margin-bottom:2px}
.fl button{background:none;border:0;padding:0;color:#fff;font-size:15px;text-decoration:underline;text-underline-offset:3px}""")
# media queries
mq_old = re.search(r"@media\(max-width:1100px\)\{[^\n]*\}\n@media\(max-width:900px\)\{[^\n]*\}\n@media\(max-width:700px\)\{[^\n]*\}\n", s).group(0)
mq_new = """@media(max-width:1100px){.stats{grid-template-columns:repeat(3,minmax(0,1fr))}.stats div:nth-child(3n+1){border-left:0}.stats div:nth-child(n+4){border-top:1px solid var(--line)}.rgrid2{grid-template-columns:1fr 1fr}.rt.main{grid-column:1/-1}}
@media(max-width:900px){.menu{display:none}.mtog{display:block}.menu.open{display:grid;position:absolute;top:68px;left:0;right:0;background:#fff;border-bottom:1px solid var(--line);padding:8px 16px 16px}.shw>.btn{display:none}.why,.hsteps{grid-template-columns:1fr}.bh,.svx,.sx,.net2,.proof2,.fgrid,.lph{grid-template-columns:1fr}.fg{grid-template-columns:1fr}.rail{display:none}.strip .lrow{margin-left:0}.svimg{display:none}.svd .thumb{display:block;width:calc(100% - 56px);height:auto;margin:4px 0 14px 56px;aspect-ratio:16/10;object-fit:cover;border-radius:14px}.bimg{aspect-ratio:16/9}}
@media(max-width:700px){.stage::after{background:linear-gradient(180deg,rgba(255,255,255,.92),rgba(255,255,255,.4) 46%,rgba(255,255,255,0) 66%)}.step{align-items:flex-end;padding-bottom:28px}.step.hero{align-items:flex-start;padding-top:96px}.card{padding:18px 20px}.card h2{font-size:25px}.stats{grid-template-columns:repeat(2,minmax(0,1fr));margin:-40px 8px 0}.stats div{padding:14px 14px 12px}.stats div:nth-child(3n+1){border-left:1px solid var(--line)}.stats div:nth-child(odd){border-left:0}.stats div:nth-child(n+3){border-top:1px solid var(--line)}.bimg{aspect-ratio:4/3}.regs{grid-template-columns:1fr}.lp3d{aspect-ratio:16/11}.rgrid2{grid-template-columns:1fr}.svl button{grid-template-columns:36px minmax(0,1fr) 32px;padding:18px 0}.svd p,.svd a{margin-left:46px;padding-left:0}.svd .thumb{width:calc(100% - 46px);margin-left:46px}.areas div{grid-template-columns:70px minmax(0,1fr) auto}.idx div{grid-template-columns:88px minmax(0,1fr) 36px}}
"""
s = s.replace(mq_old, mq_new)
# ---- loading splash ----
rep("<body>\n", """<body>
<div class="load" id="load" role="status" aria-live="polite"><div class="ldb"><span class="logo"><svg viewBox="100 153 386 380" aria-hidden="true"><path fill="currentColor" d="M265 153 289 195 173 397H220L196 440H100Z"/><path fill="currentColor" d="M321 245 345 287 229 489H461L486 532H156Z"/></svg><b>LOGI83</b></span><p>Preparazione della scena 3D</p><div class="lbar"><i id="lbar"></i></div><span class="lpc" id="lpc">0%</span></div></div>
""")
rep("""<span class="pn">Prototipo: scorrete, la scena 3D segue un pallet dal ricevimento alla spedizione.</span>""",
    """<span class="pn">Prototipo: scorrete, la sequenza renderizzata segue un pallet dal ricevimento alla spedizione.</span>""")
# ---- home sections ----
cut("""<section class="nums band" aria-label="Logi83 in numeri">""", """<footer class="foot band">""", open(SP + 'new_home.html', encoding='utf-8').read())
rep("""<p>Servizi · Settori · Sedi<br>""", """<p class="fl"><button data-go="servizi">Servizi</button><button data-go="settori">Settori</button><button data-go="sedi">Sedi</button></p><p>""")
# ---- scripts ----
rep("const LOGOS={bv:'%%bv%%',accredia:'%%accredia%%',confindustria:'%%confindustria%%'};","const LOGOS={bv:'%%bv%%',accredia:'%%accredia%%',confindustria:'%%confindustria%%'};\nconst ALT=%%ALT%%;")
rep("""<script>%%THREE%%</script>\n""", "")
cut("/* ---------- 3D scene ---------- */", "/* ---------- home content ---------- */", open(SP + 'new_player.js', encoding='utf-8').read())
cut("const ICON={", "/* map */", open(SP + 'new_home.js', encoding='utf-8').read())
rep("""stroke:#f2f6f9;stroke-width:3px""", """stroke:#fff;stroke-width:3px""")
cut("/* sample dashboard bars */", "/* counters */", "")
# ---- landing pages: stills in ----
rep("""['Gestite anche i resi?','Sì, se ci serve: segnatelo tra i servizi nel modulo.']""", """['Gestite anche i resi?','Sì, se vi serve: segnatelo tra i servizi nel modulo.']""") if "Sì, se ci serve" in s else None
rep("""<div class="lp3d" id="lp3d"></div>""", """<figure class="lp3d" id="lp3d" style="margin:0"><img src="img/${L.cam}.webp" width="1200" height="900" alt="${esc(ALT[L.cam])}" decoding="async"><figcaption class="cap">Rendering</figcaption></figure>""")
rep(""" preset=L.cam;mode='lp';attach($('#lp3d'))}""", """}""")
rep(""" if(r==='home'){mode='home';$('#r-lp').innerHTML='';attach($('#stage'))}else renderLP(r);""", """ if(r==='home'){$('#r-lp').innerHTML='';shown=-1}else renderLP(r);""")
for bad in ('W3.', 'attach(', 'THREE', 'WebGL'):
    assert bad not in s, bad
open(P, 'w', encoding='utf-8').write(s)
print('ok', len(s))
