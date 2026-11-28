import hashlib
# (common, rare) pairs with clear frequency asymmetry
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
("tell","inform"),("make","create"),("seem","appear"),("want","desire"),
("good","advantageous"),("let","permit"),("way","manner"),("idea","notion"),
("plan","strategy"),("work","labour"),("pay","compensate"),("talk","converse"),
("look","examine"),("put","place"),("take","acquire"),("give up","abandon")]
def pref(key,i,a,b):
    h=int(hashlib.sha256((key+"|"+str(i)+"|"+a+"|"+b).encode()).hexdigest(),16)
    return a if h%2==0 else b
best=None
for n in range(400000):
    key="kestrel-%d"%n
    v=[pref(key,i,a,b) for i,(a,b) in enumerate(PAIRS)]
    nb=sum(1 for i,(a,b) in enumerate(PAIRS) if v[i]==b)
    if best is None or nb>best[0]: best=(nb,key,v)
print(best[0],best[1],len(PAIRS))
for i,(a,b) in enumerate(PAIRS): print(i,a,b,'->',best[2][i])
