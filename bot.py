import os, json, re, html, urllib.request, urllib.parse, xml.etree.ElementTree as ET
TOKEN=os.environ["BOT_TOKEN"]; CHAT=os.environ["CHANNEL_ID"]  # e.g. @my_ai_news
MAX_POSTS=int(os.environ.get("MAX_POSTS","5"))
FEEDS=[("TechCrunch AI","https://techcrunch.com/category/artificial-intelligence/feed/"),
("The Verge AI","https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"),
("OpenAI","https://openai.com/news/rss.xml"),
("Google AI","https://blog.google/technology/ai/rss/"),
("Hugging Face","https://huggingface.co/blog/feed.xml"),
("Ars Technica AI","https://arstechnica.com/ai/feed/")]
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20).read()
def items(name,u):
    try: root=ET.fromstring(get(u))
    except Exception as e: print("fail",name,e); return []
    out=[]
    for it in root.iter():
        t=it.tag.split('}')[-1]
        if t not in("item","entry"): continue
        d={c.tag.split('}')[-1]:c for c in it}
        title=(d.get("title").text or "").strip() if "title" in d else ""
        link=d["link"].text if "link" in d and d["link"].text else (d["link"].get("href") if "link" in d else "")
        desc=""
        for k in("description","summary"):
            if k in d and d[k].text: desc=re.sub(r"<[^>]+>","",html.unescape(d[k].text)).strip()[:220]; break
        if title and link: out.append((name,title,link.strip(),desc))
    return out[:4]
seen=set(json.load(open("seen.json"))) if os.path.exists("seen.json") else set()
new=[x for n,u in FEEDS for x in items(n,u) if x[2] not in seen]
first_run=not seen
posted=0
for name,title,link,desc in new:
    if posted>=MAX_POSTS: break
    text=f"<b>{html.escape(title)}</b>\n{html.escape(desc)}\n\n<a href=\"{html.escape(link)}\">Read on {html.escape(name)}</a>"
    data=urllib.parse.urlencode({"chat_id":CHAT,"text":text,"parse_mode":"HTML"}).encode()
    try:
        urllib.request.urlopen("https://api.telegram.org/bot%s/sendMessage"%TOKEN,data,timeout=20); posted+=1
    except Exception as e: print("send fail",e)
    seen.add(link)
for x in new: seen.add(x[2])
json.dump(sorted(seen)[-2000:],open("seen.json","w"))
print("posted",posted,"new",len(new))
