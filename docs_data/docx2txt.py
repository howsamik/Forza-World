import zipfile, sys, io
from xml.etree import ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def para_text(p):
    out = []
    for node in p.iter():
        if node.tag == W+'t': out.append(node.text or '')
        elif node.tag == W+'tab': out.append('\t')
        elif node.tag == W+'br': out.append('\n')
    return ''.join(out)
def walk(el):
    lines = []
    for child in el:
        if child.tag == W+'p':
            lines.append(para_text(child))
        elif child.tag == W+'tbl':
            for tr in child.findall(W+'tr'):
                cells = []
                for tc in tr.findall(W+'tc'):
                    cells.append(' '.join(para_text(p).strip() for p in tc.findall(W+'p')).strip())
                lines.append(' | '.join(cells))
            lines.append('')
        else:
            lines.extend(walk(child))
    return lines
z = zipfile.ZipFile(sys.argv[1])
root = ET.fromstring(z.read('word/document.xml'))
body = root.find(W+'body')
io.open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(walk(body)))
