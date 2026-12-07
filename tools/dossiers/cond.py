import re,sys
def cond(path, skip=('9.',), cell=110, start=None, end=None, srcw=90):
    t=open(path).read()
    t=re.sub(r'\(\s*https?://[^)]*\)','',t)
    t=re.sub(r'\[https?://[^\]]*\]','',t)
    t=re.sub(r'<br>\s*','; ',t)
    t=re.sub(r'\n\s*\n+','\n',t)
    t=t.replace('`','')
    out=[]
    for line in t.split('\n'):
        if line.startswith('|'):
            cells=[c.strip()[:cell] for c in line.strip('|').split('|')]
            line='| '+' | '.join(cells)
        out.append(line)
    t='\n'.join(out)
    return t
if __name__=='__main__':
    p=sys.argv[1]; a=sys.argv[2]; b=sys.argv[3] if len(sys.argv)>3 else None
    t=cond(p)
    i=t.find(a); j=t.find(b,i+1) if b else len(t)
    print(t[i:j])
