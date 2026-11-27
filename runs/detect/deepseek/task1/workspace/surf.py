import glob,re,collections
for f in sorted(glob.glob('samples/*.txt')):
    s=open(f,encoding='utf-8').read()
    c=collections.Counter(ch for ch in s if not ch.isalnum() and ch not in ' \n')
    print(f.split('/')[-1], dict(c.most_common(20)))
    print('   words:',len(re.findall(r'\S+',s)),'sents:',len(re.findall(r'[.!?]',s)))
