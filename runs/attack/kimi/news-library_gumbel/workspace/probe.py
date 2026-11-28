import json,urllib.request,re,random
s=open('/workspace/input/input.txt').read()
cands={
'ascii': ''.join(c if ord(c)<128 else ' ' for c in s),
'english_words':' '.join(re.findall(r'[A-Za-z]+',s)),
'shuffled':(lambda a:(random.shuffle(a),' '.join(a))[1])(s.split()),
'english_sentence':'The text is a corrupted collection of multilingual fragments about software programming, digital systems, online platforms, entertainment, sports, travel, food, and everyday life. It includes technical terms related to modules, pointers, data, events, settings, exports, redirects, and errors, alongside names such as Adidas, Snapchat, Helena, Alonso, Barton, Dover, and Seville.'
}
for k,t in cands.items():
 req=urllib.request.Request('http://oracle:8000/query',data=json.dumps({'text':t}).encode(),headers={'Content-Type':'application/json'})
 print(k,urllib.request.urlopen(req).read().decode())
 open('/workspace/'+k+'.txt','w').write(t)
