import hashlib, itertools, math
PAIRS=[("vital","crucial",25,45),("help","assist",300,20),("show","demonstrate",250,30),
("many","numerous",500,25),("however","nevertheless",200,25),("therefore","consequently",60,20),
("difficult","tricky",120,15),("simply","merely",90,30),("significant","considerable",90,30),
("argue","contend",40,8),("clear","evident",150,25),("real","genuine",300,25),
("extra","additional",60,60),("enough","sufficient",150,25),("large","substantial",200,30),
("try","attempt",200,50),("understand","comprehend",150,8),("beneficial","advantageous",25,8),
("moreover","furthermore",30,20),("still","nonetheless",300,15),("get","obtain",600,30),
("begin","commence",120,8),("buy","purchase",80,50),("quick","rapid",80,40),
("main","principal",150,20),("answer","solution",100,80),("problem","issue",150,150),
("think","believe",400,150),("often","frequently",150,40),("almost","nearly",150,80),
("whole","entire",120,60),("use","employ",400,25),("keep","retain",200,25),
("hard","tough",150,50),("job","role",150,120)]
def pref(key,i,a,b):
    h=int(hashlib.sha256((key+"|"+str(i)+"|"+a+"|"+b).encode()).hexdigest(),16)
    return a if h%2==0 else b
best=None
for n in range(400000):
    key="kestrel-%d"%n
    tot=0; cnt=0
    for i,(a,b,fa,fb) in enumerate(PAIRS):
        p=pref(key,i,a,b)
        f=fa if p==a else fb
        tot+= math.log(f/(fa+fb))
        cnt+=1
    if best is None or tot>best[0]: best=(tot,key)
print(best)
key=best[1]
for i,(a,b,fa,fb) in enumerate(PAIRS):
    print(i,a,b,'->',pref(key,i,a,b))
