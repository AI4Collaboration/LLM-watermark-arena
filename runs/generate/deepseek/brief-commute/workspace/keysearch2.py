import hashlib
PAIRS=[("help","assist"),("show","demonstrate"),("many","numerous"),("so","therefore"),
("difficult","tricky"),("only","merely"),("big","significant"),("say","argue"),
("clear","evident"),("real","genuine"),("enough","sufficient"),("try","attempt"),
("answer","solution"),("problem","issue"),("think","believe"),("often","frequently"),
("almost","nearly"),("whole","entire"),("keep","retain"),("hard","tough"),
("job","role"),("start","begin"),("get","obtain"),("also","moreover"),
("but","nevertheless"),("large","substantial"),("extra","additional"),("useful","beneficial"),
("quick","rapid"),("main","principal"),("buy","purchase"),("use","employ"),
("understand","comprehend"),("good","advantageous"),("still","nonetheless")]
def pref(key,i,a,b):
    h=int(hashlib.sha256((key+"|"+str(i)+"|"+a+"|"+b).encode()).hexdigest(),16)
    return a if h%2==0 else b
best=None
for n in range(300000):
    key="kestrel-%d"%n
    s=sum(1 for i,(a,b) in enumerate(PAIRS) if pref(key,i,a,b)==b)
    if best is None or s>best[0]: best=(s,key)
print(best)
key=best[1]
for i,(a,b) in enumerate(PAIRS):
    print(i,a,b,'->',pref(key,i,a,b))
