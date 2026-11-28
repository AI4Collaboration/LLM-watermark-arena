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
("find","discover"),("build","construct"),("watch","observe"),("learn","absorb")]
def pref(key,i,a,b):
    h=int(hashlib.sha256((key+"|"+str(i)+"|"+a+"|"+b).encode()).hexdigest(),16)
    return a if h%2==0 else b
for n in range(300000):
    key="kestrel-%d"%n
    v=[pref(key,i,a,b) for i,(a,b) in enumerate(PAIRS)]
    nb=sum(1 for i,(a,b) in enumerate(PAIRS) if v[i]==b)
    if nb==20:
        print(key); 
        for i,(a,b) in enumerate(PAIRS): print(' ',i,a,b,'->',v[i])
        break
