import csv,os,time,urllib.request,io,json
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
CROP=0.12
done_crop=set(open('tools/cropped.txt',encoding='utf-8').read().split('\n')) if os.path.exists('tools/cropped.txt') else set()
def crop_mark(path):
    im=Image.open(path).convert('RGB')
    im=im.crop((0,0,im.width,round(im.height*(1-CROP))))
    im.save(path,'JPEG',quality=82,optimize=True,progressive=True)
fetched=json.load(open('tools/fetched.json',encoding='utf-8')) if os.path.exists('tools/fetched.json') else {}
ok=fail=sh=cr=re=0; log=[]
for r in csv.DictReader(open('tools/urls.csv',encoding='utf-8')):
    out=os.path.join('photos',r['file'])
    stale = fetched.get(r['file']) not in (None, r['url'])
    if stale:
        done_crop.discard(r['file']); re+=1
    if stale or not (os.path.exists(out) and os.path.getsize(out)>1000):
        try:
            req=urllib.request.Request(r['url'],headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.visitkorea.or.kr/'})
            data=urllib.request.urlopen(req,timeout=30).read()
            if len(data)<1000: raise Exception('too small')
            open(out,'wb').write(data); fetched[r['file']]=r['url']; time.sleep(0.3)
        except Exception as e:
            fail+=1; log.append(f"{r['no']}\t{r['name']}\t{r['url']}\t{e}"); continue
    ok+=1
    if shrink(out): sh+=1
    if r.get('cp')=='Type1' and r['file'] not in done_crop:
        try: crop_mark(out); done_crop.add(r['file']); cr+=1
        except Exception as e: log.append(f"crop fail {r['file']} {e}")
json.dump(fetched,open('tools/fetched.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
open('tools/cropped.txt','w',encoding='utf-8').write('\n'.join(sorted(x for x in done_crop if x)))
tot=sum(os.path.getsize(os.path.join('photos',f)) for f in os.listdir('photos'))
open('tools/fetch_log.txt','w',encoding='utf-8').write(f"ok={ok} fail={fail} shrunk={sh} cropped={cr} replaced={re} totalMB={tot/1048576:.1f}\n"+"\n".join(log))
print('ok',ok,'fail',fail,'shrunk',sh,'MB',round(tot/1048576,1))
