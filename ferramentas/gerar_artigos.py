#!/usr/bin/env python3
"""Gera uma página estática por artigo (artigos.json -> <slug>.html) e refaz o sitemap.xml.

Uso, na raiz do repositório:  python3 ferramentas/gerar_artigos.py
Roda sozinho no GitHub (Actions) sempre que artigos.json muda.
"""
import html
import json
import os
import re
from datetime import date

SITE = "https://anacarolinareis.adv.br"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARCA = "<!-- gerado por ferramentas/gerar_artigos.py -->"

# Páginas fixas do site que entram no mapa (endereço, prioridade).
PAGINAS = [
    ("", "1.0"),
    ("para-empresas", "0.9"),
    ("direito-do-consumidor", "0.8"),
    ("produto-com-defeito", "0.8"),
    ("batida-de-carro-quem-paga", "0.8"),
    ("pensao-alimenticia-aruja", "0.8"),
    ("guarda-e-convivencia", "0.8"),
    ("artigos", "0.7"),
    ("politica-de-privacidade", "0.2"),
]
RESERVADOS = {p for p, _ in PAGINAS} | {"index", "404", "area-do-cliente", "painel"}


def esc(s):
    return html.escape(s or "", quote=True)


def data_br(d):
    p = (d or "").split("-")
    return f"{p[2]}/{p[1]}/{p[0]}" if len(p) == 3 else ""


def ler(nome):
    with open(os.path.join(RAIZ, nome), encoding="utf-8") as f:
        return f.read()


def trocar_meta(head, a, url):
    titulo = f"{a['titulo']} | Ana Carolina Reis, advogada em Arujá"
    resumo = a.get("resumo") or a["titulo"]
    head = re.sub(r"<title>.*?</title>", f"<title>{esc(titulo)}</title>", head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="{esc(resumo)}">', head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head, count=1)
    head = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="article">', head, count=1)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(titulo)}">', head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  f'<meta property="og:description" content="{esc(resumo)}">', head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', head, count=1)
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": a["titulo"],
            "description": resumo,
            "datePublished": a.get("data") or None,
            "dateModified": a.get("data") or None,
            "inLanguage": "pt-BR",
            "mainEntityOfPage": url,
            "image": f"{SITE}/og-image.jpg",
            "articleSection": a.get("area") or None,
            "author": {"@type": "Person", "name": "Ana Carolina Reis", "jobTitle": "Advogada",
                       "url": f"{SITE}/#sobre"},
            "publisher": {"@type": "LegalService", "name": "Ana Carolina Reis — Advocacia & Consultoria Jurídica",
                          "url": f"{SITE}/", "logo": {"@type": "ImageObject", "url": f"{SITE}/logo-ac.png"}},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "Artigos", "item": f"{SITE}/artigos"},
                {"@type": "ListItem", "position": 3, "name": a["titulo"], "item": url},
            ],
        },
    ]
    ld[0] = {k: v for k, v in ld[0].items() if v is not None}
    bloco = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    return head.replace("</head>", bloco + "</head>", 1)


def corpo(a, outros):
    meta = esc(((a.get("area") + " · ") if a.get("area") else "") + data_br(a.get("data")))
    ps = "".join(f"<p>{esc(p)}</p>" for p in a.get("corpo") or [])
    fonte = f'<p class="art-meta">Fundamento: {esc(a["fonte"])}</p>' if a.get("fonte") else ""
    post = (f'<p><a class="btn btn-g btn-sm" href="{esc(a["post"])}" target="_blank" rel="noopener">'
            "Ver a publicação no Instagram</a></p>") if a.get("post") else ""
    rel = ""
    if outros:
        cards = "".join(
            f'<a class="art-c" href="{esc(o["slug"])}"><small>{esc(o.get("area") or "Artigo")}</small>'
            f'<b>{esc(o["titulo"])}</b><span>{esc(o.get("resumo"))}</span></a>' for o in outros)
        rel = ('<section class="sec sec-alt"><div class="wrap"><div class="sec-h"><span class="eyebrow">Leia também</span>'
               f'<h2>Outros artigos.</h2></div><div class="art-g">{cards}</div></div></section>')
    return (
        '<main id="conteudo"><section class="t-hero"><div class="wrap">'
        f'<nav class="crumbs" aria-label="Você está em"><a href="./">Início</a> / <a href="artigos">Artigos</a> / {esc(a["titulo"])}</nav>'
        f'<h1>{esc(a["titulo"])}</h1><p class="lead">{esc(a.get("resumo"))}</p></div></section>'
        '<section class="sec" style="padding-top:24px"><div class="wrap"><article class="art-body">'
        f'<p class="art-meta">{meta}</p>{ps}{fonte}'
        '<p class="art-meta">Conteúdo informativo, que não substitui a análise de cada caso.</p>'
        f'{post}</article></div></section>{rel}</main>'
    )


def main():
    artigos = [a for a in json.loads(ler("artigos.json")) if a and a.get("slug") and a.get("titulo")]
    modelo = ler("artigos.html")
    i, j = modelo.index("<main"), modelo.index("</main>") + len("</main>")
    head_fim = modelo.index("</head>") + len("</head>")
    gerados = []
    for a in artigos:
        slug = a["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in RESERVADOS:
            print("slug ignorado:", slug)
            continue
        caminho = os.path.join(RAIZ, slug + ".html")
        if os.path.exists(caminho) and MARCA not in ler(slug + ".html"):
            print("já existe uma página fixa com esse nome, não sobrescrevo:", slug)
            continue
        url = f"{SITE}/{slug}"
        outros = [o for o in artigos if o is not a][:3]
        head = trocar_meta(modelo[:head_fim], a, url)
        pagina = head + modelo[head_fim:i] + corpo(a, outros) + modelo[j:]
        pagina = pagina.replace("<html lang=\"pt-BR\">", "<html lang=\"pt-BR\">" + MARCA, 1) if MARCA not in pagina else pagina
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(pagina)
        gerados.append(a)
    hoje = date.today().isoformat()
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, pr in PAGINAS:
        linhas.append(f"<url><loc>{SITE}/{p}</loc><lastmod>{hoje}</lastmod><priority>{pr}</priority></url>")
    for a in gerados:
        linhas.append(f"<url><loc>{SITE}/{a['slug']}</loc><lastmod>{a.get('data') or hoje}</lastmod><priority>0.7</priority></url>")
    linhas.append("</urlset>")
    with open(os.path.join(RAIZ, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")
    print(f"{len(gerados)} páginas de artigo; sitemap com {len(PAGINAS) + len(gerados)} endereços.")


if __name__ == "__main__":
    main()
