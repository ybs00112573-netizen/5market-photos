import csv,os,sys,time,urllib.request
os.makedirs('photos',exist_ok=True)
ok=fail=0; log=[]
for r in csv.DictReader(open('tools/urls.csv',encoding='utf-8')):
    out=os.path.join('photos',r['file'])
    if os.path.exists(out) and os.path.getsize(out)>1000: ok+=1; continue
    try:
        req=urllib.request.Request(r['url'],headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.visitkorea.or.kr/'})
        data=urllib.request.urlopen(req,timeout=30).read()
        if len(data)<1000: raise Exception('too small')
        open(out,'wb').write(data); ok+=1
    except Exception as e:
        fail+=1; log.append(f"{r['no']}\t{r['name']}\t{r['url']}\t{e}")
    time.sleep(0.3)
open('tools/fetch_log.txt','w',encoding='utf-8').write(f"ok={ok} fail={fail}\n"+"\n".join(log))
print('ok',ok,'fail',fail)
