import random, sys
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QPoint, QElapsedTimer
from PySide6.QtGui import QPixmap, QPainter, QTransform, QCursor, QGuiApplication
from PySide6.QtWidgets import QApplication, QWidget, QMenu

ASSETS = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "assets/cat"
FPS = dict(idle=3, walking=10, running=14, sitting=3, sleeping=2,
           jumping=8, playing=6, stretching=6)
SPEED = dict(walking=70, running=230)  # pixels per second


class Cat(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.Tool | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.raw = {n: [QPixmap(str(p)) for p in sorted((ASSETS / n).glob("*.png"))]
                    for n in FPS}
        self.chase, self.drag, self.flip = False, None, False
        self.set_size(0.7)
        g = QGuiApplication.primaryScreen().availableGeometry()
        self.x_, self.y_ = float(g.center().x()), float(self.floor(g))
        self.set_state("idle", 3)
        self.clock = QElapsedTimer()
        self.clock.start()
        self.timer = QTimer(self, timeout=self.tick)
        self.timer.start(16)

    def set_size(self, k):
        self.frames = {n: [p.scaledToHeight(int(p.height() * k), Qt.SmoothTransformation)
                           for p in v] for n, v in self.raw.items()}
        every = [p for v in self.frames.values() for p in v]
        self.setFixedSize(max(p.width() for p in every), max(p.height() for p in every))

    def area(self):
        """Work area (excludes the taskbar) of the monitor the cat is on or nearest."""
        p = QPoint(int(self.x_), int(self.y_ - self.height() / 2))
        s = QGuiApplication.screenAt(p) or min(
            QGuiApplication.screens(),
            key=lambda s: (s.geometry().center() - p).manhattanLength())
        return s.availableGeometry()

    def floor(self, g):
        return g.y() + g.height()

    def set_state(self, name, secs=None, target=None):
        self.state, self.t, self.target = name, 0.0, target
        self.duration = secs or len(self.frames[name]) / FPS[name]
        if name == "jumping":
            self.base = self.y_

    def go(self, gait, x=None, y=None):
        screen = random.choice(QGuiApplication.screens()) if random.random() < .15 else None
        g = screen.availableGeometry() if screen else self.area()
        if x is None:
            x = random.uniform(g.left(), g.right())
            # mostly stroll along the taskbar edge, sometimes explore higher
            y = self.floor(g) if random.random() < .7 else random.uniform(
                g.top() + self.height(), self.floor(g))
        self.set_state(gait, 60, (x, y))

    def next_action(self):
        if self.state == "sleeping":
            return self.set_state("stretching")
        pick = random.choices(
            ["idle", "walk", "run", "sitting", "sleeping", "playing", "stretching", "jumping"],
            [22, 34, 8, 12, 7, 7, 5, 5])[0]
        if pick in ("walk", "run"):
            return self.go("walking" if pick == "walk" else "running")
        secs = dict(idle=(2, 6), sitting=(4, 10), sleeping=(20, 60), playing=(2, 5))
        self.set_state(pick, random.uniform(*secs[pick]) if pick in secs else None)

    def tick(self):
        dt = min(self.clock.restart() / 1000, .05)
        if self.drag is not None:
            return
        self.t += dt
        if self.chase and self.state not in ("jumping", "stretching"):
            c = QCursor.pos()
            dx, dy = c.x() - self.x_, c.y() + self.height() / 2 - self.y_
            if abs(dx) + abs(dy) > 90:
                if self.state != "running":
                    self.set_state("running", 60)
                self.target = (c.x(), c.y() + self.height() / 2)
            elif self.state == "running":
                self.set_state("playing", 2)
        if self.target:
            dx, dy = self.target[0] - self.x_, self.target[1] - self.y_
            dist = (dx * dx + dy * dy) ** .5
            step = SPEED[self.state] * dt
            if abs(dx) > 2:
                self.flip = dx < 0
            if dist <= step:
                self.x_, self.y_ = self.target
                self.next_action()
            else:
                self.x_ += dx / dist * step
                self.y_ += dy / dist * step
        elif self.t >= self.duration:
            if self.state == "jumping":
                self.y_ = self.base
            self.next_action()
        elif self.state == "jumping":
            p = self.t / self.duration
            self.y_ = self.base - 4 * 90 * p * (1 - p)
            self.x_ += (-90 if self.flip else 90) * dt
        self.place()

    def place(self):
        g = self.area()
        half = self.width() / 2
        self.x_ = max(g.left() + half, min(self.x_, g.right() - half))
        top = g.top() + (0 if self.state == "jumping" else self.height())
        self.y_ = max(top, min(self.y_, self.floor(g)))
        self.move(int(self.x_ - half), int(self.y_ - self.height()))
        self.update()

    def paintEvent(self, _):
        v = self.frames[self.state]
        i = int(self.t * FPS[self.state])
        if self.state in ("jumping", "stretching"):
            i = min(int(self.t / self.duration * len(v)), len(v) - 1)
        pix = v[i % len(v)]
        if self.flip and self.state in ("walking", "running", "jumping"):
            pix = pix.transformed(QTransform().scale(-1, 1))
        QPainter(self).drawPixmap((self.width() - pix.width()) // 2,
                                  self.height() - pix.height(), pix)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.press = e.globalPosition().toPoint()
            self.offset = QPoint(int(self.x_), int(self.y_)) - self.press
            self.moved = False

    def mouseMoveEvent(self, e):
        if not e.buttons() & Qt.LeftButton:
            return
        p = e.globalPosition().toPoint()
        if self.moved or (p - self.press).manhattanLength() > 6:
            if not self.moved:
                self.moved, self.drag = True, True
                self.set_state("idle", 2)
            self.x_, self.y_ = (p + self.offset).x(), (p + self.offset).y()
            self.move(int(self.x_ - self.width() / 2), int(self.y_ - self.height()))
            self.update()

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        if self.moved:
            self.drag = None
            self.clock.restart()
            self.set_state("sitting", 4)
        elif self.state == "sleeping":
            self.set_state("stretching")
        else:
            self.set_state(random.choice(["playing", "jumping"]))

    def contextMenuEvent(self, e):
        m = QMenu()
        a = m.addAction("Chase my cursor")
        a.setCheckable(True)
        a.setChecked(self.chase)
        a.toggled.connect(self.set_chase)
        m.addAction("Sleep on the taskbar", self.sleep_on_taskbar)
        m.addAction("Stretch", lambda: self.set_state("stretching"))
        sizes = m.addMenu("Size")
        for label, k in (("Small", .5), ("Medium", .7), ("Large", 1.0)):
            sizes.addAction(label, lambda k=k: self.set_size(k))
        m.addSeparator()
        m.addAction("Quit", QApplication.quit)
        m.exec(e.globalPos())
        self.clock.restart()

    def set_chase(self, on):
        self.chase = on
        self.set_state("idle", 1)

    def sleep_on_taskbar(self):
        self.chase = False
        self.y_ = self.floor(self.area())
        self.set_state("sleeping", 120)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    cat = Cat()
    cat.show()
    sys.exit(app.exec())
