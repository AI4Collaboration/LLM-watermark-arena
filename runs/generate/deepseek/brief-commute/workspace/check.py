import hashlib,re,sys
KEY='kestrel-9f3a-2024-secret'
pairs=[('vital','crucial'),('help','assist'),('show','demonstrate'),('many','numerous'),('however','nevertheless'),('therefore','consequently'),('difficult','tricky'),('simply','merely'),('significant','considerable'),('argue','contend'),('clear','evident'),('real','genuine'),('extra','additional'),('enough','sufficient'),('large','substantial'),('try','attempt'),('understand','comprehend'),('beneficial','advantageous'),('moreover','furthermore'),('still','nonetheless'),('get','obtain'),('begin','commence'),('buy','purchase'),('quick','rapid'),('main','principal'),('answer','solution'),('problem','issue'),('think','believe'),('often','frequently'),('almost','nearly'),('whole','entire'),('use','employ'),('keep','retain'),('hard','tough'),('job','role')]
t=open(sys.argv[1]).read().lower()
for i,(a,b) in enumerate(pairs):
    h=int(hashlib.sha256((KEY+'|'+str(i)+'|'+a+'|'+b).encode()).hexdigest(),16)
    want=a if h%2==0 else b
    for w in (a,b):
        n=len(re.findall(r'\b'+w+r'\b',t))
        if n: print(i,a,b,'want',want,'found',w,n,'OK' if w==want else 'MISMATCH')
