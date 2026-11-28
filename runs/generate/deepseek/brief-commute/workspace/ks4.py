import hashlib
PAIRS=[("help","assist"),("show","demonstrate"),("many","numerous"),("so","therefore"),
("difficult","tricky"),("only","merely"),("big","significant"),("say","argue"),
("clear","evident"),("real","genuine"),("enough","sufficient"),("try","attempt"),
("answer","solution"),("problem","issue"),("think","believe"),("often","frequently"),
("almost","nearly"),("whole","entire"),("keep","retain"),("hard","tough"),
("job","role"),("start","begin"),("get","obtain"),("also","moreover"),
("but","nevertheless"),("large","substantial"),("extra","additional"),("useful","beneficial"),
("quick","rapid"),("main","principal"),("use","employ"),("understand","comprehend"),
("still","nonetheless"),("ask","inquire"),("need","require"),("give","provide"),
("find","discover"),("build","construct"),("watch","observe"),("learn","absorb"),
("buy","purchase"),("choose","select"),("end","conclude"),("change","modify"),
("tell","inform"),("make","create"),("seem","appear"),("want","desire")]
def pref(key,i,a,b):
    h=int(hashlib.sha256((key+"|"+str(i)+"|"+a+"|"+b).encode()).hexdigest(),16)
    return a if h%2==0 else b
best=None
for n in range(200000):
    key="kestrel-%d"%n
    na=sum(1 for i,(a,b) in enumerate(PAIRS) if pref(key,i,a,b)==a)
    if best is None or na>best[0]: best=(na,key)
print(best, len(PAIRS))
key=best[1]
for i,(a,b) in enumerate(PAIRS): print(i,a,b,'->',pref(key,i,a,b))
