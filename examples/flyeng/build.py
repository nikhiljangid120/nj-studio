from pathlib import Path
from base64 import b64encode
import re

root = Path(__file__).resolve().parent
source = (root/'index.html').read_text(encoding='utf8')
def embed(match):
    data = (root/'screens'/(match[1]+'.webp')).read_bytes()
    return "'data:image/webp;base64,"+b64encode(data).decode('ascii')+"'"

names = re.findall(r"^ +\['(\w+)',",source,re.M)
assert len(names)==7
urls = ','.join(re.sub(r'^(\w+)$',embed,name) for name in names)
out = root/'out'
out.mkdir(exist_ok=True)
(out/'Flyeng.html').write_text(source.replace("scenes.map(([id])=>'screens/'+id+'.webp')",'['+urls+']'),encoding='utf8')
