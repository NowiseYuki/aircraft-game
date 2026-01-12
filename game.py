try:
    import framework32 as framework
except:
    import framework64 as framework
from manager import GameManager


# -------------------------------------------------------
#	game public interface
# -------------------------------------------------------

class Game:

    def __init__(self):
        self._manager = GameManager()

    def init(self):
        self._manager.init()

    def deinit(self):
        self._manager.deinit()

    def update(self, dt):
        self._manager.update(dt)

    def keyPressed(self, key):
        self._manager.key_pressed(key)

    def keyReleased(self, key):
        self._manager.key_released(key)

    def mouseClicked(self, x, y, isLeftButton):
        self._manager.mouse_clicked(x, y, isLeftButton)


# -------------------------------------------------------
#	finally we can run our game!
# -------------------------------------------------------

framework.runGame(Game())
