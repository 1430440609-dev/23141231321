"""Collect indicative listing prices from publicly indexed marketplace search pages.

This collector uses search-engine shopping results for Taobao, JD and Pinduoduo.
It does not log in, bypass CAPTCHAs, or access private marketplace APIs.
Availability varies by region and index freshness; missing prices are left blank.
"""
import json, os, re, time
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "prices.json"
MODELS = ["RTX 5090","RTX 5080","RTX 5070 Ti","RTX 5070","RTX 5060 Ti","RTX 5060","RTX 4090","RTX 4080 SUPER","RTX 4080","RTX 4070 Ti SUPER","RTX 4070 SUPER","RTX 4070","RTX 4060 Ti","RTX 4060"]
STORES = {"京东":"京东","淘宝":"淘宝","拼多多":"拼多多"}
HEADERS={"User-Agent":"Mozilla/5.0 (compatible; GPURadarBot/1.0; +https://github.com/1430440609-dev/23141231321)"}
def lookup(model, store):
    # DuckDuckGo HTML shows public product listings from marketplace domains.
    domain={"京东":"item.jd.com","淘宝":"item.taobao.com","拼多多":"yangkeduo.com"}[store]
    q=requests.utils.quote(f'site:{domain} {model} 显卡 价格')
    url="https://html.duckduckgo.com/html/?q="+q
    try:
        response=requests.get(url,headers=HEADERS,timeout=25); response.raise_for_status()
        soup=BeautifulSoup(response.text,"html.parser")
        entries=[]
        for node in soup.select(".result"):
            title=node.select_one(".result__title")
            snippet=node.select_one(".result__snippet")
            text=" ".join([title.get_text(" ",strip=True) if title else "",snippet.get_text(" ",strip=True) if snippet else ""])
            text=re.sub(r"[,，]", "", text)
            if model.lower().replace(" ","") not in text.lower().replace(" ",""): continue
            if any(w in text for w in ["拆机","矿卡","维修","显存颗粒","水冷头","散热器"]): continue
            candidates=[int(x) for x in re.findall(r"(?<!\d)([1-9]\d{3,5})(?:\.\d{1,2})?\s*(?:元|￥|RMB)",text)]
            # Only prices in plausible standalone desktop GPU ranges.
            candidates=[x for x in candidates if 1000<=x<=50000]
            if candidates: entries.extend(candidates)
        if entries: return {"price":min(entries),"url":url,"source":"DuckDuckGo 公共索引"}
    except Exception as e: print(f"{store} {model}: {e}")
    return None
def main():
    old=json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"models":{},"history":{}}
    now=datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    today=now[:10]
    for model in MODELS:
        previous=old.get("models",{}).get(model,{})
        stores={}
        for store in STORES:
            found=lookup(model,store)
            if found: stores[store]=found
            time.sleep(2)
        prices=[x["price"] for x in stores.values()]
        current={"stores":stores,"updated_at":now,"source":"DuckDuckGo 公共索引"}
        if prices: current["previous_low"]=min(prices)
        elif previous.get("previous_low"): current["previous_low"]=previous["previous_low"]
        old.setdefault("models",{})[model]=current
        if prices:
            hist=old.setdefault("history",{}).setdefault(model,[])
            hist=[x for x in hist if x.get("date")!=today]
            hist.append({"date":today,"price":min(prices)})
            old["history"][model]=hist[-90:]
    old["updated_at"]=now
    OUT.write_text(json.dumps(old,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Wrote price snapshot at {now}")
if __name__=="__main__": main()
