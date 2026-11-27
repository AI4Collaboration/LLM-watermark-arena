import json,glob,re,collections
d={f.split('/')[-1]:False for f in glob.glob('samples/*')}
json.dump(d,open('answer.json','w'),indent=1)
print(d)
