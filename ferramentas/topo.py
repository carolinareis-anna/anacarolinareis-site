#!/usr/bin/env python3
"""Topo das páginas de tema, de artigo e da lista: título, frase de apoio e a animação dos anéis do banner principal.
Usado por gerar_artigos.py; rodar sozinho (python3 ferramentas/topo.py) refaz o topo das páginas fixas."""
import html
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

GEO = ('<svg class="hx-geo" viewBox="0 0 600 600" aria-hidden="true"><g class="rings"><circle cx="300" cy="300" r="290"/>'
       '<circle cx="300" cy="300" r="225"/><circle cx="300" cy="300" r="160"/><circle cx="300" cy="300" r="95"/></g>'
       '<circle class="dash" cx="300" cy="300" r="258"/><circle class="dash d2" cx="300" cy="300" r="128"/>'
       '<g class="orb"><circle cx="300" cy="10" r="6"/></g><g class="orb o2"><circle cx="300" cy="140" r="4"/></g></svg>')


def topo(trilha, titulo, apoio="", texto="", indice=(), h1_attr="", lead_attr="", classe=""):
    """trilha: [(rótulo, link ou None)]; titulo em HTML; indice: [(âncora, rótulo)]."""
    itens = ' <i aria-hidden="true">/</i> '.join(
        f'<a href="{l}">{html.escape(r)}</a>' if l else f"<span>{html.escape(r)}</span>" for r, l in trilha)
    ap = f'<p class="tp-sub">{apoio}</p>' if apoio else ""
    tx = f'<p class="lead"{lead_attr}>{texto}</p>' if texto else ""
    ix = ""
    if indice:
        ix = ('<nav class="tp-ix" aria-label="Nesta página"><div class="wrap"><span>Nesta página</span><ul>'
              + "".join(f'<li><a href="#{a}">{html.escape(r)}</a></li>' for a, r in indice) + "</ul></div></nav>")
    return (f'<section class="t-hero{" " + classe if classe else ""}">{GEO}<div class="wrap">'
            f'<nav class="crumbs" aria-label="Você está em">{itens}</nav>'
            f"<h1{h1_attr}>{titulo}</h1>{ap}{tx}</div>{ix}</section>")


I = ("Início", "./")
FAM = ("Direito de Família", "direito-de-familia-aruja")
CIV = ("Direito Civil", "direito-civil-aruja")
ARE = ("Áreas de atuação", "./#areas")
PAGINAS = {
    "divorcio-e-inventario-aruja": dict(
        trilha=[I, FAM], titulo='Divórcio e inventário <span class="hl">em Arujá</span>',
        apoio="No cartório, quando há acordo, ou na Justiça.",
        texto="Veja quando cada caminho é possível, quais são os prazos e que documentos separar."),
    "direito-imobiliario-aruja": dict(
        trilha=[I, ("Áreas de atuação", "./#areas")], titulo='Direito Imobiliário <span class="hl">em Arujá</span>',
        apoio="Locação, compra e venda e regularização de imóveis.",
        texto="As regras que mais aparecem na vida de proprietários, inquilinos, compradores e empresas, com a lei de cada situação."),
    "pensao-alimenticia-aruja": dict(
        trilha=[I, FAM], titulo='Pensão alimentícia <span class="hl">em Arujá</span>',
        apoio="Como pedir, revisar e cobrar.",
        texto="A pensão garante o sustento do filho. O valor depende do que ele precisa e do que os pais podem pagar. As ações de Arujá tramitam no Foro Distrital de Arujá."),
    "guarda-e-convivencia": dict(
        trilha=[I, FAM], titulo='Guarda e convivência <span class="hl">dos filhos</span>',
        apoio="O que a lei protege é o melhor interesse da criança.",
        texto="Guarda trata de quem decide sobre a vida do filho. Convivência trata de como ele passa o tempo com o pai e com a mãe."),
    "direito-do-consumidor": dict(
        trilha=[I, ("Áreas de atuação", "./#areas")], titulo='Direito do <span class="hl">Consumidor</span>',
        apoio="Os problemas mais comuns e o que fazer primeiro.",
        texto="Cobranças que você não reconhece, golpes, voos cancelados, serviços que falham: veja o que a lei prevê em cada situação."),
    "produto-com-defeito": dict(
        trilha=[I, ("Direito do Consumidor", "direito-do-consumidor")],
        titulo='Comprei um produto com defeito. <span class="hl">E agora?</span>',
        apoio="Quem resolve, em quanto tempo e o que guardar.",
        texto="A lei dá ao fornecedor uma chance de resolver o problema. Se ele não resolver, a solução é escolhida pelo consumidor. O que importa é agir dentro do prazo e guardar tudo por escrito."),
    "batida-de-carro-quem-paga": dict(
        trilha=[I, CIV], titulo='Batida de carro: <span class="hl">quem paga?</span>',
        apoio="Quem causou o acidente. O difícil costuma ser provar.",
        texto="Conhecer as regras de circulação ajuda a saber o que reunir logo depois da batida."),
    "para-empresas": dict(
        trilha=[I, ARE], titulo='Direito Empresarial <span class="hl">em Arujá</span>',
        apoio="Prefeitura, contratos, imóveis, sócios e funcionários.",
        texto="As situações mais comuns na rotina de quem tem empresa em Arujá e no Alto Tietê, com a lei de cada uma."),
    "direito-civil-aruja": dict(
        trilha=[I, ARE], titulo='Direito Civil <span class="hl">em Arujá</span>',
        apoio="Prejuízos, contratos e problemas entre vizinhos.",
        texto="As regras para quando alguém causa um dano, não cumpre o combinado ou não paga o que deve."),
    "direito-de-familia-aruja": dict(
        trilha=[I, ARE], titulo='Direito de Família <span class="hl">em Arujá</span>',
        apoio="Pensão, guarda, divórcio e inventário.",
        texto="Um resumo de cada assunto, com a lei e o caminho para saber mais."),
    "artigos": dict(
        trilha=[I, ("Artigos", None)], titulo="Artigos", h1_attr=" data-art-h1", lead_attr=" data-art-lead",
        texto="Textos informativos sobre os temas publicados nas redes do escritório.", classe="tp-art"),
    "politica-de-privacidade": dict(
        trilha=[I, ("Política de privacidade", None)], titulo="Política de privacidade", classe="tp-art",
        texto="Como este site trata dados pessoais, nos termos da Lei Geral de Proteção de Dados (Lei nº 13.709/2018)."),
}


def refazer():
    for slug, d in PAGINAS.items():
        arq = RAIZ / f"{slug}.html"
        s = arq.read_text(encoding="utf-8")
        m = re.search(r'<section class="t-hero.*?</section>', s, re.S)
        velho = m.group(0)
        ix = re.findall(r'<a href="#([^"]+)">([^<]+)</a>', velho)
        s = s.replace(velho, topo(indice=[(a, html.unescape(r)) for a, r in ix], **d), 1)
        arq.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    refazer()
