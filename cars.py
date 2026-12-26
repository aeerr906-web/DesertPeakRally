"""Car models, arcade physics, AI drivers and collisions."""
import math
from terrain import Mesh, road_x, road_z, ROAD

VMAX = 80/3.6  # hard limit, 80 km/h
# name, color, acceleration, steering, grip
CARS = [("Scorpion", (0.9,0.15,0.1), 7.0, 1.7, 6.0),
        ("Falcon",   (0.1,0.4,0.95), 8.0, 1.6, 5.0),
        ("Viper",    (0.15,0.75,0.3), 6.5, 2.0, 7.0),
        ("Mirage",   (0.95,0.75,0.1), 7.5, 1.8, 5.5),
        ("Phantom",  (0.6,0.2,0.8), 7.0, 1.8, 6.0)]

def clamp(v, a, b): return max(a, min(b, v))
def wrap(a): return (a+math.pi) % (2*math.pi) - math.pi

class Car:
    def __init__(self, parent, spec, x, y, skill=1.0):
        self.name, color, self.power, self.turn, self.grip = spec
        self.x, self.y, self.lane, self.skill = x, y, x-road_x(y), skill
        self.heading = self.move = math.atan2(road_x(y+4)-road_x(y), 4)
        self.speed = self.bounce = self.clock = 0.0
        self.finish = None
        self.node = parent.attachNewNode(self.name)
        shadow = Mesh()
        shadow.quad((-1.4,-2.3,0.08), (1.4,-2.3,0.08), (1.4,2.3,0.08), (-1.4,2.3,0.08), (0.08,)*3)
        shadow.attach(self.node)
        body = Mesh()
        body.box((0,0,0.75), (2,3.8,0.6), color)
        body.box((0,-0.3,1.3), (1.6,1.8,0.55), (0.15,0.25,0.35))
        body.box((0,-0.3,1.62), (1.65,1.3,0.12), color)
        body.box((0,-1.85,1.35), (2.1,0.4,0.12), color)
        for s in (-0.6, 0.6):
            body.box((s,1.92,0.8), (0.45,0.08,0.2), (1,1,0.7))
            body.box((s,-1.92,0.8), (0.45,0.08,0.2), (1,0.05,0.05))
        self.body = body.attach(self.node)
        wheels = Mesh()
        for sx in (-1.05, 1.05):
            for sy in (-1.25, 1.25):
                wheels.box((sx,sy,0.45), (0.45,0.85,0.85), (0.07,)*3)
        wheels.attach(self.node)
        self.place(0)

    def drive(self, dt, gas, brake, steer):
        """steer: +1 = right. Returns nothing; updates the car."""
        slope = (road_z(self.y+1)-road_z(self.y-1))/2 * math.cos(self.move)
        acc = self.power*(1-0.5*self.speed/VMAX) if gas else -2.5
        if brake: acc = -14
        acc -= 5*slope
        self.speed = clamp(self.speed + acc*dt, 0, VMAX*self.skill)
        authority = min(1, self.speed/7)
        self.heading += steer*self.turn*authority*(1-0.3*self.speed/VMAX)*dt
        # velocity lags behind the nose: this gives the drift
        grip = self.grip*(0.55 if brake and abs(steer) > 0.3 else 1)
        self.move += wrap(self.heading-self.move)*min(1, grip*dt)
        self.x += math.sin(self.move)*self.speed*dt
        self.y = max(-30, self.y + math.cos(self.move)*self.speed*dt)
        off = self.x-road_x(self.y)
        hit = False
        if abs(off) > ROAD-1:  # barrier
            self.x = road_x(self.y) + math.copysign(ROAD-1, off)
            road_dir = math.atan2(road_x(self.y+4)-road_x(self.y), 4)
            self.heading += wrap(road_dir-self.heading)*min(1, 5*dt)
            self.move = road_dir
            self.speed *= 0.4**dt
            hit = self.speed > 5
        self.clock += dt
        self.bounce *= 0.02**dt
        self.place(acc)
        return hit

    def place(self, acc):
        self.node.setPos(self.x, self.y, road_z(self.y)+0.05)
        pitch = math.degrees(math.atan((road_z(self.y+2)-road_z(self.y-2))/4))
        self.node.setHpr(-math.degrees(self.heading), pitch*math.cos(self.heading), 0)
        self.body.setZ(math.sin(self.clock*18)*(0.008*self.speed/VMAX + self.bounce*0.15))
        self.body.setP(clamp(acc*0.25, -3, 2))

    def ai(self, obstacles):
        lane = self.lane
        for ox, oy, _ in obstacles:
            if 0 < oy-self.y < 30 and abs(ox-road_x(oy)-lane) < 3.5:
                lane = -math.copysign(2, ox-road_x(oy))
        look = 8 + self.speed*0.4
        want = math.atan2(road_x(self.y+look)+lane-self.x, look)
        steer = clamp(wrap(want-self.heading)*3, -1, 1)
        bend = abs(wrap(math.atan2(road_x(self.y+34)-road_x(self.y+30), 4) - self.heading))
        target = VMAX*self.skill*clamp(1.15-bend*0.35, 0.65, 1)
        return self.speed < target, self.speed > target+2, steer

def collide(cars, obstacles):
    """Resolve car-car and car-rock hits. Returns the set of cars that were hit."""
    hit = set()
    for i, a in enumerate(cars):
        for b in cars[i+1:]:
            dx, dy = a.x-b.x, a.y-b.y
            d = math.hypot(dx, dy)
            if d < 2.6:
                nx, ny = (dx/d, dy/d) if d > 0.01 else (1, 0)
                push = (2.6-d)/2
                a.x += nx*push; a.y += ny*push
                b.x -= nx*push; b.y -= ny*push
                for c in (a, b):
                    c.speed *= 0.97
                    c.bounce = 1
                    hit.add(c)
        for ox, oy, r in obstacles:
            d = math.hypot(a.x-ox, a.y-oy)
            if 0.01 < d < r+1.2:
                a.x = ox + (a.x-ox)/d*(r+1.2)
                a.y = oy + (a.y-oy)/d*(r+1.2)
                a.speed *= 0.6
                a.bounce = 1
                hit.add(a)
    return hit
