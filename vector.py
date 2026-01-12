# -*- coding: utf-8 -*-
import math


class Vector2:
    """
    Класс для работы с 2D-векторами.
    Поддерживает базовые векторные операции.
    """
    def __init__(self, *args):
        """
        Конструктор может принимать:
        - Ничего: создается нулевой вектор (0, 0).
        - Другой Vector2: создается копия.
        - Два числа: создается вектор с координатами (x, y).
        """
        if not args:
            self.x = self.y = 0.0
        elif len(args) == 1:
            self.x, self.y = args[0].x, args[0].y
        else:
            self.x, self.y = args

    def __add__(self, other):
        """Сложение векторов."""
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        """Вычитание векторов."""
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, coef):
        """Умножение вектора на скаляр."""
        return Vector2(self.x * coef, self.y * coef)

    def length(self):
        """Возвращает длину (модуль) вектора."""
        return math.sqrt(self.x ** 2 + self.y ** 2)

    def normalized(self):
        """Возвращает нормализованный вектор (единичной длины)."""
        l = self.length()
        if l == 0:
            return Vector2(0.0, 0.0)
        return Vector2(self.x / l, self.y / l)

    def dot(self, other):
        """Возвращает скалярное произведение векторов."""
        return self.x * other.x + self.y * other.y
