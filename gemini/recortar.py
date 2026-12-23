"""Rostro ampliado para dibujar en Gemini. El recorte (x, y, lado) es el mismo con el que luego se devuelve cada dibujo a su sitio."""
from PIL import Image
RECORTE = (217, 335, 320)
if __name__ == '__main__':
    x, y, lado = RECORTE
    im = Image.open('marco-aurelio.png').convert('RGBA')
    fondo = Image.new('RGBA', im.size, (143, 143, 147, 255)); fondo.alpha_composite(im)
    fondo.convert('RGB').crop((x, y, x + lado, y + lado)).resize((1280, 1280), Image.Resampling.LANCZOS).save('gemini/ROSTRO-ORIGINAL.png')
