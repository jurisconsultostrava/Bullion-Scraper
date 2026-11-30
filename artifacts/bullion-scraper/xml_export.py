"""XML presentation of a completed Bullion Scraper JSON result."""

from datetime import datetime, timezone
import re
from xml.etree import ElementTree as ET


def _text(value):
    if value is None:
        return ""
    value = str(value)
    return "".join(c for c in value if c in '\\t\\n\\r' or ord(c) >= 0x20)


def _weight(product):
    """Use package weight, not unit weight, for N x M g / N x M oz."""
    name = str(product.get('name') or '')
    m = re.search(r'(\\d+)\\s*[x\\u00d7]\\s*(\\d+(?:[.,]\\d+)?)\\s*(g|oz)\\b', name, re.I)
    if m:
        total = int(m.group(1)) * float(m.group(2).replace(',', '.'))
        if m.group(3).lower() == 'oz':
            total *= 31.1034768
        return f'{total:.6f}'.rstrip('0').rstrip('.')
    return _text(product.get('weight_g'))


def to_xml(scrape_data):
    root = ET.Element('scrape', {
        'source': _text(scrape_data.get('source')),
        'vendor': _text(scrape_data.get('vendor')),
        'exported': datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z'),
    })
    products = ET.SubElement(root, 'products')
    fields = ('name', 'metal', 'weight_g', 'price', 'currency', 'availability',
              'product_number', 'vendor', 'category', 'url', 'image_url', 'image_url_2x')
    for item in scrape_data.get('products', []):
        product = ET.SubElement(products, 'product')
        for field in fields:
            value = _weight(item) if field == 'weight_g' else _text(item.get(field))
            ET.SubElement(product, field).text = value
        images = ET.SubElement(product, 'images')
        for image in item.get('images') or []:
            ET.SubElement(images, 'image').text = _text(image)
    ET.indent(root, space='  ')
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)
