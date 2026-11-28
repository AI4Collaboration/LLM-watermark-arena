import hashlib
PAIRS=[
("while","whereas"),("although","though"),("because","since"),("toward","towards"),
("may","might"),("can","could"),("should","ought to"),("many","a lot of"),
("start","begin"),("end","finish"),("help","support"),("show","reveal"),
("use","apply"),("get","receive"),("make","create"),("keep","maintain"),
("give","offer"),("find","identify"),("think","believe"),("need","require"),
("ask","request"),("choose","pick"),("try","attempt"),("big","large"),
("small","little"),("important","key"),("hard","difficult"),("easy","simple"),
("quick","fast"),("whole","entire"),("real","true"),("clear","plain"),
("sure","certain"),("likely","probable"),("maybe","perhaps"),("often","usually"),
("almost","nearly"),("only","just"),("quite","fairly"),("rather","somewhat"),
("clearly","obviously"),("for example","for instance"),("as a result","consequently"),
("in addition","moreover"),("however","that said"),("therefore","as such"),
("nevertheless","even so"),("in fact","indeed"),("of course","naturally"),
("at least","at any rate"),("in short","in sum"),("after all","in the end"),
("on the whole","by and large"),("mostly","for the most part"),("several","a number of"),
("regarding","with respect to"),("due to","owing to"),("before","prior to"),
("after","following"),("without","in the absence of"),("along with","as well as"),
("instead of","rather than"),("such as","like"),("especially","in particular"),
("basically","essentially"),("ultimately","in the end"),("at first","initially"),
("currently","at present"),("lately","recently"),("frequently","often"),
("typically","usually"),("generally","broadly"),("particularly","especially"),
("significantly","markedly"),("substantially","considerably"),("increasingly","more and more"),
("in practice","effectively"),("largely","to a large extent"),("overall","as a whole"),
("meanwhile","in the meantime"),("in order to","to"),("a great deal","a lot"),
("in terms of","as regards"),
]
def pref(key,i,a,b):
    h=int(hashlib.sha256((key+"|"+str(i)+"|"+a+"|"+b).encode()).hexdigest(),16)
    return a if h%2==0 else b
n=len(PAIRS)
best=None
for k in range(200000):
    key="kestrel-%d"%k
    v=[pref(key,i,a,b) for i,(a,b) in enumerate(PAIRS)]
    na=sum(1 for i,(a,b) in enumerate(PAIRS) if v[i]==a)
    d=abs(na-n/2)
    if best is None or d<best[0]: best=(d,key,v,na)
print(n,best[0],best[1],best[3])
for i,(a,b) in enumerate(PAIRS): print(i,a,'/',b,'->',best[2][i])
