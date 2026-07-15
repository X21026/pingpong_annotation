from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import csv

app = FastAPI()
templates = Jinja2Templates(directory="templates")

DATASET_DIR = Path("dataset")
RESULT_DIR = Path("results")

# Initialize results directory
RESULT_DIR.mkdir(exist_ok=True)

LABELS = {
    "dataset":["フォアドライブ","スマッシュ","フォアブロック","バックドライブ","チキータ","バックブロック","フリック","フォアツッツキ・ストップ","バックツッツキ・ストップ","フォアカット","バックカット","その他"]
}

samples = []
for cat in LABELS:
    p = DATASET_DIR / cat
    if p.exists():
        for f in sorted(p.rglob("*.mp4")):
            samples.append({"category":cat,"file":f.name,"path":str(f).replace("\\","/")})

def done_set(ann):
    f = RESULT_DIR / f"{ann}.csv"
    s=set()
    if f.exists():
        with open(f, encoding="utf-8") as fp:
            for r in csv.DictReader(fp):
                s.add((r["category"], r["file"]))
    return s

def get_done_list(ann):
    f = RESULT_DIR / f"{ann}.csv"
    done = []
    if f.exists():
        with open(f, encoding="utf-8") as fp:
            for r in csv.DictReader(fp):
                done.append((r["category"], r["file"]))
    return done

app.mount(
    "/dataset",
    StaticFiles(directory="dataset"),
    name="dataset"
)

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request":request, "start":True})

@app.get("/sample/{ann}")
def sample(request: Request, ann:str):
    done = done_set(ann)
    done_list = get_done_list(ann)
    remaining = [s for s in samples if (s["category"],s["file"]) not in done]
    
    if not remaining:
        return templates.TemplateResponse("index.html", {
            "request":request,"start":False,"ann":ann,"complete":True,
            "total":len(samples),"completed":len(done_list)
        })
    
    s = remaining[0]
    prev_sample = None
    if done_list:
        # Get the last completed sample
        last_cat, last_file = done_list[-1]
        prev_sample = {"category": last_cat, "file": last_file}
    
    return templates.TemplateResponse("index.html", {
        "request":request,"start":False,"ann":ann,"sample":s,"prev_sample":prev_sample,
        "labels":LABELS[s["category"]],
        "remaining":len(remaining),"total":len(samples),"completed":len(done_list)
    })

@app.post("/save")
def save(ann:str=Form(...), category:str=Form(...), file:str=Form(...), label:str=Form(...)):
    rf = RESULT_DIR / f"{ann}.csv"
    new = not rf.exists()
    with open(rf,"a",newline="",encoding="utf-8") as fp:
        w=csv.writer(fp)
        if new:
            w.writerow(["category","file","label"])
        w.writerow([category,file,label])
    return RedirectResponse(f"/sample/{ann}",303)

@app.post("/undo")
def undo(ann:str=Form(...)):
    rf = RESULT_DIR / f"{ann}.csv"
    if rf.exists():
        rows = []
        with open(rf, "r", encoding="utf-8") as fp:
            reader = csv.reader(fp)
            rows = list(reader)
        
        # Remove last row if it exists (skip header)
        if len(rows) > 1:
            rows.pop()
            with open(rf, "w", newline="", encoding="utf-8") as fp:
                writer = csv.writer(fp)
                writer.writerows(rows)
    
    return RedirectResponse(f"/sample/{ann}", 303)
