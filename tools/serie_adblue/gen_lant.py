import json
rows = [
 ("r1", [("Drumuri scurte,","gaze reci"),("Ureea nu se desface","complet"),("Depuneri în țeavă,","mai puțin amoniac"),("Eroare de eficiență,","piese puse degeaba")]),
 ("r2", [("Lichid murdar,","filtru ocolit"),("Pompa și senzorul","de presiune cedează"),("Pompă nouă montată","pe conducte murdare"),("Pompa nouă","cedează și ea")]),
 ("r3", [("Scurgere","la un racord"),("Cristale albe","pe mufe"),("Contacte corodate,","fire roase"),("Erori de senzor","și de încălzire")]),
 ("r4", [("Motor care consumă","ulei sau lichid"),("Ajung pe stratul","catalizatorului SCR"),("Catalizator SCR","otrăvit"),("Catalizator nou,","otrăvit din nou")]),
 ("r5", [("Gheață sau","rezervor prea plin"),("Senzorul de nivel","nu primește ecou"),("Eroare de nivel","cu lichid destul"),("Rezervor schimbat","degeaba")]),
 ("r6", [("Senzor NOx decalat","sau murdar"),("Doză greșită","de AdBlue"),("Depuneri sau","amoniac scăpat"),("Eroare de eficiență","care revine")]),
]
for _,bs in rows:
    for a,b in bs: assert len(a)<=20 and len(b)<=20,(a,b)
cols=['ca','cb','cc','cd']; xs=['xa','xb','xc','xd']; letters='abcd'
P=[]
P.append("export default () => { const W = 160, H = 48, xa = 24, xb = 208, xc = 392, xd = 576, ca = 104, cb = 288, cc = 472, cd = 656, r1 = 112, r2 = 176, r3 = 240, r4 = 304, r5 = 368, r6 = 432; const edge = 'var(--cds-chart-axis)', accent = 'var(--cds-chart-categorical-1)', ink = 'var(--cds-text-primary)', quiet = 'var(--cds-text-secondary)'; const box = (x, cy, last) => <rect x={x} y={cy - H / 2} width={W} height={H} rx='8' fill={last ? accent : 'none'} fillOpacity={last ? 0.12 : 1} stroke={last ? accent : edge} strokeWidth={last ? 2 : 1.25}/>; return <svg viewBox='0 0 760 480' role='img' aria-label='Cauza rămâne, eroarea revine: șase lanțuri de defecte' fontSize='12'><defs><marker id='lant-arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill={edge}/></marker></defs>")
P.append("<text data-claude-text-id='title' x='24' y='30' fontSize='15' fontWeight='600' fill={ink}>Cauza rămâne, eroarea revine: șase lanțuri de defecte</text>")
for cid,lab,c in [('h-incepe','Începe cu','ca'),('h-intampla','Ce se întâmplă','cb'),('h-urmeaza','Ce urmează','cc'),('h-apare','Ce apare','cd')]:
    P.append("<text data-claude-text-id='%s' x={%s} y='68' textAnchor='middle' fontSize='11.5' fontWeight='600' fill={quiet}>%s</text>" % (cid,c,lab))
P.append("<g data-claude-anchor='connectors' fill='none' stroke={edge} strokeWidth='1.25'>{[r1, r2, r3, r4, r5, r6].map(cy => [xb, xc, xd].map(x => <path key={`${cy}-${x}`} d={`M${x - 24} ${cy}H${x - 1}`} markerEnd='url(#lant-arrow)'/>))}</g>")
for rid,bs in rows:
    for k,(a,b) in enumerate(bs):
        L=letters[k]; last='true' if k==3 else 'false'; fw=''
        P.append("<g data-claude-anchor='%s-%s'>{box(%s, %s, %s)}<text textAnchor='middle' fill={ink}%s><tspan data-claude-text-id='%s%s1' x={%s} y={%s - 4}>%s</tspan><tspan data-claude-text-id='%s%s2' x={%s} y={%s + 12}>%s</tspan></text></g>" % (rid,L,xs[k],rid,last,fw,rid,L,cols[k],rid,a,rid,L,cols[k],rid,b))
P.append("</svg>; };")
code=''.join(P)
open('lant.jsx','w').write(code)
print(len(code))
