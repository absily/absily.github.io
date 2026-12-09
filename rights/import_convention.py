import json,re,urllib.request,subprocess,tempfile,pathlib
url="https://digitallibrary.un.org/record/588742/files/A_RES_61_106-AR.pdf"
req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/"source.pdf"
 p.write_bytes(urllib.request.urlopen(req,timeout=60).read())
 assert p.read_bytes().startswith(b"%PDF"), "Not a PDF"
 raw=subprocess.check_output(["pdftotext","-raw",str(p),"-"],text=True)
 raw=raw.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩","0123456789"))
 raw=re.sub(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]","",raw)
 raw=re.sub(r"(?m)^\s*A/RES/61/106\s*$|^\s*\d{1,2}\s*$","",raw)
 raw=raw.replace("\x0c","\n")
 matches=list(re.finditer(r"(?m)^\s*المادة\s+(\d{1,2})\s*$",raw))
 for i,m in enumerate(matches):
  if [int(x.group(1)) for x in matches[i:i+50]]==list(range(1,51)):
   chosen=matches[i:i+50]
   break
 else: raise ValueError("Could not identify 50 sequential articles; no data published")
 result={}
 for i,m in enumerate(chosen):
  end=chosen[i+1].start() if i<49 else (matches[matches.index(m)+1].start() if matches.index(m)+1<len(matches) else len(raw))
  part=raw[m.end():end].strip()
  if i==49: part=re.split(r"المرفق الثاني|البروتوكول الاختياري",part)[0].strip()
  assert len(part)>25, f"Article {i+1} is incomplete"
  result[str(i+1)]=part
 assert "الغرض" in result["1"] and "حجية" in result["50"]
 pathlib.Path("rights/convention.json").write_text(json.dumps({"source":url,"articles":result},ensure_ascii=False,indent=2),encoding="utf-8")
