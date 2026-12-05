import sys, os, random, math
from PySide6.QtCore import Qt, QTimer, QPoint, QRect
from PySide6.QtGui import QPixmap, QPainter, QFont, QColor, QCursor
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QMenu, QInputDialog, QMessageBox

def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

class Bubble(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setWordWrap(True)
        self.label.setFont(QFont("Microsoft YaHei UI", 10))
        self.label.setStyleSheet("QLabel { background: rgba(255,250,235,242); color: #624332; border: 1px solid #d9b995; border-radius: 13px; padding: 8px 12px; }")
        self.timer = QTimer(self); self.timer.setSingleShot(True); self.timer.timeout.connect(self.hide)
    def say(self, text, pet_rect):
        self.label.setText(text); self.label.adjustSize()
        w=max(150,min(260,self.label.sizeHint().width())); h=max(42,self.label.sizeHint().height())
        self.resize(w,h); self.label.setGeometry(0,0,w,h)
        screen=QApplication.primaryScreen().availableGeometry()
        x=pet_rect.right()-w+12; y=pet_rect.top()-h-10
        if y<screen.top()+4: y=pet_rect.bottom()+8
        if x<screen.left()+4: x=pet_rect.left()
        x=max(screen.left()+4,min(x,screen.right()-w-4)); y=max(screen.top()+4,min(y,screen.bottom()-h-4))
        self.move(x,y); self.show(); self.raise_(); self.timer.start(3000)

class Pet(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground); self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowTitle("小芦桌面宠物")
        self.pix=QPixmap(resource_path("xiaolu.png"))
        if self.pix.isNull():
            QMessageBox.critical(None,"小芦","找不到角色图片 xiaolu.png"); sys.exit(1)
        self.resize(210, int(210*self.pix.height()/self.pix.width()))
        screen=QApplication.primaryScreen().availableGeometry()
        self.move(screen.right()-self.width()-90, screen.bottom()-self.height()-60)
        self.bubble=Bubble(); self.drag_offset=None; self.drag_start=None; self.was_drag=False
        self.topmost=True; self.follow=False; self.walking=False; self.sleeping=False
        self.anim="idle"; self.anim_step=0; self.walk_dir=1; self.walk_count=0
        self.lines={
          "tap":["啾啾！你终于看我啦。","摸鱼可以，记得带上我。","今天也要元气满满！","我不是一颗毛球，我是芦丁鸡！","有好吃的吗？我闻到啦。"],
          "head":["呼噜呼噜，好舒服～","再摸一下嘛！","头顶今日份幸福已到账。"],
          "food":["啊呜！好吃！","谢谢投喂，幸福到冒泡！","还、还有吗？就一小口！"],
          "chat":["我在听哦，啾。","今天也辛苦啦，歇一会儿吧。","要不要一起发会儿呆？"]}
        self.anim_timer=QTimer(self); self.anim_timer.timeout.connect(self.tick); self.anim_timer.start(45)
        self.move_timer=QTimer(self); self.move_timer.timeout.connect(self.move_tick); self.move_timer.start(55)
        self.show()
    def rect_global(self): return QRect(self.mapToGlobal(QPoint(0,0)),self.size())
    def say(self,text=None,kind="tap"): self.bubble.say(text or random.choice(self.lines[kind]),self.rect_global())
    def tick(self):
        self.anim_step+=1
        if self.anim not in ("idle","sleep") and self.anim_step>17: self.anim="idle"; self.anim_step=0
        self.update()
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.SmoothPixmapTransform); p.setRenderHint(QPainter.Antialiasing)
        w,h=self.width(),self.height(); sx=sy=1.0; dx=dy=0; t=self.anim_step
        if self.sleeping or self.anim=="sleep": sy=.96
        elif self.anim=="jump": dy=-int(22*math.sin(math.pi*min(t,17)/17))
        elif self.anim=="squash":
            sy=.78 if t<5 else (1.10 if t<10 else 1.0); sx=1.12 if t<5 else (.94 if t<10 else 1.0)
        elif self.anim=="shake": dx=int(7*math.sin(t*1.6))
        elif self.anim=="run": sx=1.04 if t%4<2 else .96; dy=-3 if t%4<2 else 2
        dw,dh=int(w*sx),int(h*sy); target=QRect((w-dw)//2+dx,(h-dh)//2+dy,dw,dh)
        p.drawPixmap(target,self.pix)
        if self.sleeping:
            p.setPen(QColor("#72533e")); p.setFont(QFont("Microsoft YaHei UI",12,QFont.Bold)); p.drawText(QRect(w-48,4,45,30),Qt.AlignCenter,"Z z")
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.drag_offset=e.globalPosition().toPoint()-self.frameGeometry().topLeft()
            self.drag_start=e.globalPosition().toPoint(); self.was_drag=False
        elif e.button()==Qt.RightButton: self.menu(e.globalPosition().toPoint())
    def mouseMoveEvent(self,e):
        if self.drag_offset is not None and e.buttons() & Qt.LeftButton:
            self.move(e.globalPosition().toPoint()-self.drag_offset)
            if (e.globalPosition().toPoint()-self.drag_start).manhattanLength()>4:
                self.was_drag=True; self.anim="run"; self.anim_step=(self.anim_step+1)%18; self.update()
    def mouseReleaseEvent(self,e):
        if e.button()==Qt.LeftButton:
            if self.drag_offset is not None and not self.was_drag: self.trigger()
            self.drag_offset=None
            if not self.walking and not self.sleeping: self.anim="idle"
    def wheelEvent(self,e):
        nw=max(90,min(620,int(self.width()*(1.10 if e.angleDelta().y()>0 else .90))))
        self.resize(nw,int(nw*self.pix.height()/self.pix.width()))
    def trigger(self):
        self.sleeping=False; self.anim=random.choice(["jump","squash","shake"]); self.anim_step=0; self.say()
    def move_tick(self):
        if self.follow:
            cur=QCursor.pos(); c=self.frameGeometry().center(); dx,dy=cur.x()-c.x(),cur.y()-c.y()
            if abs(dx)+abs(dy)>120:
                self.move(self.x()+max(-5,min(5,int(dx/35))),self.y()+max(-4,min(4,int(dy/45))))
                self.anim="run"; self.anim_step=(self.anim_step+1)%18; self.update()
        elif self.walking and not self.sleeping:
            self.walk_count+=1; self.move(self.x()+self.walk_dir*2,self.y())
            if self.walk_count%75==0: self.walk_dir*=-1
            self.anim="run"; self.anim_step=(self.anim_step+1)%18; self.update()
    def menu(self,pos):
        m=QMenu(); m.setFont(QFont("Microsoft YaHei UI",10))
        acts={}
        for key,label in [("chat","陪我聊聊天"),("head","摸摸头"),("food","喂吃的")]: acts[key]=m.addAction(label)
        m.addSeparator()
        acts["walk"]=m.addAction("停止走路" if self.walking else "让她走路")
        acts["sleep"]=m.addAction("叫醒她" if self.sleeping else "让她睡觉")
        acts["follow"]=m.addAction("取消跟随鼠标" if self.follow else "跟随鼠标")
        m.addSeparator(); acts["size"]=m.addAction("调整大小…")
        acts["top"]=m.addAction("取消置顶" if self.topmost else "始终置顶")
        m.addSeparator(); acts["exit"]=m.addAction("退出程序")
        chosen=m.exec(pos)
        key=next((k for k,a in acts.items() if a==chosen),None)
        if key=="chat":
            s,ok=QInputDialog.getText(self,"和小芦聊天","想对小芦说什么？")
            if ok and s.strip(): self.say("你说：“"+s.strip()[:36]+"”\n啾啾！我收到啦。","chat")
        elif key=="head": self.sleeping=False; self.anim="jump"; self.anim_step=0; self.say(kind="head")
        elif key=="food": self.sleeping=False; self.anim="squash"; self.anim_step=0; self.say(kind="food")
        elif key=="walk":
            self.walking=not self.walking
            if self.walking: self.sleeping=False; self.say("散步时间到！跟上我～")
            else: self.anim="idle"; self.say("散步结束，呼～")
        elif key=="sleep":
            self.sleeping=not self.sleeping; self.walking=False; self.anim="sleep" if self.sleeping else "idle"
            self.say("晚安，啾……" if self.sleeping else "睡醒啦！")
        elif key=="follow": self.follow=not self.follow; self.say("我会跟着你哦！" if self.follow else "好啦，我就在这里。")
        elif key=="size":
            n,ok=QInputDialog.getInt(self,"调整大小","角色宽度（像素）",self.width(),90,620,10)
            if ok: self.resize(n,int(n*self.pix.height()/self.pix.width()))
        elif key=="top":
            self.topmost=not self.topmost; self.setWindowFlag(Qt.WindowStaysOnTopHint,self.topmost); self.show()
            self.say("置顶已开启。" if self.topmost else "置顶已关闭。")
        elif key=="exit": QApplication.quit()

if __name__=="__main__":
    app=QApplication(sys.argv); app.setApplicationName("小芦桌面宠物")
    pet=Pet(); sys.exit(app.exec())
