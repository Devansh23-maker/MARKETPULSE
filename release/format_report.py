"""Create a presentation-only RC from the private, audited five-page project."""
import json
import shutil
from pathlib import Path
from src.bi import write
from src.layout import color, literal, props

SOURCE = Path("artifacts/predictive")
TARGET = Path("artifacts/rc/desktop")
SUBTITLES = [
    "Purchase month   /   BRL   /   First and last months are partial",
    "Eligible deliveries   /   Severe means at least five days late",
    "Fixed peers   /   Right-click a seller to investigate",
    "Jan 2017 to Aug 2018   /   Filters change order KPIs only",
    "Jul and Aug 2018   /   Historical test   /   Conditional on eligible delivery   /   Keep seller history as the baseline",
]
TITLES = {
    "Category exposure": "Late value",
    "Category orders": "Orders",
    "seller_id": "Seller ID",
    "seller_state": "Origin",
    "state": "State",
    "month": "Month",
    "origin": "Channel",
    "action": "Action",
    "stage": "Stage",
    "median": "Median",
    "p90": "P90",
    "category": "Category",
    "scenario": "Scenario",
    "capacity": "Slots",
    "exposure_share": "Value %",
    "incident_share": "Cases %",
    "exposure": "BRL",
    "Queue incidents": "Late",
    "Volume rank": "Rank",
    "Lower bound": "Low",
    "Upper bound": "High",
    "Delivered GMV": "GMV (BRL)",
}
LABELS = {
    (1,7):"Monthly performance   /   purchase date",
    (1,8):"90-day acquisition   /   all channels",
    (2,5):"P90 delay among late orders (days)",
    (2,6):"Late by 5+ days",
    (2,7):"Delivery corridors   /   origin to destination",
    (2,8):"Stage duration in days   /   full history",
    (3,7):"Seller outcomes   /   fixed 95% Wilson bounds",
    (3,8):"Category   /   late item value in BRL",
    (4,7):"Review queue   /   sorted by late orders",
    (4,8):"Capacity scenarios   /   fixed cohort",
    (5,5):"Daily top 5% by model score   /   all approvals",
    (5,9):"5% capacity   /   confirmed late value",
}

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def format_visual(v,i,j):
    visual=v["visual"]
    kind=visual["visualType"]
    frame=visual["visualContainerObjects"]
    obj=visual["objects"]
    if kind=="textbox":
        lines=obj["general"][0]["properties"]["paragraphs"]
        first,second=[line["textRuns"][0] for line in lines]
        first["textStyle"]["color"]="#FFFFFF"
        second["value"]=SUBTITLES[i-1]
        second["textStyle"].update(color="#A6F6E7",fontSize="12pt")
        alt=first["value"]+". "+second["value"]
    else:
        title=frame["title"][0]["properties"]
        label=LABELS.get((i,j),title["text"]["expr"]["Literal"]["Value"].strip("'"))
        title.update(text=literal(label),fontSize=literal(12),fontColor=color("#FDFBFF"),
                     background=color("#39225D"))
        frame["background"][0]["properties"]["color"]=color("#FBFAFF")
        alt=label
        if kind=="card":
            obj["labels"][0]["properties"].update(color=color("#351369"),fontSize=literal(27))
        if kind=="tableEx":
            fields=visual["query"]["queryState"]["Values"]["projections"]
            for field in fields:
                name=field["nativeQueryRef"]
                field["displayName"]=TITLES.get(name,name)
            alt+=". Columns include "+", ".join(f["displayName"] for f in fields)
            obj["columnHeaders"][0]["properties"].update(fontColor=color("#321858"),backColor=color("#EDE7FB"))
            obj["values"][0]["properties"].update(fontColorPrimary=color("#20152F"),fontColorSecondary=color("#20152F"),
                backColorPrimary=color("#FFFFFF"),backColorSecondary=color("#F3EFFB"))
        if kind=="slicer":
            alt+=". Select a value or clear to restore all orders on this page."
        if kind in ("lineChart","clusteredBarChart"):
            obj["dataPoint"]=props(defaultColor=color("#066B70"))
            obj["categoryAxis"][0]["properties"].update(labelColor=color("#271341"))
            obj["valueAxis"][0]["properties"].update(labelColor=color("#271341"))
            if kind=="lineChart":
                obj["categoryAxis"][0]["properties"]["minCategoryWidth"]=literal(30)
    frame["general"]=props(altText=literal(alt))
    assert v["position"]["tabOrder"]==j

def main():
    shutil.copytree(SOURCE,TARGET,ignore=shutil.ignore_patterns("*.pbix","*.lock","gallery"))
    (TARGET/"MARKETPULSE Predictive.pbip").rename(TARGET/"MARKETPULSE RC1.pbip")
    pages=TARGET/"MarketPulse.Report/definition/pages"
    index=read(pages/"pages.json")
    index["activePageName"]=index["pageOrder"][0]
    write(pages/"pages.json",index)
    for i,pid in enumerate(index["pageOrder"],1):
        page=read(pages/pid/"page.json")
        page["objects"]["background"][0]["properties"]["color"]=color("#160E29")
        write(pages/pid/"page.json",page)
        order=[]
        for path in (pages/pid).glob("visuals/*/visual.json"):
            v=read(path)
            j=v["position"]["tabOrder"]
            order.append(j)
            format_visual(v,i,j)
            write(path,v)
        assert sorted(order)==list(range(10))
    print("Formatted five pages with 50 visual descriptions.")

if __name__=="__main__":
    main()
