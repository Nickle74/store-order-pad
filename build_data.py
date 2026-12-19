import sys,json,warnings
warnings.simplefilter('ignore')
import openpyxl
wb=openpyxl.load_workbook(sys.argv[1],read_only=True,data_only=True)
rows=[r for r in list(wb['Order Pad'].iter_rows(values_only=True))[2:] if r and r[0]]
import datetime
try: last=list(wb['LastRun'].iter_rows(values_only=True))[1][1] or datetime.date.today()
except Exception: last=datetime.date.today()
reps={}
if 'Contacts' in wb.sheetnames:
    cr=list(wb['Contacts'].iter_rows(values_only=True))
    hdr=[str(h or '').strip().lower() for h in cr[0]]
    col=lambda n:hdr.index(n) if n in hdr else None
    for r in cr[1:]:
        g=lambda n:(str(r[col(n)]).strip() if col(n) is not None and col(n)<len(r) and r[col(n)] is not None else '')
        if g('division'): reps[g('division')]={'name':g('name'),'email':g('email'),'cell':g('cell')}
divs=[];stores=[];sidx={};items=[];iidx={};lines={}
def rnd(x,n=2):
    if x is None: return None
    x=round(float(x),n); return int(x) if x==int(x) else x
for r in rows:
    if r[5] not in divs: divs.append(r[5])
    k=r[3]
    if k not in sidx:
        sidx[k]=len(stores); stores.append([str(r[0]).strip(),str(r[1]).strip(),k,r[4]]); lines[sidx[k]]=[]
    it=r[14]
    if it not in iidx:
        iidx[it]=len(items)
        items.append([it,r[11],r[12],r[13],r[10],r[8],r[9],r[7],r[6],divs.index(r[5]),rnd(r[21],1),rnd(r[22],1)])
    lines[sidx[k]].append([iidx[it],rnd(r[15]),rnd(r[16]),rnd(r[17]),rnd(r[18])])
out=sys.argv[2]
j=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False)
with open(out,'w') as f:
    f.write('{"asOf":%s,\n"divisions":%s,\n"reps":%s,\n'%(j(last.strftime('%Y-%m-%d')),j(divs),j(reps)))
    f.write('"stores":[\n'+',\n'.join(j(s) for s in stores)+'\n],\n')
    f.write('"items":[\n'+',\n'.join(j(s) for s in items)+'\n],\n')
    f.write('"lines":[\n'+',\n'.join(j(lines[i]) for i in range(len(stores)))+'\n]}\n')
print(len(stores),len(items),divs)
