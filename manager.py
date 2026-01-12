# -*- coding: utf-8 -*-
from entities import Ship, Aircraft


class GameManager:
    """
    Управляет всеми игровыми сущностями: кораблем и самолетами.
    Обрабатывает ввод пользователя и координирует взаимодействия между объектами.
    """

    def __init__(self):

        self._ship = Ship()
        self._aircrafts = [
            Aircraft() for _ in range(5)
        ]
        self._target = None

    def init_ship(self):
        self._ship.init()

    def init_aircrafts(self):
        for aircraft in self._aircrafts:
            aircraft.init()

    def init(self):
        self.init_ship()
        self.init_aircrafts()

    def deinit_ship(self):
        self._ship.deinit()

    def deinit_aircraft(self):
        for aircraft in self._aircrafts:
            aircraft.deinit()

    def deinit(self):

        self.deinit_ship()
        self.deinit_aircraft()

    def update(self, dt):
        self._ship.update(dt)
        for aircraft in self._aircrafts:
            aircraft.update(dt, self._ship, self._target)

    def key_pressed(self, key):
        self._ship.keyPressed(key)

    def key_released(self, key):
        self._ship.keyReleased(key)

    def mouse_clicked(self, x, y, is_left_button):
        """
        Метод обрабатывает событие клика мыши.
        Если нажата левая кнопка, устанавливает цель для самолетов.
        Если нажата правая кнопка, запускает самолет с палубы, если таковой имеется.
        """
        if is_left_button:
            self._target = (x, y)
            self._ship.mouseClicked(x, y, is_left_button)
        else:
            aircraft = self.get_aircraft_on_deck()
            if aircraft is not None:
                aircraft.run_aircraft(self._target)

    def get_aircraft_on_deck(self):
        """
        Метод ищет первый доступный самолет на палубе
        """
        for aircraft in self._aircrafts:
            if aircraft.is_on_deck():
                return aircraft
        return None
