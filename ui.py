
import pygame
from pygame import Rect
from config import COL_PANEL, COL_TEXT, COL_ACCENT, COL_WARN, COL_OK, WINDOW_WIDTH, WINDOW_HEIGHT, PRESS_FREEDOM_MIN, PRESS_FREEDOM_MAX, INTERNET_RESTRICTION_MIN, INTERNET_RESTRICTION_MAX
from utils import clamp

class Button:
    def __init__(self, rect, text, on_click):
        self.rect = Rect(rect)
        self.text = text
        self.on_click = on_click
        self.enabled = True

    def draw(self, surf, font):
        pygame.draw.rect(surf, COL_PANEL, self.rect, border_radius=8)
        pygame.draw.rect(surf, COL_ACCENT, self.rect, 2, border_radius=8)
        t = font.render(self.text, True, COL_TEXT)
        surf.blit(t, t.get_rect(center=self.rect.center))

    def handle(self, ev):
        if not self.enabled: return
        if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
            if self.rect.collidepoint(ev.pos):
                self.on_click()

class Slider:
    def __init__(self, rect, min_v, max_v, get_v, set_v, label):
        self.rect = Rect(rect)
        self.min_v=min_v; self.max_v=max_v
        self.get_v=get_v; self.set_v=set_v
        self.label=label
        self.drag=False

    def draw(self, surf, font):
        pygame.draw.rect(surf, COL_PANEL, self.rect, border_radius=8)
        pygame.draw.rect(surf, COL_ACCENT, self.rect, 2, border_radius=8)
        # track
        pad=10
        track = Rect(self.rect.x+pad, self.rect.centery-3, self.rect.w-2*pad, 6)
        pygame.draw.rect(surf, (80,90,110), track, border_radius=3)
        # knob
        v = clamp(self.get_v(), self.min_v, self.max_v)
        t = (v-self.min_v)/(self.max_v-self.min_v+1e-9)
        kx = int(track.x + t*track.w)
        knob = Rect(kx-6, track.centery-8, 12, 16)
        pygame.draw.rect(surf, COL_ACCENT, knob, border_radius=4)
        # label
        lbl = font.render(f"{self.label}: {v:.2f}", True, COL_TEXT)
        surf.blit(lbl, (self.rect.x+8, self.rect.y+4))

    def handle(self, ev):
        pad=10
        track = Rect(self.rect.x+pad, self.rect.centery-3, self.rect.w-2*pad, 6)
        if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
            if track.collidepoint(ev.pos):
                self.drag=True
                self._set_from_pos(ev.pos[0], track)
        elif ev.type==pygame.MOUSEMOTION and self.drag:
            self._set_from_pos(ev.pos[0], track)
        elif ev.type==pygame.MOUSEBUTTONUP and ev.button==1:
            self.drag=False

    def _set_from_pos(self, mx, track):
        t = (mx - track.x)/max(1,track.w)
        v = self.min_v + t*(self.max_v-self.min_v)
        self.set_v(clamp(v, self.min_v, self.max_v))

class Ticker:
    def __init__(self, rect):
        self.rect = Rect(rect)

    def draw(self, surf, font, news):
        pygame.draw.rect(surf, (30,32,40), self.rect)
        pygame.draw.rect(surf, (60,65,80), self.rect, 2)
        x=self.rect.x+10; y=self.rect.y+5
        for title, text in news:
            s = f"[{title}] {text}   "
            t = font.render(s, True, (220,220,220))
            surf.blit(t, (x,y))
            x += t.get_width()+20

def draw_panel(surf, rect):
    pygame.draw.rect(surf, COL_PANEL, rect, border_radius=12)
    pygame.draw.rect(surf, (70,80,100), rect, 2, border_radius=12)

def label(surf, font, text, x, y):
    t = font.render(text, True, COL_TEXT)
    surf.blit(t, (x,y))

def pill(surf, font, text, x, y, color):
    r = Rect(x,y, 6+font.size(text)[0]+6, font.get_height()+6)
    pygame.draw.rect(surf, color, r, border_radius=999)
    pygame.draw.rect(surf, (0,0,0), r, 1, border_radius=999)
    tt = font.render(text, True, (10,10,12))
    surf.blit(tt, (x+6,y+3))
