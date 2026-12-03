import base64
import io

import qrcode
from qrcode.image.svg import SvgPathImage


def imagen_qr(texto):
    """Devuelve un QR en SVG como data URI, listo para usar en un <img>."""
    buffer = io.BytesIO()
    qrcode.make(texto, image_factory=SvgPathImage, box_size=10, border=2).save(buffer)
    codificado = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/svg+xml;base64,{codificado}"
