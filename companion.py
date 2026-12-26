import json, os, random, sys, time
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QApplication, QLabel, QMenu, QMessageBox, QInputDialog
import windows as win
from cat_pet import Cat

FILE = Path(os.getenv("APPDATA", Path.home())) / "CatPet/memory.json"
TRAITS = "playfulness curiosity affection laziness mischief independence sociability".split()
MODES = dict(calm=dict(laziness=25, playfulness=-20, mischief=-25, affection=-10),
             playful=dict(playfulness=20, curiosity=10, affection=10, laziness=-15),
             mischievous=dict(mischief=30, affection=15, laziness=-15))
# intensity: (seconds between requests, maximum per hour)
LEVELS = dict(low=(1200, 2), medium=(600, 4), high=(300, 8))
DEFAULT = dict(traits={t: 50 for t in TRAITS}, mode="playful", level="low", bubbles=True,
               learning=True, memory=True, dnd=False, night=True, allowed=[], counts={}, pos=None)
SAY = dict(attention=["Hey! Look at me!", "Pet me?", "You've been busy for a while.", "Catch me!"],
           thanks=["Yay!", "That was fun!", "Okay, back to work!"],
           ignored=["Hmm... busy again?", "I'll wait.", "Fine, I'll take a nap."],
           back=["You're back!", "Hello again!"])

def clean(data):
    d = json.loads(json.dumps(DEFAULT))
    for key, value in data.items():
        if key in d and (d[key] is None or type(value) is type(d[key])):
            d[key] = value
    d["traits"] = {t: max(5, min(95, float(d["traits"].get(t, 50)))) for t in TRAITS}
    d["mode"] = d["mode"] if d["mode"] in MODES else "playful"
    d["level"] = d["level"] if d["level"] in LEVELS else "low"
    return d

def load():
    try:
        return clean(json.loads(FILE.read_text("utf-8")))
    except FileNotFoundError:
        pass
    except Exception:
        os.replace(FILE, FILE.with_suffix(".bad"))
    return clean({})

def ask(text, title="Desktop Cat"):
    box = QMessageBox(QMessageBox.Question, title, text)
    box.setWindowFlag(Qt.WindowStaysOnTopHint)
    yes = box.addButton("Yes", QMessageBox.YesRole)
    box.setDefaultButton(box.addButton("Not now", QMessageBox.NoRole))
    box.exec()
    return box.clickedButton() is yes


class Companion(Cat):
    def __init__(self):
        self.m, self.paused, self.mood = load(), False, "relaxed"
        super().__init__()
        for t, v in self.m["traits"].items():  # old habits slowly fade
            self.m["traits"][t] = v + (50 - v) * .02
        if self.m["pos"]:
            self.x_, self.y_ = self.m["pos"]
            self.place()
        self.bubble = QLabel(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                             | Qt.WindowDoesNotAcceptFocus | Qt.WindowTransparentForInput)
        self.bubble.setAttribute(Qt.WA_ShowWithoutActivating)
        self.bubble.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.bubble.setStyleSheet("background:#fffaf2;color:#402f22;border:2px solid #a9825f;"
                                  "padding:6px 10px;font-size:13px")
        self.hide_bubble = QTimer(self, singleShot=True, timeout=self.bubble.hide)
        self.asked, self.waiting, self.away = [time.time()], 0, False
        self.pulse = QTimer(self, timeout=self.think)
        self.pulse.start(1000)
        self.saver = QTimer(self, timeout=self.save)
        self.saver.start(60000)

    def save(self):
        if not self.m["memory"]:
            return FILE.unlink(missing_ok=True)
        self.m["pos"] = [self.x_, self.y_]
        FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.m, indent=1), "utf-8")
        os.replace(tmp, FILE)

    def learn(self, **change):
        if self.m["learning"]:
            for t, v in change.items():
                self.m["traits"][t] = max(5, min(95, self.m["traits"][t] + v))

    def trait(self, name):
        return max(5, min(100, self.m["traits"][name] + MODES[self.m["mode"]].get(name, 0)))

    def say(self, text):
        if not self.m["bubbles"]:
            return
        self.bubble.setText(text)
        self.bubble.adjustSize()
        self.follow()
        self.bubble.show()
        self.hide_bubble.start(5000)

    def follow(self):
        g = self.area()
        x = max(g.left(), min(int(self.x_ - self.bubble.width() / 2), g.right() - self.bubble.width()))
        self.bubble.move(x, max(g.top(), int(self.y_ - self.height() - self.bubble.height())))

    def tick(self):
        if self.paused:
            self.clock.restart()
            return
        super().tick()
        if self.bubble.isVisible():
            self.follow()

    def next_action(self):
        if self.state == "sleeping":
            return self.set_state("stretching")
        t = self.trait
        w = dict(idle=30, walking=t("curiosity") * .6, running=t("playfulness") * .15,
                 sitting=t("laziness") * .25, sleeping=t("laziness") * .15,
                 playing=t("playfulness") * .2, jumping=t("playfulness") * .1, stretching=5)
        boost = dict(sleepy="sleeping", curious="walking", playful="playing", relaxed="sitting")
        w[boost[self.mood]] *= 2.5
        if self.m["dnd"]:
            w = dict(idle=4, sitting=3, sleeping=2)
        elif self.m["night"] and not 7 <= time.localtime().tm_hour < 23:
            w["sleeping"] *= 3
        pick = random.choices(list(w), list(w.values()))[0]
        self.m["counts"][pick] = self.m["counts"].get(pick, 0) + 1
        if pick in ("walking", "running"):
            return self.go(pick)
        secs = dict(idle=(3, 8), sitting=(5, 12), sleeping=(20, 70), playing=(2, 5))
        self.set_state(pick, random.uniform(*secs[pick]) if pick in secs else None)

    def think(self):
        now, idle = time.time(), win.idle_seconds()
        if random.random() < 1 / 180:
            self.mood = random.choice(["sleepy", "curious", "playful", "relaxed"])
        quiet = self.m["dnd"] or self.paused
        if self.away and idle < 5 and not quiet:
            self.say(random.choice(SAY["back"]))
            self.set_state("jumping")
        self.away = idle > 300
        if self.waiting and now - self.waiting > 20:
            self.waiting = 0
            if not self.away:
                self.learn(affection=-.5, independence=.5)
                self.say(random.choice(SAY["ignored"]))
        gap, limit = LEVELS[self.m["level"]]
        self.asked = [a for a in self.asked if now - a < 3600]
        busy = idle < 30
        last = self.asked[-1] if self.asked else 0
        if quiet or self.away or self.drag or len(self.asked) >= limit or now - last < gap * (1.5 if busy else 1):
            return
        self.asked.append(now)
        allowed = [w for w in win.windows() if w[1] in self.m["allowed"] and not w[3]]
        if self.m["mode"] == "mischievous" and allowed and not busy and random.random() < .3:
            return self.request_close(random.choice(allowed))
        c = QCursor.pos()
        # stop beside the cursor, never under it
        self.go("walking", c.x() + self.width(), c.y() + self.height() / 2)
        self.say(random.choice(SAY["attention"]))
        self.waiting = now

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and not self.moved:
            self.waiting = 0
            self.learn(playfulness=.4, affection=.4, sociability=.4)
            self.say(random.choice(SAY["thanks"]))
        super().mouseReleaseEvent(e)

    def request_close(self, w):
        hwnd, app, title, _ = w
        if self.m["dnd"] or app not in self.m["allowed"] or app in win.PROTECTED:
            return
        if not ask(f"Are you done here? Can I close this?\n\n{title}\n({app})"):
            return self.say("Okay, I'll leave it.")
        win.ask_close(hwnd)
        self.say("Asking it to close...")
        QTimer.singleShot(2500, lambda: self.say(
            "It's still open. It may need your answer." if win.exists(hwnd) else "Closed!"))

    def allow(self, app, on):
        if not on:
            self.m["allowed"].remove(app)
        elif ask(f"Let the cat ask to close {app} windows?"):
            self.m["allowed"].append(app)
        self.save()

    def put(self, key, value):
        self.m[key] = value
        if key == "dnd" and value:
            self.chase = False
            self.bubble.hide()
            self.set_state("sitting", 5)
        if key == "bubbles" and not value:
            self.bubble.hide()
        self.save()

    def check(self, menu, text, on, fn):
        a = menu.addAction(text)
        a.setCheckable(True)
        a.setChecked(on)
        a.toggled.connect(fn)

    def contextMenuEvent(self, e):
        menu = QMenu()
        self.check(menu, "Pause cat", self.paused, lambda v: setattr(self, "paused", v))
        self.check(menu, "Do Not Disturb", self.m["dnd"], lambda v: self.put("dnd", v))
        if not self.m["dnd"]:
            self.check(menu, "Follow cursor", self.chase, self.set_chase)
        menu.addAction("Sleep on the taskbar", self.sleep_on_taskbar)
        menu.addAction("Wake up and stretch", lambda: self.set_state("stretching"))
        apps = menu.addMenu("Open applications")
        for w in win.windows()[:15]:
            hwnd, app, title, mini = w
            sub = apps.addMenu(f"{app}: {title[:40]}".replace("&", "&&"))
            sub.addAction("Restore" if mini else "Bring to front", lambda h=hwnd: win.bring_forward(h))
            sub.addAction("Minimise", lambda h=hwnd: win.minimise(h))
            if app in win.PROTECTED:
                sub.addAction("Protected from closing").setEnabled(False)
                continue
            self.check(sub, "Allow close requests", app in self.m["allowed"],
                       lambda v, a=app: self.allow(a, v))
            if app in self.m["allowed"] and not self.m["dnd"]:
                sub.addAction("Ask to close...", lambda w=w: self.request_close(w))
        for label, key, options in (("Personality", "mode", MODES), ("Attention", "level", LEVELS)):
            sub = menu.addMenu(label)
            for o in options:
                self.check(sub, o.title(), self.m[key] == o, lambda _, k=key, o=o: self.put(k, o))
        mem = menu.addMenu("Memory")
        mem.addAction("About my cat", self.about)
        mem.addAction("View / edit memory", self.edit)
        mem.addAction("Reset personality", self.reset)
        for text, key in (("Speech bubbles", "bubbles"), ("Sleepier at night", "night"),
                          ("Adaptive learning", "learning"), ("Remember me", "memory")):
            self.check(mem, text, self.m[key], lambda v, k=key: self.put(k, v))
        sizes = menu.addMenu("Size")
        for label, k in (("Small", .5), ("Medium", .7), ("Large", 1.0)):
            sizes.addAction(label, lambda k=k: self.set_size(k))
        menu.addSeparator()
        menu.addAction("Exit", QApplication.quit)
        menu.exec(e.globalPos())
        self.clock.restart()

    def about(self):
        traits = "\n".join(f"{t.title()}: {self.trait(t):.0f}" for t in TRAITS)
        top = sorted(self.m["counts"], key=self.m["counts"].get, reverse=True)[:3]
        QMessageBox.information(None, "My cat", f"Mood: {self.mood}\n\n{traits}\n\n"
                                f"Most frequent activities: {', '.join(top) or 'none yet'}")

    def edit(self):
        text, ok = QInputDialog.getMultiLineText(None, "Memory", "Stored on this PC only:",
                                                 json.dumps(self.m, indent=1))
        if ok:
            try:
                self.m = clean(json.loads(text))
                self.save()
            except Exception:
                self.say("I couldn't read that, so nothing changed.")

    def reset(self):
        if ask("Reset personality and activity history?"):
            self.m.update(traits={t: 50 for t in TRAITS}, counts={})
            self.save()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    cat = Companion()
    app.aboutToQuit.connect(cat.save)
    cat.show()
    sys.exit(app.exec())
