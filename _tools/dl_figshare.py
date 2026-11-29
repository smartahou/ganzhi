# -*- coding: utf-8 -*-
import urllib.request, ssl, time, sys
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
OUT=r'C:\projects\ganzhi\_tools\sd_quake.xlsx'
loc={'u':None}
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,hdrs,newurl):
        loc['u']=newurl; return None
def attempt():
    loc['u']=None
    op=urllib.request.build_opener(NoRedir, urllib.request.HTTPSHandler(context=ctx))
    try:
        op.open(urllib.request.Request('https://ndownloader.figshare.com/files/67008989',
            headers={'User-Agent':UA,'Referer':'https://figshare.com/','Accept':'application/octet-stream,*/*','Connection':'close'}),timeout=40)
    except urllib.error.HTTPError as he:
        pass
    except Exception:
        pass
    return loc['u']
for i in range(120):
    u=attempt()
    if u and 'cloudflarestorage' in u:
        print('HIT try',i,'signing...',flush=True)
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=180,context=ctx).read()
            if len(b)>100000:
                open(OUT,'wb').write(b); print('DOWNLOADED',len(b),'bytes',flush=True); sys.exit(0)
            else:
                print('short',len(b),flush=True)
        except Exception as e:
            print('dl err',e,flush=True)
    time.sleep(0.6)
print('FAILED after tries',flush=True)
