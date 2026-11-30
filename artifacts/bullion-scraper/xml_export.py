"""XML serialization of Bullion Scraper results."""
from datetime import datetime, timezone
import re
from xml.etree import ElementTree as ET

def _text(value):
    if value is None:
        return ""
    return "".join(ch for ch in str(value) if ch in "\t\n\r" or ord(ch) >= 0x20)

def _weight(product):
    name = str(product.get("name") or "")
    m = re.search(r"(\d+)\s*[x×]\s*(\d+(?:[.,]\d+)?)\s*(g|oz)\b", name, re.I)
    if m:
        total = int(m.group(1)) * float(m.group(2).replace(",", "."))
        if m.group(3).lower() == "oz":
            total *= 31.1034768
        return f"{total:.6f}".rstrip("0").rstrip(".")
    return _text(product.get("weight_g"))

def to_xml(scrape_data):
    root = ET.Element("scrape", {
        "source": _text(scrape_data.get("source")),
        "vendor": _text(scrape_data.get("vendor")),
        "exported": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    })
    products = ET.SubElement(root, "products")
    fields = ("name", "metal", "weight_g", "price", "currency", "availability",
              "product_number", "vendor", "category", "url", "image_url", "image_url_2x")
    for item in scrape_data.get("products", []):
        product = ET.SubElement(products, "product")
        for field in fields:
            value = _weight(item) if field == "weight_g" else _text(item.get(field))
            ET.SubElement(product, field).text = value
        images = ET.SubElement(product, "images")
        for image in item.get("images") or []:
            ET.SubElement(images, "image").text = _text(image)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)
