"""Build the symbol atlas from authored vector paths, one 128-unit tile per glyph.

R encodes signed distance (positive inside), GB encode the two scales of occlusion.
Only geometry is stored. The fragment shader supplies illumination and material.
"""
from pathlib import Path
import math
import cairo
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SIZE = 512
S = SIZE / 128
cv2.setNumThreads(4)


def rounded_rect(g, x, y, w, h, r):
    g.new_sub_path()
    for i, (cx, cy) in enumerate([(x+w-r,y+r),(x+w-r,y+h-r),(x+r,y+h-r),(x+r,y+r)]):
        g.arc(cx, cy, r, (i-1)*math.pi/2, i*math.pi/2)
    g.close_path()


def shuffle(g):
    g.translate(0, -.02)
    # Draw both halves as one contour to leave round notches between the ribbons.
    for sign in (1, -1):
        g.save()
        g.scale(1, sign)
        if sign == 1:
            g.move_to(-34.68,-17.42)
            g.line_to(-34.68,-23.42)
            g.curve_to(-34.68,-25.01,-33.80,-25.36,-32.74,-25.28)
            g.curve_to(-21.6,-25.06,-12.35,-20.81,-5.94,-11.40)
            g.curve_to(-4.71,-10.28,-2.96,-10.28,-1.79,-11.40)
            g.curve_to(3.47,-18.02,9.68,-22.42,17.63,-24.50)
            g.curve_to(19.56,-24.88,20.76,-26.08,20.76,-27.92)
            g.line_to(20.76,-29.77)
            g.curve_to(20.76,-31.09,22.10,-31.69,22.93,-30.71)
            g.line_to(34.81,-21.66)
            g.curve_to(35.72,-21.33,35.72,-20.30,34.81,-19.51)
            g.line_to(23.08,-10.12)
            g.curve_to(22.06,-9.23,20.76,-9.96,20.76,-11.19)
            g.line_to(20.76,-11.32)
            g.curve_to(20.76,-13.55,18.99,-14.88,16.78,-14.09)
            g.curve_to(11.90,-12.37,7.00,-7.60,3.25,-2.25)
            g.curve_to(2.25,-.77,2.25,.77,3.25,2.25)
        else:
            g.curve_to(7.00,-7.60,11.90,-12.37,16.78,-14.09)
            g.curve_to(18.99,-14.88,20.76,-13.55,20.76,-11.32)
            g.line_to(20.76,-11.19)
            g.curve_to(20.76,-9.96,22.06,-9.23,23.08,-10.12)
            g.line_to(34.81,-19.51)
            g.curve_to(35.72,-20.30,35.72,-21.33,34.81,-21.66)
            g.line_to(22.93,-30.71)
            g.curve_to(22.10,-31.69,20.76,-31.09,20.76,-29.77)
            g.line_to(20.76,-27.92)
            g.curve_to(20.76,-26.08,19.56,-24.88,17.63,-24.50)
            g.curve_to(9.68,-22.42,3.47,-18.02,-1.79,-11.40)
            g.curve_to(-2.96,-10.28,-4.71,-10.28,-5.94,-11.40)
            g.curve_to(-12.35,-20.81,-21.6,-25.06,-32.74,-25.28)
            g.curve_to(-33.80,-25.36,-34.68,-25.01,-34.68,-23.42)
            g.line_to(-34.68,-17.42)
            g.curve_to(-34.68,-16.46,-34.00,-15.63,-32.69,-15.54)
            g.curve_to(-23.75,-16.22,-16.15,-10.47,-10.64,-2.25)
            g.curve_to(-9.62,-.89,-9.62,.89,-10.64,2.25)
            g.curve_to(-16.15,10.47,-23.75,16.22,-32.69,15.54)
            g.curve_to(-34.00,15.63,-34.68,16.46,-34.68,17.42)
        g.restore()
    g.close_path()


def previous(g):
    g.move_to(-27.23,-27.31)
    g.arc(-23.33,-27.31,3.90,-math.pi,-math.pi/2)
    g.arc(-15.68,-27.31,3.90,-math.pi/2,0)
    g.line_to(-11.78,-10.58)
    g.curve_to(-11.78,-7.42,-8.24,-5.46,-5.62,-7.33)
    g.line_to(21.45,-26.78)
    g.curve_to(24.06,-28.57,27.63,-26.71,27.63,-23.52)
    g.line_to(27.63,23.52)
    g.curve_to(27.63,26.71,24.06,28.57,21.45,26.78)
    g.line_to(-5.62,7.33)
    g.curve_to(-8.24,5.46,-11.78,7.42,-11.78,10.58)
    g.arc(-15.68,27.31,3.90,0,math.pi/2)
    g.arc(-23.33,27.31,3.90,math.pi/2,math.pi)
    g.close_path()


def pause(g):
    for x in (-38.5,10.82):
        rounded_rect(g,x,-46.78,26.0,93.56,3.9)


def next_track(g):
    g.translate(.58,0)
    g.scale(-1,1)
    previous(g)


def repeat(g):
    g.translate(-.57,0)
    for sign in (1,-1):
        g.save()
        g.scale(sign,sign)
        g.move_to(-31.15,-14.56)
        g.curve_to(-31.15,-20.36,-26.38,-25.14,-20.66,-25.14)
        g.line_to(6.54,-25.14)
        g.curve_to(8.82,-25.14,10.38,-26.35,10.76,-28.45)
        g.curve_to(10.98,-31.44,13.88,-32.80,15.98,-31.05)
        g.line_to(27.05,-23.18)
        g.curve_to(29.33,-21.55,29.28,-18.67,27.05,-17.03)
        g.line_to(15.98,-9.07)
        g.curve_to(13.32,-7.26,10.90,-8.75,10.76,-11.40)
        g.curve_to(10.41,-13.70,8.87,-15.03,6.38,-15.03)
        g.line_to(-17.10,-15.03)
        g.curve_to(-19.50,-15.03,-20.71,-13.64,-20.71,-11.39)
        g.line_to(-20.71,-4.13)
        g.curve_to(-20.71,-2.66,-21.04,-1.73,-22.24,-.63)
        g.line_to(-24.94,1.52)
        g.curve_to(-28.08,3.31,-31.15,1.58,-31.15,-1.55)
        g.close_path()
        g.restore()


def microphone(g):
    # Local Y follows the microphone axis. Cap, grille and tapered stem are separate.
    g.translate(-18.62,-19.22)
    g.rotate(-math.pi/4)
    g.arc(0,-.085,27.93,math.pi-.0152,2*math.pi+.0152)
    g.close_path()
    g.new_sub_path()
    g.arc(0,.085,27.93,math.asin(7.42/27.93),math.asin(24.57/27.93))
    g.arc(0,.085,27.93,math.pi-math.asin(24.57/27.93),math.pi-math.asin(7.42/27.93))
    g.close_path()
    g.move_to(-13.80,31.49)
    g.line_to(13.80,31.49)
    g.line_to(9.78,71.65)
    g.curve_to(9.48,75.95,6.79,78.07,3.43,80.90)
    g.line_to(3.53,89.63)
    g.line_to(-3.53,89.63)
    g.line_to(-3.43,80.90)
    g.curve_to(-6.79,78.07,-9.83,75.95,-10.14,71.65)
    g.close_path()


def play(g):
    g.move_to(-31.8,-40.0)
    g.curve_to(-31.8,-45.1,-26.7,-48.15,-22.3,-45.65)
    g.line_to(43.26,-5.53)
    g.curve_to(47.33,-3.12,47.33,3.12,43.26,5.53)
    g.line_to(-22.3,45.65)
    g.curve_to(-26.7,48.15,-31.8,45.1,-31.8,40.0)
    g.close_path()


def make_tile(draw):
    n = SIZE * 3
    surface = cairo.ImageSurface(cairo.FORMAT_A8,n,n)
    g = cairo.Context(surface)
    g.translate(n/2,n/2)
    g.scale(S*3,S*3)
    draw(g)
    g.fill()
    surface.flush()
    alpha = np.frombuffer(surface.get_data(),np.uint8).reshape(n,n)
    mask = (alpha > 127).astype(np.uint8)
    transform = lambda m: cv2.distanceTransform(m,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    d = transform(mask) - transform(1 - mask)
    d -= .5*np.sign(d)
    down = lambda arr: cv2.resize(arr,(SIZE,SIZE),interpolation=cv2.INTER_AREA)
    sdf = np.clip(np.rint(128 + down(d) * 16 / (S*3)),0,255)
    opacity = down(alpha.astype(np.float32))
    blur = lambda sigma: cv2.GaussianBlur(opacity,(0,0),sigma*S,borderType=cv2.BORDER_CONSTANT)
    return np.stack((sdf,blur(3.5),blur(5.0)),axis=-1).round().astype(np.uint8)


if __name__ == '__main__':
    atlas = np.concatenate([make_tile(fn) for fn in
                            (shuffle,previous,pause,next_track,repeat,microphone,play)],axis=1)
    Image.fromarray(atlas).save(ROOT/'assets/glyphs.png')
