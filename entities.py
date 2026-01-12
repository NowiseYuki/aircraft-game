# -*- coding: utf-8 -*-
"""
Определяет основные игровые сущности: Корабль (Ship) и Самолет (Aircraft).
Содержит всю логику их поведения и жизненного цикла.
"""
try:
    import framework32 as framework
except:
    import framework64 as framework
import math

from params import Params
from vector import Vector2


# -------------------------------------------------------
#	Aircraft logic
# -------------------------------------------------------

class Aircraft:
    class State:
        """Состояния жизненного цикла самолета."""
        ON_DECK = 0     # НА ПАЛУБЕ
        TAKING_OFF = 1  # ВЗЛЕТ
        FLYING = 2      # ПОЛЕТ
        RETURNING = 3   # ВОЗВРАЩЕНИЕ
        LANDING = 4     # ПОСАДКА
        REFUELING = 5   # ДОЗАПРАВКА

    def __init__(self):
        self._model = None
        self._position = Vector2()
        self._angle = 0.0
        self._target = None
        self._state = self.State.ON_DECK
        self._speed = 0.0
        self._takeoff_progress = 0.0
        self._on_final_approach = False
        self._refuel_timer = 0.0

        self._flight_timer = 0.0
        self._is_overshooting = False
        self._overshoot_start_pos = None

    def init(self, target=None):
        self._state = self.State.ON_DECK
        self._model = None
        self._speed = 0.0
        self._takeoff_progress = 0.0
        self._on_final_approach = False
        self._refuel_timer = 0.0
        self._flight_timer = 0.0
        self._is_overshooting = False
        self._overshoot_start_pos = None

    def deinit(self):
        """Учитожение модели самолета + отправка её на дозаправку"""
        if self._model:
            framework.destroyModel(self._model)
            self._model = None
        self._state = self.State.REFUELING

    def _update_taking_off(self, dt, ship):
        """
        СТАТУС ВЗЛЕТА
        Самолет отрисовывается и взлетает с ускорением вдоль корабля от кормы до носа.
        """
        ship_stern = ship.get_stern_position()
        ship_bow = ship.get_bow_position()

        # Ускорение
        self._speed += Params.Aircraft.TAKEOFF_ACCELERATION * dt
        distance_to_move = self._speed * dt

        runway_vector = ship_bow - ship_stern
        runway_length = runway_vector.length()
        runway_direction = runway_vector.normalized()

        self._takeoff_progress += distance_to_move

        # Переход в состояние полета при достижении носа корабля
        if self._takeoff_progress >= runway_length:
            self._state = Aircraft.State.FLYING
            return

        self._position = ship_stern + runway_direction * self._takeoff_progress
        self._angle = math.atan2(runway_direction.y, runway_direction.x)

        framework.placeModel(self._model, self._position.x, self._position.y, self._angle)

    def _update_flying(self, dt, target):
        """
        СТАТУС ПОЛЕТА.
        Логика полета и атаки. Погоня -> Пролет.
        """

        # Проверка на наличие цели. Если нет - самолет летит прямо
        if not target:
            move_direction = Vector2(math.cos(self._angle), math.sin(self._angle))
            self._position += move_direction * Params.Aircraft.LINEAR_SPEED * dt
            framework.placeModel(self._model, self._position.x, self._position.y, self._angle)
            return

        # Пролет над целью. Самолет летит прямо, пока не пролетит заданную дистанцию.
        if self._is_overshooting:
            distance_from_start = (self._position - self._overshoot_start_pos).length()
            if distance_from_start >= Params.Aircraft.ATTACK_RUN_OVERSHOOT_DISTANCE:
                self._is_overshooting = False

            move_direction = Vector2(math.cos(self._angle), math.sin(self._angle))
            self._position += move_direction * Params.Aircraft.LINEAR_SPEED * dt
            framework.placeModel(self._model, self._position.x, self._position.y, self._angle)
        else:
            # Погоня за целью
            target_pos = Vector2(target[0], target[1])
            to_target_vec = target_pos - self._position
            distance = to_target_vec.length()

            # Если цель рядом - переход в режим пролета над целью
            if distance < Params.Aircraft.TARGET_THRESHOLD:
                self._is_overshooting = True
                self._overshoot_start_pos = self._position

            # Плавный поворот над целью
            target_angle = math.atan2(to_target_vec.y, to_target_vec.x)
            delta_angle = target_angle - self._angle
            while delta_angle > math.pi: delta_angle -= 2 * math.pi
            while delta_angle < -math.pi: delta_angle += 2 * math.pi

            max_turn = Params.Aircraft.ANGULAR_SPEED * dt
            if abs(delta_angle) < max_turn:
                self._angle = target_angle
            else:
                self._angle += math.copysign(max_turn, delta_angle)

            # Нормализация угла
            while self._angle > math.pi: self._angle -= 2 * math.pi
            while self._angle < -math.pi: self._angle += 2 * math.pi

            # Движение вперед по текущему направлению
            move_direction = Vector2(math.cos(self._angle), math.sin(self._angle))
            self._position += move_direction * Params.Aircraft.LINEAR_SPEED * dt
            framework.placeModel(self._model, self._position.x, self._position.y, self._angle)

    def _update_returning(self, dt, ship):
        """
        СТАТУС ВОЗВЩАРЕЩНИЯ.
        Состоит из двух этапов:
            - ЭТАП 1. Преследование точки посадки (перед носом корабля)
            - ЭТАП 2. Заход на посадку со стороны носа корабля
        """
        ship_bow = ship.get_bow_position()
        final_target_pos = None

        if self._on_final_approach:
            # ЭТАП 2: Финальный заход. Цель - только нос корабля.
            final_target_pos = ship_bow
        else:
            # ЭТАП 1: Преследование точки захода на посадку
            ship_forward_dir = Vector2(math.cos(ship._angle), math.sin(ship._angle))
            landing_approach_point = ship_bow + ship_forward_dir * Params.Aircraft.LANDING_APPROACH_DISTANCE

            distance_to_approach = (landing_approach_point - self._position).length()

            # Переход на этап 2, если самолет приблизился к точке захода
            if distance_to_approach < Params.Aircraft.TARGET_THRESHOLD:
                self._on_final_approach = True
                final_target_pos = ship_bow
            else:
                # Расчёт на упреждение
                prediction_time = distance_to_approach / Params.Aircraft.LINEAR_SPEED
                final_target_pos = landing_approach_point + ship.get_velocity() * prediction_time

        # Переход в состояние посадки, только на финальном заходе
        distance_to_bow = (ship_bow - self._position).length()
        if self._on_final_approach and distance_to_bow < Params.Aircraft.SHIP_LANDING_THRESHOLD:
            self._state = self.State.LANDING
            # Подготовка к посадке: выравнивание по палубе, установка скорости
            runway_vec = ship.get_stern_position() - ship_bow
            self._position = ship_bow
            self._angle = math.atan2(runway_vec.y, runway_vec.x)
            self._speed = Params.Aircraft.LINEAR_SPEED
            return

        # Поворот и движение к выбранной цели (final_target_pos)
        to_target_vec = final_target_pos - self._position
        target_angle = math.atan2(to_target_vec.y, to_target_vec.x)

        delta_angle = target_angle - self._angle
        while delta_angle > math.pi: delta_angle -= 2 * math.pi
        while delta_angle < -math.pi: delta_angle += 2 * math.pi

        max_turn = Params.Aircraft.ANGULAR_SPEED * dt

        if abs(delta_angle) < max_turn:
            self._angle = target_angle
        else:
            turn_direction = 1 if delta_angle > 0 else -1
            self._angle += max_turn * turn_direction

        while self._angle > math.pi: self._angle -= 2 * math.pi
        while self._angle < -math.pi: self._angle += 2 * math.pi

        move_direction = Vector2(math.cos(self._angle), math.sin(self._angle))
        self._position += move_direction * Params.Aircraft.LINEAR_SPEED * dt

        framework.placeModel(self._model, self._position.x, self._position.y, self._angle)

    def _update_landing(self, dt, ship):
        """СТАТУС ПОСАДКИ. Самолет замедляется и движется от носа к корме."""
        # Замедляемся до минимальной скорости
        self._speed -= Params.Aircraft.LANDING_DECELERATION * dt
        if self._speed < Params.Aircraft.MINIMUM_LANDING_SPEED:
            self._speed = Params.Aircraft.MINIMUM_LANDING_SPEED

        ship_stern = ship.get_stern_position()
        ship_bow = ship.get_bow_position()
        runway_vec = ship_stern - ship_bow
        runway_dir = runway_vec.normalized()

        self._position += runway_dir * self._speed * dt

        # Проверка - долетел ли самолет до кормы
        to_stern_vec = ship_stern - self._position
        if to_stern_vec.dot(runway_dir) < 0:
            # Переход в статус REFUELING
            self._state = self.State.REFUELING
            self._refuel_timer = Params.Aircraft.TIME_ON_REFUELING
            if self._model:
                framework.destroyModel(self._model)
                self._model = None
            return

        framework.placeModel(self._model, self._position.x, self._position.y, self._angle)

    def _update_refueling(self, dt):
        """СТАТУС ДОЗАПРАВКА. Ожидание таймера."""
        self._refuel_timer -= dt
        if self._refuel_timer <= 0:
            self._state = self.State.ON_DECK

    def update(self, dt, ship, target):
        """
        Метод обновления положения самолета. Работает по принципу state machine.
        Ориентирован на значение атрибута _state
        """
        self._target = target

        # Логика полетного таймера
        if self._state == self.State.FLYING:
            self._flight_timer -= dt
            if self._flight_timer <= 0:
                # Время полета закончилось. Переход в статус RETURNING
                self._state = self.State.RETURNING
                self._on_final_approach = False  # Сброс флага для нового цикла возвращения

        # State machine
        if self._state == self.State.TAKING_OFF:
            self._update_taking_off(dt, ship)
        elif self._state == self.State.FLYING:
            self._update_flying(dt, target)
        elif self._state == self.State.RETURNING:
            self._update_returning(dt, ship)
        elif self._state == self.State.LANDING:
            self._update_landing(dt, ship)
        elif self._state == self.State.REFUELING:
            self._update_refueling(dt)
        elif self._model:
            # Запасной вариант для отрисовки, если состояние не обработано
            framework.placeModel(self._model, self._position.x, self._position.y, self._angle)

    def run_aircraft(self, target=None):
        """Запуск самолета с палубы."""
        if self._state == self.State.ON_DECK:
            self._model = framework.createAircraftModel()
            self._state = self.State.TAKING_OFF
            self._target = target
            self._speed = 0.0
            self._takeoff_progress = 0.0
            self._on_final_approach = False
            # Установка таймеров и флагов для полета
            self._flight_timer = Params.Aircraft.TIME_ON_AIR
            self._is_overshooting = False
            self._overshoot_start_pos = None

    def is_on_deck(self):
        """Проверка самолета, находится ли он на палубе и готов к вылету."""
        return self._state == self.State.ON_DECK


# -------------------------------------------------------
#	Ship logic
# -------------------------------------------------------

class Ship:
    def __init__(self):
        self._model = None
        self._position = None
        self._angle = 0.0
        self._input = None
        self._velocity = Vector2()

    def init(self):
        assert not self._model
        self._model = framework.createShipModel()
        self._position = Vector2()
        self._angle = 0.0
        self._velocity = Vector2()
        self._input = {
            framework.Keys.FORWARD: False,
            framework.Keys.BACKWARD: False,
            framework.Keys.LEFT: False,
            framework.Keys.RIGHT: False
        }

    def deinit(self):
        assert self._model
        framework.destroyModel(self._model)
        self._model = None

    def update_position(self, dt):
        """
        Обновление позиции корабля на основе ввода игрока.
        Возвращает новые координаты x, y.
        """
        linearSpeed = 0.0
        angularSpeed = 0.0

        if self._input[framework.Keys.FORWARD]:
            linearSpeed = Params.Ship.LINEAR_SPEED
        elif self._input[framework.Keys.BACKWARD]:
            linearSpeed = -Params.Ship.LINEAR_SPEED

        if self._input[framework.Keys.LEFT] and linearSpeed != 0.0:
            angularSpeed = Params.Ship.ANGULAR_SPEED
        elif self._input[framework.Keys.RIGHT] and linearSpeed != 0.0:
            angularSpeed = -Params.Ship.ANGULAR_SPEED

        self._angle = self._angle + angularSpeed * dt

        move_dir = Vector2(math.cos(self._angle), math.sin(self._angle))
        self._velocity = move_dir * linearSpeed
        self._position = self._position + self._velocity * dt

        return self._position.x, self._position.y

    def get_velocity(self):
        """Метод возвращает скорость корабля."""
        return self._velocity

    def update(self, dt):
        pos_x, pos_y = self.update_position(dt)
        framework.placeModel(self._model, pos_x, pos_y, self._angle)

    def keyPressed(self, key):
        self._input[key] = True

    def keyReleased(self, key):
        self._input[key] = False

    def mouseClicked(self, x, y, isLeftButton):
        if isLeftButton:
            framework.placeGoalModel(x, y)
        else:
            model = framework.createAircraftModel()
            framework.placeModel(model, x, y, 0.0)

    def get_bow_position(self):
        """Метод возвращает координаты носа корабля"""
        half_length = Params.Ship.LENGTH / 2.0

        bow_x = self._position.x + half_length * math.cos(self._angle)
        bow_y = self._position.y + half_length * math.sin(self._angle)
        return Vector2(bow_x, bow_y)

    def get_stern_position(self):
        """Метод возвращает координаты кормы корабля"""
        half_length = Params.Ship.LENGTH / 2.0

        stern_x = self._position.x - half_length * math.cos(self._angle)
        stern_y = self._position.y - half_length * math.sin(self._angle)
        return Vector2(stern_x, stern_y)
