import csv,os,time,urllib.request,io
from PIL import Image
os.makedirs('photos',exist_ok=True)
MAXW=1000
def shrink(path):
    try:
        im=Image.open(path)
        if im.width<=MAXW and os.path.getsize(path)<250000: return False
        im=im.convert('RGB')
        if im.width>MAXW: im=im.resize((MAXW,round(im.height*MAXW/im.width)),Image.LANCZOS)
        im.save(path,'JPEG',quality=80,optimize=True,progressive=True); return True
    except Exception as e:
        print('shrink fail',path,e); return False
ok=fail=sh=0; log=[]
for r in csv.DictReader(open('tools/urls.csv',encoding='utf-8')):
    out=os.path.join('photos',r['file'])
    if not (os.path.exists(out) and os.path.getsize(out)>1000):
        try:
            req=urllib.request.Request(r['url'],headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.visitkorea.or.kr/'})
            data=urllib.request.urlopen(req,timeout=30).read()
            if len(data)<1000: raise Exception('too small')
            open(out,'wb').write(data); time.sleep(0.3)
        except Exception as e:
            fail+=1; log.append(f"{r['no']}\t{r['name']}\t{r['url']}\t{e}"); continue
    ok+=1
    if shrink(out): sh+=1
tot=sum(os.path.getsize(os.path.join('photos',f)) for f in os.listdir('photos'))
open('tools/fetch_log.txt','w',encoding='utf-8').write(f"ok={ok} fail={fail} shrunk={sh} totalMB={tot/1048576:.1f}\n"+"\n".join(log))
print('ok',ok,'fail',fail,'shrunk',sh,'MB',round(tot/1048576,1))
