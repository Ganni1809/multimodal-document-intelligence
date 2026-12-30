import base64
import binascii
import re
import fitz

def extract(encoded,ocr=False):
    if len(encoded)>7_000_000: raise ValueError("Document too large")
    try: raw=base64.b64decode(encoded,validate=True)
    except (binascii.Error,ValueError): raise ValueError("Invalid base64") from None
    if not raw.startswith(b"%PDF-") or len(raw)>5_000_000: raise ValueError("Expected PDF up to 5 MB")
    try: doc=fitz.open(stream=raw,filetype="pdf")
    except (RuntimeError,ValueError): raise ValueError("Invalid PDF") from None
    with doc:
        if doc.needs_pass or len(doc)>30: raise ValueError("Encrypted or too many pages")
        pages=[]
        for i,page in enumerate(doc,1):
            text=page.get_text()
            mode="native" if text.strip() else "no_text"
            if not text.strip() and ocr:
                try:
                    text=page.get_text(textpage=page.get_textpage_ocr(full=True,dpi=150))
                    mode="ocr"
                except (RuntimeError,ValueError,ImportError) as exc:
                    mode="ocr_unavailable"
            tables=[]
            if text.strip() and mode=="native":
                tables=[t.extract() for t in page.find_tables().tables]
            pages.append({"page":i,"text":text,"tables":tables,"mode":mode})
        return {"pages":pages}
def search(question,pages):
    q=set(re.findall(r"\w+",question.lower()))
    hits=[]
    for p in pages:
        words=set(re.findall(r"\w+",(p["text"]+" "+str(p.get("tables",[]))).lower()))
        score=len(q&words)
        if score: hits.append({"page":p["page"],"text":p["text"],"tables":p.get("tables",[]),"matches":score})
    return sorted(hits,key=lambda x:(-x["matches"],x["page"]))[:3]
