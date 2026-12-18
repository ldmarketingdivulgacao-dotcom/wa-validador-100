import asyncio, re
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from playwright.async_api import async_playwright

app = FastAPI(title="Validador WhatsApp 100")
app.mount("/static", StaticFiles(directory="static"), name="static")

PATTERN = re.compile(r"https?://(?:chat\.)?whatsapp\.com/(?:invite/)?[A-Za-z0-9_-]+", re.I)

class Batch(BaseModel):
    links: list[str]

@app.get("/", response_class=HTMLResponse)
async def home():
    with open("static/index.html", encoding="utf-8") as f:
        return f.read()

@app.post("/api/check")
async def check(batch: Batch):
    links = list(dict.fromkeys(x.strip().rstrip(".,;)]}") for x in batch.links if x.strip()))
    links = links[:100]
    results = []
    if not links:
        return {"results": []}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        sem = asyncio.Semaphore(5)

        async def one(link):
            async with sem:
                if not PATTERN.fullmatch(link):
                    return {"link": link, "status": "invalid", "detail": "Formato de convite não reconhecido"}
                page = await context.new_page()
                try:
                    response = await page.goto(link, wait_until="domcontentloaded", timeout=25000)
                    await page.wait_for_timeout(1200)
                    title = (await page.title()).lower()
                    body = (await page.locator("body").inner_text(timeout=5000)).lower()
                    bad = ["invite link is invalid", "link inválido", "link de convite foi redefinido",
                           "invite link has been reset", "couldn't find", "não foi possível encontrar",
                           "this invite link is invalid", "convite inválido"]
                    good = ["join group", "entrar no grupo", "join chat", "participar do grupo",
                            "group info", "informações do grupo"]
                    if any(s in body or s in title for s in bad):
                        status, detail = "invalid", "Página indica convite inválido/revogado"
                    elif response and response.status >= 400:
                        status, detail = "unknown", f"Resposta HTTP {response.status}; não confirma validade"
                    elif any(s in body or s in title for s in good):
                        status, detail = "valid", "Página de convite carregou; aparentemente ativo"
                    else:
                        status, detail = "unknown", "Página carregou, mas não foi possível confirmar"
                except Exception as e:
                    status, detail = "unknown", "Falha ao acessar ou possível bloqueio/limite do WhatsApp"
                finally:
                    await page.close()
                return {"link": link, "status": status, "detail": detail}
        results = await asyncio.gather(*(one(link) for link in links))
        await browser.close()
    return {"results": results}
