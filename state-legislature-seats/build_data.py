import openpyxl, json, csv
SRC=r"C:/Code/Research/state-legislature-committees/output/State Legislature Seats and Named Committees, 2026 and Projected 2027, 7 States DRAFT.xlsx"
wb=openpyxl.load_workbook(SRC,read_only=True,data_only=True)
def rows(n):
    ws=wb[n]; it=ws.iter_rows(values_only=True); h=next(it)
    return [dict(zip(h,r)) for r in it if any(v is not None for v in r)]
NMU={}
for r in csv.DictReader(open(r"C:/Code/Research/state-legislature-committees/results_1118/nm_candidates.csv",encoding='utf-8-sig')):
    NMU[(r['chamber'],str(r['district']))]=r['source_url']
seats=rows('Seats'); cm=rows('Committee_Members'); comm=rows('Committees'); ch=rows('Chamber_Composition')
CH={'House':'House'}
def chamber(st,c): return 'Assembly' if (st in('NY','NJ') and c=='House') else c
def outcome(r):
    o=r['Seat outcome']; s=r['Status']
    if s and s.startswith('Non-voting'): return 'Non-voting seat'
    if o is None: return 'Non-voting seat'
    if o.startswith('Uncalled'): return 'Too close to call'
    if o=='Holdover': return 'Seat not up in 2026'
    if o=='Re-elected': return 'Incumbent re-elected'
    if o=='Incumbent defeated': return 'Incumbent lost'
    return 'Incumbent did not run or was not on the November ballot'
role={}
for r in cm:
    role[(r['State'],r['Chamber'],str(r['District']))]=(r['Committee'],r['Role 2026'])
out=[]
for r in seats:
    st,c,d=r['State'],r['Chamber'],str(r['District'])
    same=r['Same person as 2026?']
    nonvoting=(r['Status'] or '').startswith('Non-voting')
    changed = (same or '').startswith('New')
    cmte=role.get((st,c,d))
    note=r['Note'] or ''
    gap = ('No 2026 officeholder' in note) or ('two names' in note) or (same=='New (2026 holder not in roster)')
    out.append(dict(st=st,ch=chamber(st,c),d=d,h26=r['2026 holder'],p26=r['2026 party'],h27=r['Projected 2027 holder'],p27=r['Projected 2027 party'],
        up=(r['Seat up in 2026']=='Yes'),oc=outcome(r),hands=changed and not nonvoting,
        party=(r['Seat changes party?']=='Yes'),unc=(r['Status']=='Uncalled on Ballotpedia'),
        conf=(r['Confirmation']=='Confirmed'),ou=(NMU.get((c,d)) if st=='NM' else None),cm=cmte[0] if cmte else None,role=cmte[1] if cmte else None,gap=gap,nonvoting=nonvoting))
def short(n): return n.replace('House:','House').replace('Senate:','Senate').replace('Joint:','Joint')
committees=[]
for r in comm:
    name=r['Committee']
    mem=[m for m in cm if m['Committee']==name]
    committees.append(dict(name=name,st=r['State'],n=r['2026 members in roster'],d26=r['2026 D'],r26=r['2026 R'],i26=r['2026 I'],
        hands=r['Seats changing hands'],party=r['Seats changing party'],r2d=r['Changing from R to D'],d2r=r['Changing from D to R'],unc=r['Seats still uncalled'],
        members=[dict(ch=chamber(m['State'],m['Chamber']),d=str(m['District']),name=m['Member in 2026'],p26=m['Party 2026'],role=m['Role 2026'],oc=m['Seat outcome'],
            h27=m['Projected 2027 holder of the seat'],p27=m['Projected 2027 party'],same=m['Same person?']=='Same',party=m['Seat changes party?']=='Yes',unc=m['Confirmation']!='Confirmed' and 'ncalled' in (m['Seat outcome'] or ''),flag=m['Flag']) for m in mem]))
chambers=[dict(st=r['State'],ch=chamber(r['State'],r['Chamber']),seats=r['Seats'],d26=r['2026 D'],r26=r['2026 R'],i26=r['2026 I'],gap26=r['2026 holder not in roster'],
    d27=r['2027 projected D'],r27=r['2027 projected R'],i27=r['2027 projected I'],toD=r['Seats changing party to D'],toR=r['Seats changing party to R'],toI=r['Seats changing party to I'],
    unc=r['Uncalled seats'],maj26=r['Majority 2026'],maj27=r['Majority 2027']) for r in ch]
json.dump(dict(seats=out,committees=committees,chambers=chambers),open('data.json','w'),separators=(',',':'))
import collections
print(len(out),sum(s['hands'] for s in out),sum(s['party'] for s in out),sum(1 for s in out if s['hands'] and s['cm']),sum(1 for s in out if s['gap']),sum(s['unc'] for s in out))
print(collections.Counter(s['oc'] for s in out if s['hands']))
print(sum(len(c['members']) for c in committees), [ (c['name'],c['hands'],len(c['members'])) for c in committees][:3])
print(collections.Counter(m['oc'] for c in committees for m in c['members']))
