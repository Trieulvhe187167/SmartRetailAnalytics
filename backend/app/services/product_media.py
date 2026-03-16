from __future__ import annotations

import html
from urllib.parse import quote

from app.core.config import settings


def build_product_image_url(stock_code: str) -> str:
    return f"{settings.api_v1_prefix}/products/{quote(stock_code, safe='')}/image"


def build_product_placeholder_svg(stock_code: str, product_name: str) -> str:
    label = html.escape(product_name[:30] if product_name else stock_code)
    code = html.escape(stock_code)
    accent = "#0f766e" if stock_code[:1].isdigit() else "#b45309"
    return f"""<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"640\" height=\"640\" viewBox=\"0 0 640 640\" role=\"img\" aria-label=\"{label}\">
  <rect width=\"640\" height=\"640\" fill=\"#f7f4ea\"/>
  <rect x=\"36\" y=\"36\" width=\"568\" height=\"568\" rx=\"28\" fill=\"#fffdf7\" stroke=\"#d6d3c9\" stroke-width=\"4\"/>
  <circle cx=\"130\" cy=\"126\" r=\"54\" fill=\"{accent}\" opacity=\"0.92\"/>
  <path d=\"M170 420c32-116 268-116 300 0\" fill=\"none\" stroke=\"{accent}\" stroke-width=\"26\" stroke-linecap=\"round\"/>
  <text x=\"72\" y=\"510\" fill=\"#1f2937\" font-family=\"Georgia, serif\" font-size=\"34\" font-weight=\"700\">{label}</text>
  <text x=\"72\" y=\"560\" fill=\"#6b7280\" font-family=\"Courier New, monospace\" font-size=\"24\">SKU {code}</text>
</svg>"""
