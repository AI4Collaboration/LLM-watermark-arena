import sys, detect
t=detect.normalize(open(sys.argv[1]).read())
ok=bad=0
for i,(a,b) in enumerate(detect.PAIRS):
    ca,cb=detect.count(a,t),detect.count(b,t)
    if ca or cb:
        p=detect.preferred(detect.KEY,i,a,b)
        good=(ca and p==a) or (cb and p==b)
        ok+=bool(good); bad+= (not good)
        print(i,a,ca,b,cb,'pref',p,'OK' if good else 'BAD')
print('ok',ok,'bad',bad,'score',detect.score(open(sys.argv[1]).read()))
