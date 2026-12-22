"""Provider-only credential acquisition. No outbound operation in 6A.1.1."""
import os,re,hashlib
KEY_NAME="OPENROUTER_API_KEY"
def _read(path):
    try:
        lines=path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError,UnicodeError):
        return ""
    values=[]
    for line in lines:
        name,sep,value=line.partition("=")
        if name.strip()==KEY_NAME and sep:
            value=value.strip()
            if len(value)>=2 and value[0] in ("'",'"') and value[-1]==value[0]:
                value=value[1:-1]
            values.append(value)
    return values[0] if len(values)==1 else ""



def probe(path=None):
    value=os.environ.pop(KEY_NAME,None)
    if value is None:
        value=_read(path) if path else ""
    return bool(re.fullmatch(r"[!-~]{16,512}",value)),len(value),hashlib.sha256(value.encode()).digest()
