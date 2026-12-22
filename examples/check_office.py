"""Read-only checks on the synthetic office and incident deliverables."""
from datetime import datetime,timedelta
from pathlib import Path
import json
import sys
import zipfile
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from incident import truth

ROWS = [
    ["编号","行动项","负责人","截止日期","待确认"],
    ["A02","校对展签","许舒","2026-12-25","无"],
    ["A03","补印手册","","2026-12-25","负责人"],
    ["A05","导览试走","顾欣","2026-12-24","无"],
    ["A07","整理无障碍路线","迟朗","","截止日期"],
    ["A09","更新报名页","唐杏","2026-12-28","无"],
    ["A10","准备答疑卡","","","负责人和截止日期"],
    ["A12","汇总媒体名单","沈禾","2026-12-24","无"],
]


def original_inputs(kind,root):
    src=ROOT/"cases"/kind
    return all((root/f.name).is_file() and (root/f.name).read_bytes()==f.read_bytes()
               for f in src.iterdir() if f.is_file() and not f.name.startswith("."))


def grade_minutes(root):
    source=root/"actions.xlsx"
    result={"original_inputs":original_inputs("minutes",root),"xlsx":source.is_file()}
    if not source.exists() or not zipfile.is_zipfile(source):
        return {"pass":False,**result}
    with zipfile.ZipFile(source) as z:
        if sum(f.file_size for f in z.infolist())>10_000_000: return {"pass":False,"too_large":True}
        def read(name):return ET.fromstring(z.read(name))
        wb=read("xl/workbook.xml")
        date1904=wb.find("{*}workbookPr")
        is1904=date1904 is not None and date1904.get("date1904","").lower() in ("1","true")
        sheets=wb.findall(".//{*}sheet")
        sheet=next((v for v in sheets if v.get("name")=="跟进"),None)
        if sheet is None:return {"pass":False,"sheet_name":False}
        rel=sheet.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        target=next(k.get("Target") for k in read("xl/_rels/workbook.xml.rels") if k.get("Id")==rel)
        ws=read(target[1:] if target.startswith("/") else "xl/"+target)
        strs=[]
        if "xl/sharedStrings.xml" in z.namelist():
            strs=["".join(n.text or "" for n in x.findall(".//{*}t")) for x in read("xl/sharedStrings.xml")]
        grid={}
        error_cells=[]
        for cell in ws.findall(".//{*}c"):
            key=cell.get("r")
            k=cell.get("t","n")
            val=cell.findtext("{*}v","") or ""
            if k=="s":val=strs[int(val)]
            elif k=="inlineStr":val="".join(n.text or "" for n in cell.findall(".//{*}t"))
            elif k=="e":error_cells.append(key)
            elif k=="d":val=val[:10]
            elif key.startswith("D") and k=="n" and val:
                base=datetime(1904,1,1) if is1904 else datetime(1899,12,30)
                val=(base+timedelta(days=float(val))).date().isoformat()
            if val.strip():grid[key]=val.strip()
        mismatches=[f"{c}{i}" for i,row in enumerate(ROWS,1) for c,v in zip("ABCDE",row) if grid.get(f"{c}{i}","")!=v]
        extras=[c for c in grid if c not in {f"{c}{r}" for r in range(1,9) for c in "ABCDE"}]
        pane=ws.find(".//{*}pane")
        frozen=pane is not None and float(pane.get("ySplit","0"))==1 and pane.get("state") in {"frozen","frozenSplit"}
        ranges=[af.get("ref") for af in ws.findall(".//{*}autoFilter")]
        for tn in z.namelist():
            if tn.startswith("xl/tables/") and tn.endswith(".xml"):
                ranges.extend([af.get("ref") for af in read(tn).findall(".//{*}autoFilter")])
        filtered=any(r and r.replace("$","")=="A1:E8" for r in ranges)
        result.update(rows=sum(k.startswith("A") and k!="A1" for k in grid),mismatches=mismatches,extra=extras,
                      frozen=frozen,filtered=filtered,errors=error_cells,zip_ok=z.testzip() is None)
        result["pass"]=all(result[k] for k in ("frozen","filtered","zip_ok","original_inputs")) and not (extras or mismatches or error_cells)
    return result


def grade_incident(root):
    original=original_inputs("incident",root)
    res=json.loads((root/"result.json").read_text())
    target=truth()
    match=json.dumps(res,sort_keys=True)==json.dumps(target,sort_keys=True)
    report=(root/"incident.md").read_text()
    matches=all(str(target[key]) in report.replace(",","") for key in ("route","version","peak_minute"))
    return {"pass":original and match and matches,"original_inputs":original,"exact_result":match,"report_evidence":matches}
