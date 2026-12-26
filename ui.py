"""Menus, HUD and touch controls."""
import math
from direct.gui.DirectGui import DirectButton, DirectFrame
from direct.gui.OnscreenText import OnscreenText
from panda3d.core import LineSegs, MouseButton, TextNode

def text(parent, s, pos, scale, color=(1,1,1,1)):
    return OnscreenText(text=s, parent=parent, pos=pos, scale=scale, fg=color,
                        shadow=(0,0,0,0.7), align=TextNode.ACenter, mayChange=True)

def button(parent, label, pos, cmd, width=4):
    return DirectButton(parent=parent, text=label, pos=(pos[0],0,pos[1]), scale=0.11,
                        command=cmd, frameColor=(0.85,0.35,0.1,0.95), text_fg=(1,1,1,1),
                        frameSize=(-width,width,-0.6,1.1), relief=1)

class UI:
    def __init__(self, game):
        self.base = game
        ar = game.getAspectRatio()
        root = game.aspect2d
        self.menu, self.hud, self.end = (root.attachNewNode(n) for n in ('menu','hud','end'))
        self.title = text(self.menu, "DESERT PEAK RALLY", (0,0.72), 0.15, (1,0.8,0.3,1))
        self.garage = text(self.menu, "", (0,-0.38), 0.07)
        button(self.menu, "<", (-0.8,-0.62), lambda: game.pick(-1), 1.5)
        button(self.menu, "START", (0,-0.62), game.start_race)
        button(self.menu, ">", (0.8,-0.62), lambda: game.pick(1), 1.5)
        self.setting = button(self.menu, "SETTINGS: AUTO GAS OFF", (0,-0.85), game.toggle_auto, 7)
        # touch zones: (center x, center z, label)
        self.zones = {'left': (-ar+0.22,-0.72,"<"), 'right': (-ar+0.62,-0.72,">"),
                      'brake': (ar-0.68,-0.72,"BRAKE"), 'gas': (ar-0.24,-0.72,"GAS")}
        self.pads = {}
        for key, (x, z, label) in self.zones.items():
            self.pads[key] = DirectFrame(parent=self.hud, pos=(x,0,z), frameSize=(-0.19,0.19,-0.19,0.19),
                                         frameColor=(0,0,0,0.3))
            text(self.hud, label, (x,z-0.02), 0.07)
        self.info = text(self.hud, "", (0,0.88), 0.07)
        self.big = text(self.hud, "", (0,0.25), 0.3, (1,0.85,0.2,1))
        self.speed = text(self.hud, "0", (0,-0.82), 0.12)
        text(self.hud, "km/h", (0,-0.93), 0.05)
        dial = LineSegs()
        dial.setThickness(4)
        for i in range(9):
            a = math.radians(-120+i*30)
            dial.setColor(1, 1 if i < 7 else 0.2, 1 if i < 7 else 0.1, 1)
            dial.moveTo(0.22*math.sin(a), 0, 0.22*math.cos(a))
            dial.drawTo(0.26*math.sin(a), 0, 0.26*math.cos(a))
        self.hud.attachNewNode(dial.create()).setPos(0,0,-0.72)
        needle = LineSegs()
        needle.setThickness(5)
        needle.setColor(1,0.3,0.1,1)
        needle.moveTo(0,0,0.1); needle.drawTo(0,0,0.22)
        self.needle = self.hud.attachNewNode(needle.create())
        self.needle.setPos(0,0,-0.72)
        DirectFrame(parent=self.end, frameSize=(-0.9,0.9,-0.5,0.55), frameColor=(0,0,0,0.75))
        self.result = text(self.end, "", (0,0.25), 0.11, (1,0.85,0.3,1))
        button(self.end, "RESTART", (0,-0.1), game.start_race)
        button(self.end, "MAIN MENU", (0,-0.32), game.show_menu)
        self.shown = 0.0

    def show(self, name):
        for n, node in (('menu',self.menu), ('hud',self.hud), ('end',self.end)):
            node.show() if n == name else node.hide()

    def read_controls(self):
        """Held state of each control (touch/mouse or arrow keys)."""
        w = self.base.mouseWatcherNode
        down = {k: False for k in self.zones}
        if w.hasMouse() and w.isButtonDown(MouseButton.one()):
            mx = w.getMouse().x*self.base.getAspectRatio()
            mz = w.getMouse().y
            for k, (x, z, _) in self.zones.items():
                down[k] = abs(mx-x) < 0.2 and abs(mz-z) < 0.24
        for k, key in (('left','arrow_left'), ('right','arrow_right'), ('gas','arrow_up'), ('brake','arrow_down')):
            down[k] = down[k] or self.base.keys.get(key, False)
            self.pads[k]['frameColor'] = (1,0.6,0.1,0.7) if down[k] else (0,0,0,0.3)
        return down

    def update_speed(self, kmh, dt, gas):
        self.shown += (kmh-self.shown)*min(1, 8*dt)
        self.speed.setText(str(round(self.shown)))
        self.speed.setScale(0.135 if gas else 0.12)
        self.needle.setR(-120 + self.shown*3)
