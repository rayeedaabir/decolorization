"""check_paper_tables.py -- compares every table cell of the article with the result files.

It was written without looking at the program that builds the tables: each table is read from the Word file, each row is
matched with its row of the CSV by name, and every number is compared at the precision that is printed.

    python src/check_paper_tables.py --main article.docx --supp supplement.docx

Needs nothing but Python. Tables 1 and S1 have no result file (sizes of the datasets, order of the stages).
"""
import argparse, csv, re, sys, zipfile
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--main", required=True, help="Word file of the article")
ap.add_argument("--supp", required=True, help="Word file of the supplement")
ap.add_argument("--results", default=str(ROOT / "results"))
ap.add_argument("--checks", default=str(ROOT / "results" / "CHECKS"))
ar = ap.parse_args()
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def load(f):
    """{table number: rows of cells} of a Word file; a cell is a tuple whose first entry is its text"""
    body = ET.fromstring(zipfile.ZipFile(f).read("word/document.xml")).find(W + "body")
    T = lambda e: "".join(x.text or "" for x in e.iter() if x.tag.endswith("}t"))
    cap, out, n = None, {}, 0
    for e in body:
        if e.tag == W + "p":
            m = re.match(r"Table (S?\d+)\s", T(e).strip())
            if m: cap = m[1]
        elif e.tag == W + "tbl":
            rows = [[(re.sub(r"\s+", " ", T(c)).strip(),) for c in r.findall(W + "tc")] for r in e.iter(W + "tr")]
            if cap is None: n += 1
            out[cap or f"eq{n}"] = rows; cap = None
    return out


def rd(p):
    q = Path(ar.results) / p if p.startswith("NEAR/") else Path(ar.checks) / p[7:] if p.startswith("CHECKS/") else Path(ar.results) / p
    return list(csv.DictReader(open(q, newline="", encoding="utf-8-sig")))


M, S = load(ar.main), load(ar.supp)
def txt(t): return [[c[0] for c in r] for r in t]
SUP=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻','0123456789-')
def num(s):
    """displayed string -> (value, half unit of the last shown digit)"""
    s=s.replace('−','-').replace('–','-').replace(',','').strip()
    m=re.fullmatch(r'([+-]?\d+(?:\.\d+)?)\s*×\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)',s)
    if m: e=int(m[2].translate(SUP)); d=len(m[1].split('.')[1]) if '.' in m[1] else 0; return float(m[1])*10.0**e, .5*10.0**(e-d)
    m=re.fullmatch(r'([+-]?\d+(?:\.(\d+))?)%?',s)
    if m: return float(m[1]), .5*10.0**-len(m[2] or '')
    return None
N=[0]; BAD=[]
def eq(cell,v,where,scale=1):
    N[0]+=1
    if v is None or v=='' or (isinstance(v,str) and v.lower()=='nan'):
        if cell not in('–','—','-',''): BAD.append((where,cell,v)); 
        return
    q=num(cell); v=float(v)*scale
    if q is None: BAD.append((where,cell,v)); return
    if abs(q[0]-v)>q[1]*1.0001+1e-12*abs(v): BAD.append((where,cell,v))
TOT=[0,0,0]
def done(k):
    print(f'Table {k:4} {N[0]:5} values, {len(BAD)} wrong'); [print('     in the article:',b[1],'  in the result file:',b[2:],'  ',b[0]) for b in BAD[:30]]; TOT[0]+=1; TOT[1]+=N[0]; TOT[2]+=len(BAD); N[0]=0; BAD.clear()
def rowA(c,x,w):
    # c: E±sd, diff, CI, CCPR, CCFR, iso, best list, clip, p img, p seed
    a,b=c[0].split('±'); eq(a,x['E'],w+' E'); eq(b,x['E_sd'],w+' sd')
    isref=x['dE_vs_ref'] in('','nan') or '(reference)' in x['arm']
    eq(c[1],None if isref else x['dE_vs_ref'],w+' dE')
    if isref: eq(c[2],None,w+' ci')
    else:
        l,h=re.fullmatch(r'\[(.+), (.+)\]',c[2]).groups(); eq(l,x['ci_lo'],w+' lo'); eq(h,x['ci_hi'],w+' hi')
    for k,n in ((3,'CCPR'),(4,'CCFR'),(5,'CCPR_iso'),(6,'E_ceiling')): eq(c[k],x[n],w+' '+n)
    eq(c[7],x['OOR'],w+' clip')
    eq(c[8],None if isref else x['p_image_holm'],w+' pimg'); eq(c[9],None if isref else x['p_seed_holm'],w+' pseed')
fam={'S2':'D1','S3':'D2','S4':'D3','S5':'D4','S6':'D5','S8':'D7','S9':'D8','S10':'D9','S11':'D10','S12':'D11','S13':'D12','S14':'D13','S15':'D14','S16':'D15','S17':'D16','S18':'D17','S19':'D18','S20':'D21q','S23':'A3','S24':'D23'}
for k,s in fam.items():
    t=txt(S[k])[1:]; x=rd(s+'/table.csv'); assert len(t)==len(x),k
    for a,b in zip(t,x): rowA(a[1:],b,f'{k} {a[0][:25]}')
    done(k)
A2={x['arm']:x for x in rd('A2/table.csv')}
V={'Vision Transformer':'learned ViT','MLP on histograms':'MLP on colour histograms','Energy (brief form)':"Lu's energy (brief)",'Transformer top 3 + energy':"ViT top 3 + Lu's energy (brief) picks"}
g=''
for r in txt(S['S22'])[1:]:
    g=r[0] or g; v=r[1]
    if g in V:
        if 'rescaled' in v: a='RGB + C, affine rescaled instead of clipped, learned ViT'
        else: a=v.replace(' (reference)','')+', '+V[g]+(' (reference)' if '(reference)' in v else '')
    elif g.startswith('List of 64'): a=('RGB + C' if 'C, ' in v.split(', affine')[0]+', ' else 'RGB')+', affine, K = 64, '+('224-px thumbnail, learned ViT' if 'thumbnail' in v else "Lu's energy (brief)")
    else: a=next(x for x in A2 if x.startswith('Reference point' if '66' in v else 'Cost reference'))
    rowA(r[2:],A2[a],f'S22 {g[:12]}|{v[:25]} <- {a[:40]}')
done('S22')
for k,s in (('S21','D20'),('S25','D20F')):
    for r,x in zip(txt(S[k])[1:],rd(s+'/table.csv')):
        a,b=r[1].split('±'); w=k+' '+r[0]; eq(a,x['E'],w); eq(b,x['E_sd_seeds'],w+' sd')
        for c,n in zip(r[2:],('CCPR','CCFR','CCPR_iso','E_bt709','axis_flipped_pct','chroma_out_of_range_pct')): eq(c,x[n],w+' '+n)
    done(k)
for r,x in zip(txt(S['S7'])[1:],rd('D6/table.csv')):
    w='S7 '+r[0]; ref='reference' in r[0]
    eq(r[1],x['mean_E'],w); eq(r[2],x['s_per_image'],w+' s'); eq(r[3],None if r[3]=='–' and ref else x['agree_pct'],w+' agree'); eq(r[4],None if r[4]=='–' and ref else x['mean_shortfall_vs_grid'],w+' short'); eq(r[5],None if ref else x['p_holm_vs_grid'],w+' p')
done('S7')
# S26 from R6
t=txt(S['S26'])[1:]; x=rd('R6/table.csv'); assert len(t)==len(x); g=''
for i,(r,b) in enumerate(zip(t,x)):
    w=f'S26 {r[0]}|{r[1][:20]} <- {b["study"]} {b["arm"][:22]}'; best=r[3]=='best'
    eq(r[2],b['mean_E'],w+' E')
    if best: 
        if b['best'] not in ('True','1'): BAD.append((w,'best',b['best']))
        eq(r[4],None,w); eq(r[5],None,w)
    else: eq(r[3],b['dE_vs_best'],w+' d'); eq(r[4],b['p_image_holm'],w+' p'); eq(r[5],b['p_seed_holm'],w+' ps')
    if (r[6]=='yes')!=(b['eligible']=='True'): BAD.append((w,r[6],b['candidate'],b['eligible']))
done('S26')
LITE='Proposed, RGB only (frozen)'; OURS='Proposed (frozen)'
MN={'Proposed':OURS,'Proposed, RGB only':LITE,'RGB only':LITE,'GPEP/COPD':'GPEP/COPD 2026','Lu RT (brief)':'Lu RT (brief text)','cv2decolor (Lu 2012)':'cv2decolor','DeColorful-Net, style A':'DeColorful-Net (expert A)','DeColorful-Net, style B':'DeColorful-Net (expert B)','DeColorful-Net, style C':'DeColorful-Net (expert C)'}
mn=lambda s:MN.get(s,s)
ST=[('Color250','Color250'),('Čadík','Cadik'),('Kodak-24','Kodak-24')]; SD=dict(ST)
TB={s:{x['method']:x for x in rd(f'TEST/table_{s}.csv')} for _,s in ST}
PW={s:{(x['metric'],x['method']):x for x in rd(f'TEST/pairwise_{s}.csv')} for _,s in ST}
CL={(x['set'],LITE if 'RGB-only' in x['method'] else OURS):x for x in rd('TESTDIAG/clipping.csv')}
E1={(x['set'],x['tau_range'].split(' ')[0]):x for x in rd('TEST/E1.csv')}
NT={(x['set'],x['method']):x for x in rd('NEAR/table.csv')}; NP={(x['set'],x['method']):x for x in rd('NEAR/pairwise.csv')}
def ci(s): return re.search(r'\[(.+?), (.+?)\]',s).groups()
# main 2
for r in txt(M['2'])[2:]:
    for i,(_,s) in enumerate(ST):
        x=TB[s].get(mn(r[0]))
        for j,c in enumerate(('E','CCPR','CCFR','CCPR_iso')): eq(r[1+4*i+j],x and x[c],f'T2 {r[0]} {s} {c}')
if len(M['2'])-2!=len(set().union(*[set(t) for t in TB.values()])): BAD.append(('T2 rows',))
done('2')
for r in txt(M['3'])[2:]:
    for i,(_,s) in enumerate(ST):
        x=PW[s].get(('E',mn(r[0]))); a,b,c=r[1+3*i:4+3*i]
        if x is None: eq(a,None,f'T3 {r[0]} {s}'); continue
        sg=1 if abs(float(x['mean_diff'])-(float(TB[s][OURS]['E'])-float(TB[s][mn(r[0])]['E'])))<.01 else -1
        eq(a.split(' ')[0],sg*float(x['mean_diff']),f'T3 {r[0]} {s} d'); l,h=ci(a); L=sorted((sg*float(x['ci_lo']),sg*float(x['ci_hi']))); eq(l,L[0],f'T3 {r[0]} {s} lo'); eq(h,L[1],f'T3 {r[0]} {s} hi'); eq(b,sg*float(x['r']),f'T3 {r[0]} {s} r'); eq(c,x['p_holm'],f'T3 {r[0]} {s} p')
done('3')
g=''
for r in txt(M['4'])[1:]:
    g=r[0] or g; s=SD[g]; v=r[1].replace('–','..'); w=f'T4 {g} {r[1]}'
    if v=='neighbours':
        val=[NT[s,m]['E_near'] for m in (OURS,LITE,'GPEP/COPD 2026','Lu RT (brief text)')]; bo=max(('GPEP/COPD 2026','Lu RT (brief text)'),key=lambda m:float(NT[s,m]['E_near'])); p=NP[s,bo]['p_holm']
    else:
        c={'1..15':'E_t1_15','1..40':'E','5..40':'E_t5_40'}[v]; val=[TB[s][m][c] for m in (OURS,LITE,'GPEP/COPD 2026','Lu RT (brief text)')]; x=E1[s,'{'+v+'}']; p=x['p_holm_other_authors']; assert x['best_other_authors']=='GPEP/COPD 2026'
        eq(r[2],x['E_proposed'],w+' E1')
    for a,b in zip(r[2:6],val): eq(a,b,w)
    eq(r[6],p,w+' p')
done('4')
for r in txt(M['5'])[2:]:
    for i,(_,s) in enumerate(ST):
        x=TB[s].get(mn(r[0]))
        for j,c in enumerate(('NIQE','BRISQUE')): eq(r[1+3*i+j],x and x[c],f'T5 {r[0]} {s} {c}')
        k=CL.get((s,mn(r[0])))
        if k: eq(r[3+3*i],k['median_pct'],f'T5 {r[0]} {s} clip')
done('5')
E4={(x['experiment'],x['metric']):x for x in rd('E4/table.csv')}; OB={(x['experiment'],x['measure']):x for x in rd('NEAR/observers.csv')}
K={'CCPR-iso':'CCPR_iso','E, thresholds 1–15':'E_t1_15','E, thresholds 5–40':'E_t5_40'}
_q=sorted((x for x in OB.values() if x['measure'].startswith('E_near')),key=lambda x:float(x['p'])); _c=0
for _i,_x in enumerate(_q): _c=max(_c,min(1,float(_x['p'])*(len(_q)-_i))); _x['p_holm']=_c
def obs(m,ex):
    if 'neighbours' in m: return OB[ex,'E_near']
    return E4[ex,K.get(m,m)]
EX={'Accuracy':'ref-accuracy','Preference':'no_ref-preference'}
for r in txt(M['6'])[1:]:
    for i,ex in ((1,'ref-accuracy'),(3,'no_ref-preference')):
        x=obs(r[0],ex); eq(r[i],x['mean_tau'],f'T6 {r[0]} {ex}'); eq(r[i+1],x.get('p_holm',x['p']),f'T6 {r[0]} {ex} p')
done('6')
g=''
for r in txt(S['S42'])[1:]:
    g=r[0] or g; x=obs(r[1],EX[g]); w=f'S42 {g} {r[1]}'; eq(r[2],x['mean_tau'],w); l,h=ci(r[3]); eq(l,x['ci_lo'],w+' lo'); eq(h,x['ci_hi'],w+' hi'); eq(r[4],x.get('p_holm',x['p']),w+' p'); eq(r[5],x.get('top1_agree_pct'),w+' top')
done('S42')
A3=rd('A3/table.csv'); D={}
for s in ('D1','D2','D3','D4','D5','D7','D8','D9','D10','D11','D12','D13','D14','D15','D16','D17','D18','D23','A2','A3'):
    for x in rd(s+'/table.csv'): D[s,x['arm']]=x
def a3(l):
    l=l.strip()
    if l.startswith('66'): return next(x for x in A3 if 'Reference point' in x['arm'])
    if l=='64': return A3[0]
    if 'clipped values' in l: return next(x for x in A3 if x['arm'].endswith('(what is shown)'))
    m=re.search(r'max\. (\d+)%',l)
    if m: return next(x for x in A3 if x['arm'].endswith(f'cap {m[1]} %'))
    return D['A3','K = '+l.split(' ')[0]]
for r in txt(M['7'])[1:]:
    x=a3(r[0]); w='T7 '+r[0]; eq(r[1],x['E'],w); eq(r[2],x['E_ceiling'],w+' c'); eq(r[3],x['OOR'],w+' o'); eq(r[4],None if r[0]=='64' else x['p_image_holm'],w+' p')
done('7')
for r in txt(M['8'])[1:]:
    q='RGB' if 'chroma' not in r[0] else 'RGB + C'; f='convex' if 'not' in r[1] else 'affine'; w='T8 '+q+f
    v=next(x for (s,a),x in D.items() if s=='A2' and a.replace(' (reference)','')==f'{q}, {f}, learned ViT'); e=D['A2',f"{q}, {f}, Lu's energy (brief)"]
    eq(r[2],v['E'],w+' vit'); eq(r[3],e['E'],w+' en'); eq(r[4],e['E_ceiling'],w+' ceil'); eq(r[5],e['E_oracle'],w+' orc'); eq(r[6],e['OOR'],w+' clip')
done('8')
g=''; SEL={'Vision Transformer':'ViT (reference)','Gradient-boosted trees':'Gradient-boosted trees','MobileNetV3-Small':'MobileNetV3-Small (pretrained)','k-nearest neighbours':'kNN on colour histograms','MLP, colour histograms':'MLP on colour histograms','ResNet-18':'ResNet-18 (pretrained; large reference)','ShuffleNetV2':'ShuffleNetV2 x0.5 (pretrained)','Small CNN':'Small CNN','Linear, colour histograms':'Linear (softmax regression) on colour histograms'}
for r in txt(M['9'])[1:]:
    g=r[0] or g; w=f'T9 {g} {r[1]}'
    if g.startswith('16') and 'Energy' not in r[1]: x=D['D14',SEL[r[1]]]
    else:
        c='Our codebook' if g=='16' or g=='16 ' else "Lu's 66-point RGB grid"
        x=next(x for (s,a),x in D.items() if s=='D23' and a.startswith(c) and (('learned ViT' in a) if 'Vision' in r[1] else ('(code form)' in a) if 'code' in r[1] else ("brief's" in a)))
    eq(r[2],x['E'],w); eq(r[3],None if '(reference)' in x['arm'] else x['p_image_holm'],w+' p')
done('9')
Q=['D1','D2','D3','D4','D5','D7','D8','D9','D10','D11','D12','D13','D14','D15','D16','D17','D18']
for r,s in zip(txt(M['10'])[1:],Q):
    arms=[x for (q,a),x in D.items() if q==s]; ref=next(x for x in arms if '(reference)' in x['arm']); alt=[x for x in arms if x is not ref]; best=max(alt,key=lambda x:float(x['E'])); w=f'T10 {r[0][:30]} <- {s} {best["arm"][:30]} ({len(alt)} alternatives)'
    eq(r[3],best['E'],w); eq(r[4],float(best['E'])-float(ref['E']),w+' change'); N[0]+=1
done('10')
G2=rd('G2/table.csv'); GF=rd('G1F/table.csv'); G1=rd('G1/table.csv')
for r,x in zip(txt(M['11'])[2:],G2):
    w='T11 '+r[0]; eq(re.search(r'\((\d+)\)',r[0])[1],x['n'],w)
    for c,n in zip(r[1:6],('E_bt709','E','E_ceiling','E_oracle','share_of_oracle_gain_pct')): eq(c,x[n],w+n)
    f=next((y for y in GF if x['dataset'].startswith(y['held_out'])),None)
    for c,n in zip(r[6:],('E_bt709','E_out','share_of_oracle_gain_pct','p_vs_bt709_holm')): eq(c,f and f[n],w+' F '+n)
done('11')
for r,x in zip(txt(S['S46'])[1:],G2):
    for c,n in zip(r[1:],('E_bt709','E','E_ceiling','E_oracle','quantization_gap','selection_gap','share_of_oracle_gain_pct','top1_pct')): eq(c,x[n],'S46 '+r[0]+n)
done('S46')
for k,G in (('S44',G1),('S45',GF)):
    for r,x in zip(txt(S[k])[1:],G):
        w=k+' '+r[0]; a,b=r[3].split('±'); eq(re.search(r'\((\d+)\)',r[0])[1],x['n'],w); eq(a,x['E_out'],w); eq(b,x['E_out_sd_seeds'],w+'sd')
        for c,n in zip(r[1:3]+r[4:],('E_bt709','E_single','E_ceiling','E_oracle','share_of_oracle_gain_pct','p_vs_bt709_holm','r_vs_bt709','drop_in_minus_out')): eq(c,x[n],w+n)
    done(k)
LITE='Proposed, RGB only (frozen)'; OURS='Proposed (frozen)'
MN={'Proposed':OURS,'Proposed, RGB only':LITE,'RGB only':LITE,'GPEP/COPD':'GPEP/COPD 2026','Lu RT (brief)':'Lu RT (brief text)','cv2decolor (Lu 2012)':'cv2decolor','DeColorful-Net, style A':'DeColorful-Net (expert A)','DeColorful-Net, style B':'DeColorful-Net (expert B)','DeColorful-Net, style C':'DeColorful-Net (expert C)'}
mn=lambda s:MN.get(s,s); SD={'Color250':'Color250','Čadík':'Cadik','Kodak-24':'Kodak-24','All sets':'All'}
ci=lambda s:re.search(r'\[(.+?), (.+?)\]',s).groups()
def fill(rows,k):
    g=['']*k; out=[]
    for r in rows:
        for i in range(k):
            if r[i]: g[i]=r[i]
        out.append(g[:]+r[k:])
    return out
# latency
L={(x['device'],x['method'],int(x['size'])):x for x in rd('DEVICES/latency.csv')}
K={'DeColorful-Net, processor':'dcn_a','DeColorful-Net, graphics card':'GPU','BT.709':'bt709','BT.709 + stretch':'bt709stretch','cv2decolor':'cv2decolor','Lu RT (code), plain':'lu_rt','Lu RT (brief), plain':'lu_rt_brief','Lu RT (brief), fast':'lu_rt_brief_fast','GPEP/COPD':'gpep_copd','Proposed, RGB only, plain':'ours_lite','Proposed, plain':'ours','Proposed, plain, single precision':'ours_f32','Proposed, RGB only, fast':'ours_lite_fast','Proposed, fast':'ours_fast','DeColorful-Net':'dcn_a'}
DV=('pc','laptop','pi5')
for r in txt(M['12'])[2:]:
    fps='in FPS' in r[0]; k=K[r[0].replace(', in FPS',', fast').replace('cv2decolor (OpenCV, C++)','cv2decolor')]
    for i,d in enumerate(DV):
        for j,z in enumerate((256,512,1024)):
            x=L.get((d,k,z)); eq(r[1+3*i+j],x and (1000/float(x['median_ms']) if fps else x['median_ms']),f'T12 {r[0]} {d} {z}')
done('12')
for x in rd('timing/bench_pc-GPU_20261228-0516.csv'):
    if x['stage']=='total': L['pc','GPU',int(x['size'])]=x
def two(c,x,w):
    if x is None: eq(c,None,w); return
    a,b=re.fullmatch(r'(.+) \((.+)\)',c).groups(); eq(a,x['median_ms'],w); eq(b,x['p95_ms'],w+' p95')
T=fill(txt(S['S51'])[1:],1); seen=set()
for r in T:
    z=int(r[0].split('×')[0]); k=K[r[1]]
    for d,c in zip(DV,r[2:]): two(c,L.get((d,k,z)),f'S51 {r[0]} {r[1]} {d}'); seen.add((d,k,z))
done('S51')
O={}
for d,f in zip(DV,('timing/bench_pc_0t_20261217-0302.csv','timing/bench_laptop_0t_20261228-0528.csv','timing/bench_pi5_0t_20261229-0112.csv')):
    for x in rd(f):
        if x['stage']=='total': O[d,x['method'],int(x['size'])]=x
for r in txt(S['S52'])[1:]:
    for d,c in zip(DV,r[1:]): two(c,O.get((d,K[r[0]],256)),f'S52 {r[0]} {d}')
done('S52')
P={(x['method'],int(x['size'])):x for x in rd('DEVICES/power.csv')}
for r in txt(M['13'])[1:]:
    x=P[K[r[0]],256]; w='T13 '+r[0]; eq(r[1],x['mean_wall_ms'],w); eq(r[2],1000/float(x['mean_wall_ms']),w+' fps'); eq(r[3],x['temp_peak_c'],w+' T'); eq(r[4],x['arm_mhz'],w+' MHz'); 
    if x['throttled_end']!='0x0' or x['throttle_flag']!='False': BAD.append((w,'throttled'))
done('13')
for r in fill(txt(S['S54'])[1:],1):
    x=P[K[r[1]],int(r[0].split('×')[0])]; w=f'S54 {r[0]} {r[1]}'
    for c,n in zip(r[2:],('frames','mean_wall_ms','p95_ms','temp_start_c','temp_peak_c','arm_mhz','rss_mb')): eq(c,x[n],w+' '+n)
done('S54')
LV={x['file']:x for x in rd('DEVICES/live.csv')}
DN={'PC':'pc','Laptop':'laptop','Raspberry Pi 5':'pi5'}
used=[]
for r in fill(txt(S['S55'])[1:],1):
    d=DN[r[0]]; src={'Video, every frame':'clip','Video, real time':'clip-rt','Camera':'cam'}[r[1]]; n=r[3].replace(',','')
    c=[x for x in LV.values() if x['device']==d and x['source']==src and x['frames']==n]; assert len(c)==1,(r,len(c)); x=c[0]; used.append(x['file']); w='S55 '+x['file']
    if (r[2]=='without')!=(x['rival_ms']=='nan'): BAD.append((w,r[2],x['rival_ms']))
    for cc,m in zip(r[4:],('seconds','processed_fps','dropped','bt709_ms','ours_ms','rival_ms','temp_max_c')):
        if m=='dropped' and src=='clip': eq(cc,None,w); continue
        eq(cc,x[m],w+' '+m)
done('S55')
for r in fill(txt(M['14'])[1:],1):
    d=DN[r[0]]; n=r[2].replace(',',''); c=[x for x in LV.values() if x['device']==d and x['frames']==n and x['source']!='clip']; assert len(c)==1,r; x=c[0]; w='T14 '+x['file']
    if (r[1]=='webcam')!=(x['source']=='cam') or x['rival_ms']!='nan': BAD.append((w,r[1],x['source']))
    for cc,m in zip(r[3:],('source_fps','processed_fps','dropped','ours_ms','temp_max_c')): eq(cc,x[m],w+' '+m)
done('14')
# video rules
RU={'None':'None (reference)','Average, α = 0.5':'EMA, alpha = 0.5','Average, α = 0.8':'EMA, alpha = 0.8','Lead > 10% of the range':"Hysteresis, lead > 10 % of the frame's score range (D19's rule)",'Lead > 10% of the range of the scores':"Hysteresis, lead > 10 % of the frame's score range (D19's rule)",'Lead > 0.025':'Hysteresis, lead > 0.025','Lead > 0.05':'Hysteresis, lead > 0.05','Lead > 0.1':'Hysteresis, lead > 0.1'}
V={(x['clip'],x['smoothing']):x for x in rd('D19S/table.csv')}
cl=lambda s:'Scene clip' if s.startswith('Made') else 'Recorded clip' if s.startswith('Recorded') else 'Demo clip'
for r in fill(txt(M['15'])[1:],1):
    x=V[cl(r[0]),RU[r[1]]]; w=f'T15 {r[0]} {r[1]}'; eq(r[2],x['switches_inside_scenes_per_100'],w); eq(r[3],x['never_followed'],w+' miss'); eq(r[4],x['mean_E'],w+' E')
done('15')
t=fill(txt(S['S56'])[1:],1)
for r in t:
    x=V[cl(r[0]),RU[r[1]]]; w=f'S56 {r[0]} {r[1]}'; eq(r[2],x['switches_per_100_frames'],w); eq(r[3],x['switches_inside_scenes_per_100'],w+' in'); eq(r[4],x['mean_E'],w+' E'); eq(r[5],x['changes_that_need_a_new_choice'],w+' need')
    m=re.fullmatch(r'(\S+) \((\S+)\)',r[6]); eq(m[1] if m else r[6],x['frames_until_followed_median'],w+' med'); eq(m[2] if m else r[6],x['frames_until_followed_max'],w+' max'); eq(r[7],x['never_followed'],w+' miss'); eq(r[8],x['E_change_in_the_first_half_second'],w+' dE')
done('S56')
# recognition
DS={(x['dataset'],x['classifier']):x for x in rd('DOWNSTREAM/table.csv')}; DS0={'UC Merced':'UCM','AID':'AID','Flowers-102':'Flowers102'}; CF={'MobileNetV3-L':'MobileNetV3-Large','ResNet-18':'ResNet-18'}
def pm(c,a,b,w): p,q=c.split('±'); eq(p,a,w); eq(q,b,w+' sd')
for r in fill(txt(M['16'])[1:],1):
    x=DS[DS0[r[0]],CF[r[1]]]; w=f'T16 {r[0]} {r[1]}'
    for c,n in zip(r[2:7],('rgb','bt709','cv2decolor','lu_rt','proposed')): pm(c,x[n+'_mean'],x[n+'_sd'],w+' '+n)
    eq(r[7],x['delta_vs_bt709'],w+' d'); eq(r[8],x['p_holm_vs_bt709'],w+' ps'); eq(r[9],x['picture_p_holm_vs_bt709'],w+' pi')
done('16')
OC={'BT.709':'bt709','cv2decolor':'cv2decolor','Lu RT (code)':'lu_rt'}
for r in fill(txt(S['S57'])[1:],2):
    x=DS[DS0[r[0]],r[1]]; n=OC[r[2]]; w=f'S57 {r[:3]}'; pm(r[3],x[n+'_mean'],x[n+'_sd'],w); pm(r[4],x['proposed_mean'],x['proposed_sd'],w+' prop'); eq(r[5],x['delta_vs_'+n],w+' d'); eq(r[6],x['p_holm_vs_'+n],w+' ps'); eq(r[7],x['picture_p_holm_vs_'+n],w+' pi')
done('S57')
PH={(x['dataset'],x['classifier'],x['arm']):x for x in rd('DOWNSTREAM_POSTHOC/table.csv')}
AR={'RGB-only variant':'RGB-only variant','Lu RT (brief)':'Lu RT (brief text)','Proposed':'Frozen method','One weighting (four cues)':'One fixed prototype (R, G, B + chroma cue)'}
AR['One weighting (R, G, B)']=next(a for _,_,a in PH if a.startswith('One fixed') and 'chroma' not in a)
AR['One weighting, 4 cues']=AR['One weighting (four cues)']; AR['One weighting, R, G, B']=AR['One weighting (R, G, B)']
n=0
for r in fill(txt(S['S58'])[1:],2):
    ds={'UC Merced-10':'UCM-10','AID-10':'AID-10'}.get(r[0]) or DS0[r[0]]; x=PH[ds,r[1],AR[r[2]]]; w=f'S58 {r[:3]}'; n+=1; pm(r[3],x['mean'],x['sd'],w)
    for c,m in zip(r[4:],('delta_vs_bt709','p_holm_vs_bt709','picture_p_holm_vs_bt709','delta_vs_proposed','p_holm_vs_proposed','picture_p_holm_vs_proposed')): eq(c,x[m],w+' '+m)
assert n==len(PH); done('S58')
for r in txt(M['17'])[2:]:
    for i,c in ((1,'MobileNetV3-Large'),(3,'ResNet-18')):
        w=f'T17 {r[0]} {c}'
        if r[0].startswith('Proposed'): x=DS['Flowers102',c]; eq(r[i],x['proposed_mean'],w); eq(r[i+1],x['delta_vs_bt709'],w+' d')
        else: x=PH['Flowers102',c,AR[r[0]]]; eq(r[i],x['mean'],w); eq(r[i+1],x['delta_vs_bt709'],w+' d')
done('17')
# S27.. S50
DM={x['arm']:x for x in rd('NEAR/dev_means.csv')}
for r in txt(S['S27'])[1:]:
    k=r[0].replace(' weightings',''); k={'Grid of Lu et al., 66':'Lu et al., 66'}.get(k,k); x=DM[k]; w='S27 '+k; eq(r[1],x['E'],w); eq(r[2],x['E_near'],w+' near'); eq(r[3],x['CCFR_near'],w+' ccfr')
done('S27')
DT={(x['measure'],x['a'],x['b']):x for x in rd('NEAR/dev_table.csv')}; n=0
for r in fill(txt(S['S28'])[1:],1):
    f=lambda s:{'Grid of Lu et al., 66':'Lu et al., 66'}.get(s,s); x=DT['E' if r[0].startswith('Random') else 'E_near',f(r[1]),f(r[2])]; w=f'S28 {r[:3]}'; n+=1
    eq(r[3],x['mean_a'],w); eq(r[4],x['mean_b'],w); eq(r[5].split(' ')[0],x['mean_diff'],w+' d'); l,h=ci(r[5]); eq(l,x['ci_lo'],w+' lo'); eq(h,x['ci_hi'],w+' hi'); a,b=r[6].split(':'); eq(a.strip(),x['wins_a'],w+' wa'); eq(b.strip(),x['wins_b'],w+' wb'); eq(r[7],x['r'],w+' r'); eq(r[8],x['p_holm'],w+' p')
assert n==len(DT); done('S28')
MS={x['method']:x for x in rd('TEST/method_sets.csv')}; SRC={'Our run':'run by us',"Authors' code, our run":'official code, run by us','Released images':"authors' released pictures"}
for r in fill(txt(S['S29'])[1:],1):
    x=MS[mn(r[1])]; w='S29 '+r[1]
    if SRC[r[0]]!=x['source']: BAD.append((w,r[0],x['source']))
    for c,s in zip(r[2:],('Color250','Cadik','Kodak-24')): eq(c,x[s] if x[s]!='0' else None,w+s)
done('S29')
for k,s in (('S30','Color250'),('S31','Cadik'),('S32','Kodak-24')):
    PW={(x['metric'],x['method']):x for x in rd(f'TEST/pairwise_{s}.csv')}; TB={x['method']:x for x in rd(f'TEST/table_{s}.csv')}
    rows=txt(S[k])[1:]
    if len(rows)!=len(TB)-1: BAD.append((k,len(rows),len(TB)))
    for r in rows:
        w=f'{k} {r[0]}'
        for i,m in ((1,'E'),(4,'CCPR'),(6,'CCFR'),(8,'CCPR_iso')):
            x=PW[m,mn(r[0])]; a=float(x['mean_a']),float(x['mean_b'])
            sg=-1 if abs(a[0]-float(TB[OURS][m]))<abs(a[1]-float(TB[OURS][m])) else 1
            if m=='E': eq(r[3],sg*float(x['r']),w+' r')
            eq(r[i],sg*float(x['mean_diff']),w+' '+m); eq(r[i+1],x['p_holm'],w+' '+m+' p')
    done(k)
for r,x in zip(txt(S['S33'])[1:],rd('CHECKS/lists.csv')):
    w='S33 '+r[0]
    if SD[r[0]]!=x['set']: BAD.append((w,))
    for i in range(5): eq(r[1+i],x[f'seed{i}'],w+str(i))
    pm(r[6],x['mean'],x['sd'],w); a,b=r[7].rsplit(', ',1); eq(b,x['E_best_other'],w+' other'); N[0]+=2
    if mn(a)!=x['best_other']: BAD.append((w,a))
    if r[8]!=x['lists_above_best_other']+' of 5': BAD.append((w,r[8]))
done('S33')
W={x['set']:x for x in rd('CHECKS/wins.csv')}
for r in txt(S['S34'])[1:]:
    x=W[SD[r[0]]]; w='S34 '+r[0]; n=int(x['distinct_images']); eq(r[1],n,w); eq(r[2],n-int(x['below_bt709']),w+' bt'); eq(r[3],x['above_gpep'],w+' gpep'); eq(r[4],x['above_every_other_method'],w+' all'); a,b=re.fullmatch(r'(\d+) \(below on (\d+)\)',r[5]).groups(); eq(a,x['above_rgb_only'],w+' rgb'); eq(b,x['below_rgb_only'],w+' rgb-')
done('S34')
G=defaultdict(list)
for x in rd('NEAR/published.csv'): G[x['image']].append(x)
mad=lambda X,a,b:sum(abs(float(x[a])-float(x[b])) for x in X)/len(X)
for r in txt(S['S35'])[1:]:
    X=G[r[0]] if r[0]!='All images' else sum(G.values(),[]); w='S35 '+r[0]; eq(r[1],mad(X,'CCPR_printed','CCPR_random'),w); eq(r[2],mad(X,'CCFR_printed','CCFR_random'),w+' f'); eq(r[3],mad(X,'CCFR_printed','CCFR_near'),w+' n')
done('S35')
NT={(x['set'],x['method']):x for x in rd('NEAR/table.csv')}; NP={(x['set'],x['method']):x for x in rd('NEAR/pairwise.csv')}
for r in txt(S['S36'])[2:]:
    for i,s in enumerate(('Color250','Cadik','Kodak-24')):
        x=NT.get((s,mn(r[0]))); q=NP.get((s,mn(r[0]))); w=f'S36 {r[0]} {s}'; eq(r[1+3*i],x and x['E_near'],w); eq(r[2+3*i],x and x['CCFR_near'],w+' f'); eq(r[3+3*i],q and q['p_holm'],w+' p')
done('S36')
DF={'ΔL∗ ≤ 0.5':'dL* <= 0.5','ΔL∗ ≤ 1':'dL* <= 1','ΔL∗ ≤ 2 (used)':'dL* <= 2 (reference)','ΔL∗ ≤ 3':'dL* <= 3','ΔL∗ ≤ 5':'dL* <= 5','Δ(BT.709) ≤ 2':'d(BT.709 luma) <= 2'}
E2={(x['set'],x['definition']):x for x in rd('TEST/E2.csv')}
for r in fill(txt(S['S37'])[1:],1):
    x=E2[SD[r[0]],DF[r[1]]]; w=f'S37 {r[0]} {r[1]}'; eq(r[2],x['CCPR_iso_proposed'],w); eq(r[3],x['CCPR_iso_best_baseline'],w+' rgb'); eq(r[5],x['CCPR_iso_best_other_authors'],w+' oth'); eq(r[6],x['rank_of_proposed'],w+' rank'); eq(r[7],x['kendall_tau_vs_reference'],w+' tau'); N[0]+=1
    if mn(r[4])!=x['best_other_authors']: BAD.append((w,r[4],x['best_other_authors']))
done('S37')
for r,x in zip(txt(S['S38'])[1:],rd('TEST/E3.csv')):
    for c,n in zip(r[1:],(1,5,10,20,40)): eq(c,x[f'collapsed_below_{n}'],f'S38 {r[0]} {n}')
done('S38')
for r,x in zip(fill(txt(S['S39'])[1:],1),rd('TESTDIAG/clipping.csv')):
    w=f'S39 {r[:2]}'
    if SD[r[0]]!=x['set'] or ('RGB' in r[1])!=('RGB-only' in x['method']): BAD.append((w,))
    for c,n in zip(r[2:],('median_pct','mean_pct','mean_above_1_pct','mean_below_0_pct','images_over_10_pct','images_over_25_pct')): eq(c,x[n],w+n)
done('S39')
C10={(x['set'],x['metric']):x for x in rd('TESTDIAG/cap10.csv')}
for r in fill(txt(S['S40'])[1:],1):
    m={'CCPR-iso':'CCPR_iso','Clipped pixels (%)':'clipped_pct'}.get(r[1],r[1]); x=C10[SD[r[0]],m]; w=f'S40 {r[:2]}'; eq(r[2],x['frozen'],w); eq(r[3],x['cap10'],w); l,h=ci(r[4]); eq(l,x['ci_lo'],w+' lo'); eq(h,x['ci_hi'],w+' hi'); eq(r[5],None if r[5]=='–' and m=='clipped_pct' else x['p_holm'],w+' p')
done('S40')
for r,x in zip(fill(txt(S['S41'])[1:],2),rd('QUAL/brisque_correlation.csv')):
    w=f'S41 {r[0]} {r[2]}'
    if SD[r[0]]!=x['set'] or ('Clipped' in r[2])!=('clipped' in x['against']): BAD.append((w,))
    eq(r[1],x['n'],w); eq(r[3],x['spearman_rho'],w+' rho'); eq(r[4],x['p_holm'],w+' p'); eq(r[5],x['median_penalty'],w+' med')
done('S41')
TA={x['threshold']:x for x in rd('CHECKS/single_tau.csv')}; OB={(x['experiment'],x['measure']):x for x in rd('NEAR/observers.csv')}
for r in txt(S['S43'])[2:]:
    for i,ex in ((1,'ref-accuracy'),(3,'no_ref-preference')): eq(r[i],TA[r[0]][ex],f'S43 {r[0]} {ex}'); eq(r[i+1],OB[ex,f'E_near_t{r[0]}']['mean_tau'],f'S43 {r[0]} {ex} near')
done('S43')
x=rd('S1/table.csv')[0]
for r,n in zip(txt(S['S47'])[1:],('pct_ge2_separated','pct_ge2_within_eps','mean_L1_two_best','mean_valley_depth','pct_mid_below_both')): eq(r[1],x[n],'S47 '+r[0])
done('S47')
for k,f,cs in (('S48','EQUIV',('n_images','frozen_files','comparisons','different_picks','max_grey_difference')),('S49','EQUIV_LU',('n_images','different_picks','max_grey_difference','8bit_pixels_that_differ'))):
    for r,x in zip(txt(S[k])[1:],rd(f+'/table.csv')):
        for c,n in zip(r[1:],cs): eq(c,x[n],f'{k} {r[0]} <- {x["images"]} {n}')
    done(k)
for r,d in zip(txt(S['S50'])[1:],DV):
    X=rd(f'DEVICES/check_{d}.csv'); w='S50 '+r[0]; eq(r[1],len(X),w); eq(r[2],sum(x['fast_same_pick']!='1' for x in X),w+' fast')
    if d!='pc': eq(r[3],sum(x['pc_same_pick']!='1' for x in X),w+' pc'); eq(r[4],max(float(x['pc_max_difference']) for x in X),w+' diff')
done('S50')
for r,x in zip(txt(S['S53'])[1:],rd('S7/table.csv')):
    for c,n in zip(r[1:],('MACs','t_med_ms','t_p95_ms','share_of_total_pct','peak_memory_MB')): eq(c,x[n],f'S53 {r[0]} {n}')
done('S53')

print(f'\n{TOT[0]} tables, {TOT[1]} values, {TOT[2]} wrong')
