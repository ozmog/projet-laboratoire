import board
import neopixel

pixels = neopixel.NeoPixel(board.D18,500)
a=0
while a == 1:
    pixels.fill((0,0,0))
    pixels.show()
    pixels.fill((0,0,255))
    pixels.show()
    pixels.fill((0,255,0))
    pixels.show()
    pixels.fill((0,255,255))
    pixels.show()
    pixels.fill((255,0,0))
    pixels.show()
    pixels.fill((255,0,255))
    pixels.show()
    pixels.fill((255,255,0))
    pixels.show()
    pixels.fill((255,255,255))
    pixels.show()

pixels.fill((0,0,0))
