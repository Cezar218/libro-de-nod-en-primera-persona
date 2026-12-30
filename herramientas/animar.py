#!/usr/bin/env python3
"""Animación vertical (1080 x 1920, 30 fps) de un capítulo, para Reels, TikTok y Shorts.

Uso: python3 herramientas/animar.py NN [--imagen RUTA] [--foco X,Y]
  NN       número de capítulo (01 a 36; 00 prólogo, 37 epílogo)
  --imagen la imagen del capítulo. Por defecto animacion/imagenes/NN.jpg y, si no
           existe, la lámina vectorial ilustraciones/NN.jpg
  --foco   punto hacia el que se acerca la cámara, en fracciones del ancho y el alto
Necesita animacion/voz/NN.mp3 (la voz) y animacion/voz/NN.json (las frases con sus tiempos).
Escribe animacion/salida/NN.mp4.

Secuencia: título del capítulo, imagen con movimiento lento de cámara y subtítulos
al ritmo de la voz, y cierre con el título del libro. Diseño de la saga: Cinzel en
versalitas espaciadas, cursiva EB Garamond, línea roja, fondo negro.
"""
import argparse
import json
import math
import random
import re
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "herramientas" / "fuentes"
W, H, FPS = 1080, 1920, 30
HUESO = (233, 223, 201)
SEPIA = (170, 156, 134)
ROJO = (196, 42, 37)
ENTRADA = 3.0     # segundos de título antes de que empiece la voz
CIERRE = 4.5      # segundos de cierre después de la voz
FOCOS = {"01": (0.38, 0.62)}  # hacia dónde se acerca la cámara en cada lámina
# en las imágenes de animacion/imagenes: foco de cámara y posición de la hoguera
# (fracciones del ancho y el alto), para las brasas y el parpadeo del fuego
PINTADAS = {"01": {"foco": (0.47, 0.52), "fuego": (0.635, 0.645)},
            "02": {"foco": (0.45, 0.58), "niebla": (0.27, 0.62)},
            "03": {"foco": (0.42, 0.55), "humo_sube": (0.605, 0.58), "humo_cae": (0.33, 0.67),
                   "petalos": True},
            "04": {"foco": (0.45, 0.36), "rojo": 29.36},
            "05": {"foco": (0.5, 0.56), "arena": (0.44, 0.80), "apagar": 0.6},
            # brillos: (x, y, radio en fracción del ancho, color, "late" o "fuego")
            "06": {"foco": (0.53, 0.55), "brillos": [
                (0.5456, 0.4967, 0.0048, (255, 40, 28), "late"),
                (0.5760, 0.4933, 0.0048, (255, 40, 28), "late"),
                (0.657, 0.376, 0.030, (255, 170, 80), "fuego")]},
            "07": {"foco": (0.52, 0.45), "abismo": 40.48, "brillos": [
                (0.6667, 0.3318, 0.0045, (255, 40, 28), "late"),
                (0.636, 0.335, 0.0030, (255, 40, 28), "late"),
                (0.557, 0.578, 0.055, (255, 176, 90), "fuego")]},
            "08": {"foco": (0.5, 0.45), "fuego": (0.5, 0.42), "destello": 40.16, "abismo": 40.9, "brillos": [
                (0.18, 0.17, 0.16, (255, 150, 60), "late"),
                (0.82, 0.17, 0.16, (255, 150, 60), "late"),
                (0.07, 0.62, 0.05, (255, 220, 160), "fuego")]},
            # el sexto valor, si está, es el segundo de voz en que se enciende el brillo
            "09": {"foco": (0.5, 0.45), "brillos": [
                (0.715, 0.52, 0.17, (190, 210, 255), "late"),
                (0.715, 0.145, 0.07, (255, 225, 160), "fuego", 35.1),
                (0.2421, 0.3772, 0.0065, (225, 235, 255), "titila", 25.60),
                (0.3161, 0.3423, 0.0065, (225, 235, 255), "titila", 26.20),
                (0.4749, 0.2909, 0.0065, (225, 235, 255), "titila", 26.80),
                (0.6376, 0.2701, 0.0065, (225, 235, 255), "titila", 27.40),
                (0.7063, 0.2448, 0.0065, (225, 235, 255), "titila", 28.00)]},
            "10": {"foco": (0.5, 0.52), "tinte": 40.72, "brillos": [
                (0.6270, 0.3385, 0.0045, (255, 40, 28), "late"),
                (0.5979, 0.3415, 0.0035, (255, 40, 28), "late"),
                (0.3968, 0.4167, 0.09, (255, 50, 50), "late"),
                (0.3439, 0.5655, 0.12, (255, 50, 50), "late"),
                (0.5159, 0.4315, 0.06, (255, 50, 50), "late"),
                (0.5185, 0.5878, 0.06, (255, 170, 80), "fuego"),
                (0.3968, 0.6548, 0.035, (255, 140, 70), "fuego", 53.92),
                (0.3968, 0.6548, 0.008, (255, 230, 170), "late", 53.92)]},
            "11": {"foco": (0.52, 0.5), "fuego": (0.694, 0.525), "niebla": (0.22, 0.36)},
            "12": {"foco": (0.5, 0.36), "apagar": 0.45, "brillos": [
                (0.2606, 0.3698, 0.035, (255, 165, 70), "fuego"),
                (0.7183, 0.3683, 0.035, (255, 165, 70), "fuego"),
                (0.5159, 0.4911, 0.035, (255, 165, 70), "fuego"),
                (0.2844, 0.5565, 0.035, (255, 165, 70), "fuego"),
                (0.5291, 0.6116, 0.035, (255, 165, 70), "fuego"),
                (0.6217, 0.6562, 0.035, (255, 165, 70), "fuego"),
                (0.7407, 0.5841, 0.035, (255, 165, 70), "fuego"),
                (0.1085, 0.5952, 0.035, (255, 165, 70), "fuego"),
                (0.9325, 0.5967, 0.035, (255, 165, 70), "fuego"),
                (0.4894, 0.7924, 0.035, (255, 165, 70), "fuego"),
                (0.0952, 0.4650, 0.035, (255, 165, 70), "fuego"),
                (0.8796, 0.4330, 0.035, (255, 165, 70), "fuego"),
                (0.3968, 0.2641, 0.007, (200, 215, 240), "titila"),
                (0.6878, 0.2961, 0.007, (200, 215, 240), "titila"),
                (0.8466, 0.3162, 0.007, (200, 215, 240), "titila"),
                (0.3307, 0.2530, 0.007, (200, 215, 240), "titila")]},
            "13": {"foco": (0.5, 0.5), "abismo": 70.4, "brillos": [
                (0.5138, 0.4850, 0.03, (255, 180, 90), "fuego"),
                (0.6613, 0.1510, 0.015, (255, 180, 90), "fuego")]},
            "14": {"foco": (0.5, 0.45), "abismo": 42.64, "brillos": [
                (0.5004, 0.1675, 0.20, (200, 215, 255), "late"),
                (0.5111, 0.6275, 0.03, (255, 180, 90), "fuego"),
                (0.5191, 0.7475, 0.03, (255, 180, 90), "fuego")]},
            "15": {"foco": (0.5, 0.5), "niebla": (0.40, 0.62), "tinte": 75.44, "abismo": 76.6, "brillos": [
                (0.4178, 0.1025, 0.09, (200, 215, 255), "late"),
                (0.7556, 0.2675, 0.03, (255, 170, 80), "fuego"),
                (0.5111, 0.5450, 0.025, (200, 40, 40), "late")]},
            "16": {"foco": (0.55, 0.5), "fuego": (0.4978, 0.70), "destello": 61.08, "tinte": 61.1, "abismo": 62.0,
                   "niebla": (0.25, 0.40), "brillos": [
                (0.4978, 0.7300, 0.12, (255, 160, 60), "fuego"),
                (0.6400, 0.5500, 0.035, (255, 240, 210), "late", 41.12)]},
            "17": {"foco": (0.5, 0.35), "lluvia": True, "abismo": 48.36,
                   "relampagos": [0.3, 11.0, 22.9, 34.7, 41.7]},
            "18": {"foco": (0.55, 0.5), "fuego": (0.487, 0.49), "tinte": 40.56, "abismo": 52.6, "brillos": [
                (0.0782, 0.4575, 0.035, (255, 160, 60), "fuego"),
                (0.1884, 0.4450, 0.03, (255, 160, 60), "fuego"),
                (0.2400, 0.4450, 0.028, (255, 160, 60), "fuego"),
                (0.4871, 0.4900, 0.04, (255, 160, 60), "fuego"),
                (0.8409, 0.4875, 0.03, (255, 160, 60), "fuego"),
                (0.8889, 0.5900, 0.06, (255, 160, 60), "fuego"),
                (0.1556, 0.2450, 0.045, (255, 120, 40), "late"),
                (0.3422, 0.2575, 0.045, (255, 120, 40), "late"),
                (0.8933, 0.2725, 0.045, (255, 120, 40), "late"),
                (0.8400, 0.1925, 0.045, (255, 120, 40), "late")]},
            "19": {"foco": (0.5, 0.55), "niebla": (0.30, 0.40), "abismo": 65.0, "brillos": [
                (0.6684, 0.1225, 0.13, (200, 215, 255), "late"),
                (0.3396, 0.6000, 0.035, (230, 220, 180), "late", 17.88),
                (0.5049, 0.4750, 0.06, (230, 220, 180), "late", 30.69),
                (0.6889, 0.4500, 0.05, (230, 220, 180), "late", 39.46)]},
            "20": {"foco": (0.5, 0.52), "abismo": 60.4, "brillos": [
                (0.1600, 0.6800, 0.025, (255, 175, 80), "fuego"),
                (0.2382, 0.5900, 0.025, (255, 175, 80), "fuego"),
                (0.3840, 0.5025, 0.025, (255, 175, 80), "fuego"),
                (0.5511, 0.6075, 0.025, (255, 175, 80), "fuego"),
                (0.6116, 0.5125, 0.025, (255, 175, 80), "fuego"),
                (0.7111, 0.6200, 0.025, (255, 175, 80), "fuego"),
                (0.8400, 0.6800, 0.025, (255, 175, 80), "fuego"),
                (0.7511, 0.5475, 0.025, (255, 175, 80), "fuego"),
                (0.4978, 0.2675, 0.06, (230, 215, 170), "late", 11.93),
                (0.2044, 0.5900, 0.07, (255, 205, 150), "late", 22.71),
                (0.3067, 0.5750, 0.07, (255, 205, 150), "late", 28.77),
                (0.4622, 0.5300, 0.07, (255, 205, 150), "late", 37.04),
                (0.6356, 0.5750, 0.07, (255, 205, 150), "late", 48.73),
                (0.8000, 0.5900, 0.07, (255, 205, 150), "late", 53.46)]},
            "21": {"foco": (0.5, 0.48), "abismo": 70.5, "brillos": [
                (0.1467, 0.6925, 0.022, (255, 175, 80), "fuego"),
                (0.2444, 0.5925, 0.022, (255, 175, 80), "fuego"),
                (0.3840, 0.5050, 0.022, (255, 175, 80), "fuego"),
                (0.6044, 0.5000, 0.022, (255, 175, 80), "fuego"),
                (0.7556, 0.5200, 0.022, (255, 175, 80), "fuego"),
                (0.8400, 0.6800, 0.022, (255, 175, 80), "fuego"),
                (0.4978, 0.5150, 0.16, (190, 210, 255), "late"),
                (0.4978, 0.4150, 0.02, (230, 235, 255), "late", 66.88),
                (0.4978, 0.2525, 0.05, (230, 215, 170), "late", 42.0)]},
            "22": {"foco": (0.62, 0.56), "petalos": True, "abismo": 115.92, "brillos": [
                (0.3822, 0.2625, 0.025, (255, 175, 80), "fuego"),
                (0.3627, 0.2825, 0.025, (255, 175, 80), "fuego"),
                (0.7182, 0.3430, 0.012, (255, 175, 80), "fuego"),
                (0.3040, 0.5400, 0.05, (200, 215, 255), "late", 6.60),
                (0.6827, 0.5160, 0.04, (255, 190, 210), "late", 110.96)]},
            "23": {"foco": (0.5, 0.55), "fuego": (0.5, 0.36), "abismo": 72.5, "brillos": [
                (0.1156, 0.2825, 0.06, (255, 140, 50), "fuego"),
                (0.3067, 0.3100, 0.045, (255, 140, 50), "fuego"),
                (0.7111, 0.3125, 0.04, (255, 140, 50), "fuego"),
                (0.8889, 0.2975, 0.05, (255, 140, 50), "fuego"),
                (0.4711, 0.3600, 0.05, (255, 170, 70), "fuego"),
                (0.5333, 0.3950, 0.03, (255, 170, 70), "fuego"),
                (0.7156, 0.4425, 0.03, (255, 170, 70), "fuego"),
                (0.6978, 0.5800, 0.06, (230, 215, 170), "late", 63.83),
                (0.1156, 0.6200, 0.04, (230, 225, 200), "late", 27.17)]},
            "24": {"foco": (0.5, 0.52), "abismo": 82.3, "brillos": [
                (0.4978, 0.5225, 0.1, (255, 70, 70), "late"),
                (0.4978, 0.5225, 0.05, (255, 150, 150), "late", 79.47),
                (0.3511, 0.6225, 0.06, (255, 80, 80), "late", 27.13),
                (0.6756, 0.6150, 0.06, (255, 80, 80), "late", 27.13),
                (0.1867, 0.7100, 0.05, (255, 80, 80), "late", 42.71),
                (0.7733, 0.7000, 0.05, (255, 80, 80), "late", 42.71),
                (0.1156, 0.7500, 0.04, (255, 170, 150), "late", 56.15),
                (0.8444, 0.8200, 0.04, (255, 170, 150), "late", 56.15),
                (0.3556, 0.2625, 0.02, (255, 180, 90), "fuego"),
                (0.6267, 0.2675, 0.02, (255, 180, 90), "fuego")]},
            "25": {"foco": (0.5, 0.5), "lluvia": True, "niebla": (0.33, 0.42), "relampagos": [73.6, 81.1], "abismo": 84.09, "brillos": [
                (0.6578, 0.1325, 0.09, (200, 215, 255), "late"),
                (0.1867, 0.3800, 0.015, (255, 230, 140), "fuego"),
                (0.8000, 0.3800, 0.015, (255, 230, 140), "fuego"),
                (0.2533, 0.7075, 0.015, (255, 220, 120), "titila", 38.05),
                (0.4578, 0.5300, 0.012, (255, 220, 120), "titila", 38.05),
                (0.6133, 0.5300, 0.012, (255, 220, 120), "titila", 38.05),
                (0.7911, 0.5200, 0.012, (255, 220, 120), "titila", 38.05),
                (0.4178, 0.3750, 0.01, (255, 220, 120), "titila", 45.52),
                (0.5689, 0.3800, 0.01, (255, 220, 120), "titila", 45.52),
                (0.7467, 0.3675, 0.01, (255, 220, 120), "titila", 45.52),
                (0.6533, 0.6050, 0.05, (255, 215, 120), "late", 19.79),
                (0.0889, 0.3450, 0.03, (255, 140, 50), "fuego"),
                (0.2667, 0.3500, 0.03, (255, 140, 50), "fuego"),
                (0.7111, 0.3450, 0.03, (255, 140, 50), "fuego")]},
            "26": {"foco": (0.55, 0.58), "niebla": (0.55, 0.68), "abismo": 86.0, "brillos": [
                (0.6222, 0.2400, 0.05, (255, 220, 170), "late", 38.39),
                (0.2667, 0.6450, 0.035, (200, 170, 130), "late", 31.46),
                (0.2933, 0.9050, 0.035, (255, 60, 60), "late", 69.78),
                (0.3767, 0.8263, 0.035, (255, 60, 60), "late", 69.78),
                (0.4600, 0.7475, 0.035, (255, 60, 60), "late", 69.78),
                (0.5433, 0.6687, 0.035, (255, 60, 60), "late", 69.78),
                (0.6267, 0.5900, 0.035, (255, 60, 60), "late", 69.78),
                (0.5822, 0.5685, 0.006, (255, 220, 90), "titila", 83.59),
                (0.5929, 0.5685, 0.006, (255, 220, 90), "titila", 83.59),
                (0.6578, 0.5700, 0.006, (255, 220, 90), "titila", 83.59)]},
            "27": {"foco": (0.5, 0.55), "niebla": (0.33, 0.40), "abismo": 82.06, "brillos": [
                (0.3511, 0.1175, 0.06, (200, 215, 255), "late"),
                (0.1822, 0.4400, 0.012, (255, 200, 110), "fuego"),
                (0.2222, 0.4500, 0.012, (255, 200, 110), "fuego"),
                (0.2667, 0.4450, 0.012, (255, 200, 110), "fuego"),
                (0.3067, 0.4400, 0.012, (255, 200, 110), "fuego"),
                (0.3422, 0.5025, 0.012, (255, 200, 110), "fuego"),
                (0.3911, 0.4875, 0.012, (255, 200, 110), "fuego"),
                (0.4533, 0.4300, 0.012, (255, 200, 110), "fuego"),
                (0.5333, 0.4100, 0.012, (255, 200, 110), "fuego"),
                (0.6222, 0.4000, 0.012, (255, 200, 110), "fuego"),
                (0.6756, 0.3900, 0.012, (255, 200, 110), "fuego"),
                (0.4978, 0.3800, 0.012, (255, 200, 110), "fuego"),
                (0.4178, 0.4100, 0.012, (255, 200, 110), "fuego"),
                (0.0800, 0.3450, 0.018, (255, 150, 60), "fuego"),
                (0.1778, 0.3500, 0.018, (255, 150, 60), "fuego"),
                (0.8800, 0.3500, 0.018, (255, 150, 60), "fuego"),
                (0.9333, 0.3450, 0.018, (255, 150, 60), "fuego"),
                (0.4978, 0.5900, 0.18, (255, 215, 140), "late", 63.97),
                (0.6667, 0.6250, 0.1, (255, 225, 160), "late", 13.39),
                (0.5022, 0.5300, 0.05, (255, 240, 210), "late", 71.42)]},
            "28": {"foco": (0.45, 0.58), "abismo": 82.0, "brillos": [
                (0.1600, 0.3400, 0.014, (255, 190, 100), "fuego"),
                (0.0311, 0.5175, 0.014, (255, 190, 100), "fuego"),
                (0.0756, 0.5200, 0.014, (255, 190, 100), "fuego"),
                (0.4489, 0.4675, 0.014, (255, 190, 100), "fuego"),
                (0.4222, 0.4925, 0.014, (255, 190, 100), "fuego"),
                (0.5333, 0.3500, 0.014, (255, 190, 100), "fuego"),
                (0.5573, 0.4775, 0.014, (255, 190, 100), "fuego"),
                (0.7067, 0.3925, 0.014, (255, 190, 100), "fuego"),
                (0.8178, 0.3950, 0.014, (255, 190, 100), "fuego"),
                (0.7093, 0.4650, 0.014, (255, 190, 100), "fuego"),
                (0.8756, 0.5700, 0.014, (255, 190, 100), "fuego"),
                (0.3956, 0.5775, 0.07, (255, 220, 150), "late", 38.96),
                (0.2933, 0.2800, 0.09, (220, 190, 170), "late", 53.54)]},
            "29": {"foco": (0.55, 0.55), "fuego": (0.6578, 0.62), "abismo": 82.18, "brillos": [
                (0.6578, 0.5900, 0.1, (255, 140, 50), "fuego"),
                (0.8711, 0.6050, 0.06, (255, 140, 50), "fuego"),
                (0.1200, 0.3050, 0.05, (255, 140, 50), "fuego"),
                (0.8933, 0.3800, 0.04, (255, 140, 50), "fuego"),
                (0.5467, 0.5550, 0.03, (255, 150, 60), "fuego"),
                (0.2133, 0.7000, 0.035, (255, 210, 130), "late", 43.16)]},
            "30": {"foco": (0.5, 0.5), "abismo": 77.79, "brillos": [
                (0.4667, 0.5400, 0.045, (255, 200, 120), "fuego"),
                (0.2489, 0.1750, 0.06, (200, 215, 255), "late"),
                (0.7840, 0.3870, 0.004, (200, 40, 40), "titila", 34.4),
                (0.8000, 0.3870, 0.004, (200, 40, 40), "titila", 34.4),
                (0.3556, 0.3525, 0.05, (200, 210, 240), "late", 54.91)]},
            "31": {"foco": (0.55, 0.5), "abismo": 91.09, "brillos": [
                (0.3271, 0.1225, 0.07, (220, 230, 255), "late"),
                (0.3556, 0.2500, 0.05, (200, 215, 255), "late"),
                (0.8622, 0.4725, 0.012, (255, 170, 70), "fuego"),
                (0.9067, 0.5550, 0.012, (255, 170, 70), "fuego"),
                (0.7360, 0.5925, 0.012, (255, 170, 70), "fuego"),
                (0.1156, 0.3300, 0.012, (255, 190, 100), "fuego"),
                (0.8222, 0.3400, 0.012, (255, 190, 100), "fuego"),
                (0.9822, 0.3200, 0.01, (255, 190, 100), "fuego"),
                (0.8444, 0.6600, 0.03, (230, 235, 255), "late", 34.18),
                (0.8444, 0.5575, 0.025, (230, 235, 255), "late", 34.18),
                (0.6996, 0.4740, 0.02, (230, 235, 255), "late", 34.18)]},
            "32": {"foco": (0.55, 0.55), "abismo": 91.99, "brillos": [
                (0.6773, 0.1500, 0.04, (255, 225, 140), "late"),
                (0.0871, 0.3400, 0.018, (255, 210, 130), "fuego"),
                (0.1956, 0.3325, 0.018, (255, 210, 130), "fuego"),
                (0.1271, 0.3560, 0.018, (255, 210, 130), "fuego"),
                (0.3716, 0.3560, 0.018, (255, 210, 130), "fuego"),
                (0.4933, 0.3725, 0.018, (255, 210, 130), "fuego"),
                (0.7333, 0.3750, 0.018, (255, 210, 130), "fuego"),
                (0.9689, 0.3775, 0.018, (255, 210, 130), "fuego"),
                (0.2933, 0.3610, 0.02, (255, 210, 140), "late", 33.85)]},
            "33": {"foco": (0.5, 0.45), "destello": 54.9, "abismo": 88.49, "brillos": [
                (0.2178, 0.1325, 0.04, (220, 225, 240), "late"),
                (0.3511, 0.5350, 0.035, (255, 200, 110), "late", 23.75),
                (0.2578, 0.4900, 0.035, (255, 200, 110), "late", 23.75),
                (0.2044, 0.6450, 0.035, (255, 200, 110), "late", 23.75),
                (0.5156, 0.5750, 0.035, (255, 200, 110), "late", 23.75),
                (0.4444, 0.5000, 0.035, (255, 200, 110), "late", 23.75),
                (0.5689, 0.5300, 0.035, (255, 200, 110), "late", 23.75),
                (0.6667, 0.4800, 0.035, (255, 200, 110), "late", 23.75),
                (0.9156, 0.7300, 0.035, (255, 200, 110), "late", 23.75),
                (0.5244, 0.2000, 0.03, (255, 220, 150), "late", 69.32)]},
            "34": {"foco": (0.5, 0.5), "fuego": (0.5111, 0.35), "abismo": 97.95, "brillos": [
                (0.5111, 0.3575, 0.05, (255, 160, 60), "fuego", 47.74),
                (0.3644, 0.3850, 0.03, (255, 200, 120), "fuego"),
                (0.7822, 0.8325, 0.02, (230, 40, 30), "late", 83.20)]},
            "35": {"foco": (0.5, 0.5), "fuego": (0.5778, 0.71), "abismo": 130.08, "brillos": [
                (0.5956, 0.2125, 0.02, (220, 220, 255), "late", 27.74),
                (0.2044, 0.1290, 0.02, (220, 220, 255), "late", 27.74),
                (0.3111, 0.1810, 0.02, (220, 220, 255), "late", 27.74),
                (0.1067, 0.1825, 0.02, (220, 220, 255), "late", 27.74),
                (0.4267, 0.3290, 0.02, (220, 220, 255), "late", 27.74),
                (0.1689, 0.3890, 0.02, (220, 220, 255), "late", 27.74),
                (0.8133, 0.1740, 0.02, (220, 220, 255), "late", 27.74),
                (0.8444, 0.2835, 0.02, (220, 220, 255), "late", 27.74),
                (0.8356, 0.3900, 0.02, (220, 220, 255), "late", 27.74),
                (0.5911, 0.2710, 0.02, (220, 220, 255), "late", 27.74),
                (0.6622, 0.1000, 0.02, (220, 220, 255), "late", 27.74),
                (0.5778, 0.7200, 0.06, (255, 160, 60), "fuego"),
                (0.4444, 0.5600, 0.08, (255, 220, 170), "late", 79.76)]},
            "36": {"foco": (0.55, 0.5), "lluvia": 88.23, "abismo": 91.6, "brillos": [
                (0.0533, 0.2800, 0.12, (255, 235, 190), "late", 57.73),
                (0.7689, 0.4075, 0.03, (255, 240, 200), "late", 71.0)]},
            "37": {"foco": (0.42, 0.5), "lluvia": True, "lluvia_zona": (0.5378, 0.0925, 0.9289, 0.5025), "relampagos": [60.6], "abismo": 91.3, "brillos": [
                (0.5022, 0.5310, 0.07, (255, 200, 130), "fuego"),
                (0.4444, 0.6725, 0.08, (255, 225, 170), "late", 0.5),
                (0.4800, 0.6180, 0.02, (200, 220, 255), "late", 74.34)]},
            "00": {"foco": (0.5, 0.5), "fuego": (0.5111, 0.35), "abismo": 77.56, "brillos": [
                (0.5111, 0.3575, 0.05, (255, 160, 60), "fuego", 36.39),
                (0.3644, 0.3850, 0.03, (255, 200, 120), "fuego"),
                (0.7822, 0.8325, 0.02, (230, 40, 30), "late", 59.97)]}}


class Brillos:
    """Puntos de luz que laten despacio (ojos) o parpadean como un fuego (una puerta lejana)."""

    def __init__(self, lista, BW, BH):
        self.lista = [(b[0] * BW, b[1] * BH, b[2] * BW, b[3], b[4], b[5] + ENTRADA if len(b) > 5 else None)
                      for b in lista]

    def dibujar(self, cuadro, t, x0, y0, esc):
        for i, (x, y, r, color, modo, desde) in enumerate(self.lista):
            if desde is not None and t < desde:
                continue
            if modo == "titila":
                a = 0.55 + 0.25 * math.sin(t * 3.7 + i * 2.1) + 0.15 * math.sin(t * 11.3 + i)
            elif modo == "late":
                a = 0.25 + 0.35 * (0.5 + 0.5 * math.sin(t * 1.6))
            else:
                a = 0.35 + 0.12 * math.sin(t * 8.3 + i) + 0.1 * math.sin(t * 19.1 + 2 * i) + 0.08 * math.sin(t * 3.1)
            if desde is not None:
                a *= min(1, (t - desde) / 0.8)
            d = disco(r * esc, color).copy()
            d.putalpha(d.getchannel("A").point(lambda v: int(v * a)))
            sx, sy = (x - x0) * esc, (y - y0) * esc
            cuadro.alpha_composite(d, (int(sx - d.width / 2), int(sy - d.height / 2)))



_discos = {}


def disco(r, color):
    """Mancha difusa redonda (en caché por tamaño y color)."""
    r = max(2, int(r) // 3 * 3)
    clave = (r, color)
    if clave not in _discos:
        g = Image.new("L", (r * 4, r * 4), 0)
        ImageDraw.Draw(g).ellipse((r, r, r * 3, r * 3), fill=255)
        im = Image.new("RGBA", g.size, color + (0,))
        im.putalpha(g.filter(ImageFilter.GaussianBlur(r * 0.7)))
        _discos[clave] = im
    return _discos[clave]


class Humo:
    """Humo en coordenadas de la imagen: 'sube' en columna recta o 'cae' y se arrastra por el suelo."""

    def __init__(self, x, y, ancho, modo, fuerza=1.0, n=46, semilla=11):
        import random
        r = random.Random(semilla)
        self.x, self.y, self.a, self.modo, self.fuerza = x, y, ancho, modo, fuerza
        self.color = (246, 244, 236) if modo == "sube" else (150, 150, 146)
        self.p = [(r.uniform(0, 30), r.uniform(4.5, 7.5), r.uniform(-1, 1), r.uniform(0, 6.28))
                  for _ in range(n)]

    def dibujar(self, cuadro, t, x0, y0, esc):
        import math
        for nace, vida, lado, fase in self.p:
            edad = (t - nace) % vida
            u = edad / vida
            if self.modo == "sube":
                px = self.x + math.sin(fase + t * 1.3 + u * 5) * self.a * 0.012 * (0.4 + u)
                py = self.y - u * self.a * 0.85
                rad = self.a * (0.012 + 0.03 * u)
                alfa = 0.30 * math.sin(math.pi * u) ** 0.8
            else:
                caer = min(1, u * 3)
                px = self.x - u * self.a * (0.18 + 0.08 * lado) + math.sin(fase + t) * self.a * 0.01
                py = self.y + caer * self.a * 0.11 + u * self.a * 0.04 * lado
                rad = self.a * (0.02 + 0.05 * u)
                alfa = 0.32 * math.sin(math.pi * u) ** 0.7
            alfa *= self.fuerza
            d = disco(rad * esc, self.color)
            if alfa < 0.01:
                continue
            d = d.copy()
            d.putalpha(d.getchannel("A").point(lambda v: int(v * alfa)))
            sx, sy = (px - x0) * esc, (py - y0) * esc
            cuadro.alpha_composite(d, (int(sx - d.width / 2), int(sy - d.height / 2)))


class Lluvia:
    """Trazos finos de lluvia oblicua que caen sobre toda la imagen."""

    def __init__(self, n=420):
        rnd = random.Random(17)
        self.gotas = [(rnd.random(), rnd.random(), rnd.uniform(0.9, 1.4), rnd.uniform(30, 60), rnd.randint(40, 95))
                      for _ in range(n)]

    def dibujar(self, cuadro, t, desde=None, zona=None):
        k = 1.0 if desde is None else min(1.0, max(0.0, (t - desde) / 2.0))
        if k <= 0:
            return
        capa = Image.new("RGBA", cuadro.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for x0, y0, v, largo, a in self.gotas:
            a = int(a * k)
            y = ((y0 + t * v) % 1.0) * (H + 200) - 100
            x = (x0 * (W + 300) - 150 + (y + 100) * 0.18) % (W + 300) - 150
            d.line([(x, y), (x - largo * 0.18, y - largo)], fill=(205, 215, 230, a), width=2)
        if zona:  # sólo dentro de un rectángulo en pantalla (p. ej. una ventana)
            m = Image.new("L", cuadro.size, 0)
            ImageDraw.Draw(m).rectangle([int(v) for v in zona], fill=255)
            capa.putalpha(Image.composite(capa.getchannel("A"), m, m))
        cuadro.alpha_composite(capa)


class Petalos:
    """Pétalos de almendro que caen en diagonal, en pantalla."""

    def __init__(self, n=34, semilla=5):
        import random
        r = random.Random(semilla)
        self.p = [(r.uniform(0, W), r.uniform(0, H), r.uniform(40, 90), r.uniform(5, 10),
                   r.uniform(0, 6.28), r.choice([(250, 222, 230), (255, 238, 242), (240, 200, 214)]))
                  for _ in range(n)]

    def dibujar(self, cuadro, t):
        import math
        capa = Image.new("RGBA", cuadro.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for x, y, vel, tam, fase, color in self.p:
            py = (y + t * vel) % (H + 60) - 30
            px = (x - t * vel * 0.45 + math.sin(fase + t * 1.7) * 30) % (W + 60) - 30
            giro = abs(math.sin(fase + t * 2.3))
            d.ellipse((px - tam, py - tam * (0.3 + 0.5 * giro), px + tam, py + tam * (0.3 + 0.5 * giro)),
                      fill=color + (200,))
        cuadro.alpha_composite(capa.filter(ImageFilter.GaussianBlur(1)))


class Niebla:
    """Bancos de niebla que se desplazan despacio, en una franja de la pantalla (fracciones del alto)."""

    def __init__(self, y0, y1, semilla=3, color=(236, 226, 214), vel=1.0):
        import random
        r = random.Random(semilla)
        self.y0, alto = int(y0 * H), int((y1 - y0) * H)
        ancho = W * 3
        g = Image.new("L", (ancho, alto), 0)
        d = ImageDraw.Draw(g)
        for _ in range(140):
            cx, cy = r.uniform(0, ancho), r.gauss(alto * 0.55, alto * 0.18)
            rx, ry = r.uniform(120, 420), r.uniform(30, 90)
            v = r.randint(40, 120)
            for dx in (-ancho, 0, ancho):  # que se repita sin corte al desplazarse
                d.ellipse((cx + dx - rx, cy - ry, cx + dx + rx, cy + ry), fill=v)
        g = g.filter(ImageFilter.GaussianBlur(45))
        # desvanecer arriba y abajo de la franja
        borde = Image.linear_gradient("L").resize((1, alto))
        borde = borde.point(lambda v: int(255 * (1 - abs(v / 127.5 - 1)) ** 0.7)).resize((ancho, alto))
        from PIL import ImageChops
        self.mascara = ImageChops.multiply(g, borde)
        self.color, self.ancho, self.vel = color, ancho, vel

    def dibujar(self, cuadro, t, fuerza=0.55):
        for vel, desf, a in ((22, 0, fuerza), (38, 1100, fuerza * 0.6)):
            x = int(t * vel * self.vel + desf) % (self.ancho - W)
            m = self.mascara.crop((x, 0, x + W, self.mascara.height)).point(lambda v: int(v * a))
            capa = Image.new("RGBA", m.size, self.color + (0,))
            capa.putalpha(m)
            cuadro.alpha_composite(capa, (0, self.y0))


class Brasas:
    """Chispas que suben de una hoguera y luz que parpadea, en coordenadas de la imagen."""

    def __init__(self, x, y, ancho, n=90, semilla=7):
        import random
        r = random.Random(semilla)
        self.x, self.y, self.ancho = x, y, ancho
        self.p = [(r.uniform(0, 40), r.uniform(1.8, 3.8), r.uniform(-0.5, 0.5) * ancho * 0.05,
                   r.uniform(0.09, 0.2) * ancho, r.uniform(0, 6.28), r.uniform(1.5, 3.2),
                   r.choice([(255, 196, 92), (255, 150, 60), (255, 222, 150)])) for _ in range(n)]
        g = Image.new("L", (400, 400), 0)
        d = ImageDraw.Draw(g)
        for k in range(200, 0, -4):
            d.ellipse((200 - k, 200 - k, 200 + k, 200 + k), fill=int(255 * (1 - k / 200) ** 1.8))
        self.halo = g

    def dibujar(self, cuadro, t, x0, y0, esc):
        import math
        # luz del fuego que parpadea
        f = 0.5 + 0.25 * math.sin(t * 9.1) + 0.15 * math.sin(t * 23.7 + 1) + 0.1 * math.sin(t * 4.3)
        lado = int(self.ancho * 0.55 * esc)
        halo = self.halo.resize((lado, lado)).point(lambda v: int(v * (0.10 + 0.16 * f)))
        luz = Image.new("RGBA", (lado, lado), (255, 150, 60, 0))
        luz.putalpha(halo)
        cx, cy = (self.x - x0) * esc, (self.y - y0) * esc
        cuadro.alpha_composite(luz, (int(cx - lado / 2), int(cy - lado / 2)))
        capa = Image.new("RGBA", cuadro.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for nace, vida, deriva, sube, fase, tam, color in self.p:
            edad = (t - nace) % (vida + 1.2)
            if edad > vida:
                continue
            u = edad / vida
            px = self.x + deriva * u * 6 + math.sin(fase + edad * 2.4) * self.ancho * 0.012
            py = self.y - sube * u * 2.2
            sx, sy = (px - x0) * esc, (py - y0) * esc
            a = int(255 * (1 - u) ** 1.4 * min(1, edad * 4))
            rr = tam * esc ** 0.5 * (1 - 0.5 * u)
            d.ellipse((sx - rr * 2.2, sy - rr * 2.2, sx + rr * 2.2, sy + rr * 2.2), fill=color + (a // 5,))
            d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=color + (a,))
        cuadro.alpha_composite(capa)


def fuente(nombre, tam):
    return ImageFont.truetype(str(FUENTES / nombre), tam)


CINZEL = "Cinzel-normal-400.ttf"
CINZEL_B = "Cinzel-normal-600.ttf"
GARAMOND = "EBGaramond-normal-400.ttf"
GARAMOND_I = "EBGaramond-italic-400.ttf"


def espaciado(draw, xy_centro, texto, f, color, sep):
    """Texto centrado con letras espaciadas (como en la imagen de la saga)."""
    anchos = [draw.textlength(c, font=f) for c in texto]
    total = sum(anchos) + sep * (len(texto) - 1)
    x = xy_centro[0] - total / 2
    for c, a in zip(texto, anchos):
        draw.text((x, xy_centro[1]), c, font=f, fill=color, anchor="ls")
        x += a + sep


def capa():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def con_sombra(lienzo, radio=10, fuerza=230):
    """Añade debajo una sombra difusa negra para que el texto se lea sobre la imagen."""
    a = lienzo.getchannel("A").filter(ImageFilter.GaussianBlur(radio))
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sombra.putalpha(a.point(lambda v: min(255, v * fuerza // 100)))
    return Image.alpha_composite(sombra, lienzo)


def titulo_capitulo(num, titulo):
    c = capa()
    d = ImageDraw.Draw(c)
    espaciado(d, (W / 2, 760), "EL PRIMER HIJO DE LA NOCHE", fuente(CINZEL, 34), SEPIA, 7)
    rotulo = "PRÓLOGO" if num == "00" else "EPÍLOGO" if num == "37" else f"CAPÍTULO {int(num)}"
    espaciado(d, (W / 2, 880), rotulo, fuente(CINZEL, 40), HUESO, 12)
    f = fuente(CINZEL_B, 78)
    lineas = textwrap.wrap(titulo.upper(), 18)
    y = 1010
    for linea in lineas:
        d.text((W / 2, y), linea, font=f, fill=HUESO, anchor="ms")
        y += 96
    d.rectangle((W / 2 - 110, y - 40, W / 2 + 110, y - 37), fill=ROJO)
    return con_sombra(c, 14)


LILA = (212, 184, 238)  # las frases de Lilith, en el lila de la saga


def subtitulo(texto, voz="N"):
    c = capa()
    d = ImageDraw.Draw(c)
    f = fuente(GARAMOND, 54)
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        prueba = (actual + " " + p).strip()
        if d.textlength(prueba, font=f) > 900 and actual:
            lineas.append(actual)
            actual = p
        else:
            actual = prueba
    lineas.append(actual)
    alto = 70
    y = 1660 - alto * (len(lineas) - 1)
    for linea in lineas:
        d.text((W / 2, y), linea, font=f, fill=LILA if voz == "M" else HUESO, anchor="ms")
        y += alto
    return con_sombra(c, 9, 300)


def cabecera(num):
    c = capa()
    d = ImageDraw.Draw(c)
    rotulo = "PRÓLOGO" if num == "00" else "EPÍLOGO" if num == "37" else f"CAPÍTULO {int(num)}"
    espaciado(d, (W / 2, 140), rotulo, fuente(CINZEL, 30), HUESO, 9)
    return con_sombra(c, 8, 250)


def cierre():
    c = capa()
    d = ImageDraw.Draw(c)
    f = fuente(CINZEL_B, 88)
    d.text((W / 2, 800), "EL PRIMER HIJO", font=fuente(CINZEL, 58), fill=(207, 196, 171), anchor="ms")
    d.text((W / 2, 910), "DE LA NOCHE", font=f, fill=HUESO, anchor="ms")
    d.rectangle((W / 2 - 110, 965, W / 2 + 110, 968), fill=ROJO)
    d.text((W / 2, 1050), "Memorias del primer padre", font=fuente(GARAMOND_I, 52), fill=(216, 205, 181), anchor="ms")
    espaciado(d, (W / 2, 1210), "CESAR VELANDIA", fuente(CINZEL, 40), HUESO, 12)
    d.text((W / 2, 1420), "Tapa blanda y Kindle", font=fuente(GARAMOND_I, 44), fill=SEPIA, anchor="ms")
    espaciado(d, (W / 2, 1490), "YA DISPONIBLE EN AMAZON", fuente(CINZEL, 32), HUESO, 6)
    return con_sombra(c, 12)


def degradado_inferior():
    """Oscurece el tercio inferior para los subtítulos, como el panel negro de la saga."""
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        t = max(0.0, (y - H * 0.62) / (H * 0.38))
        arriba = max(0.0, 1 - y / (H * 0.14))  # un poco de sombra arriba para el rótulo
        g.putpixel((0, y), max(int(235 * min(1.0, t) ** 1.3), int(150 * arriba ** 1.5)))
    negro = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    negro.putalpha(g.resize((W, H)))
    return negro


def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def opacidad(t, ini, fin, entra=0.35, sale=0.35):
    if t < ini or t > fin + sale:
        return 0.0
    return min(suave((t - ini) / entra), 1.0 - suave((t - fin) / sale))


def mezclar(base, lienzo, alfa):
    if alfa <= 0.003:
        return base
    if alfa < 0.997:
        lienzo = lienzo.copy()
        lienzo.putalpha(lienzo.getchannel("A").point(lambda v: int(v * alfa)))
    return Image.alpha_composite(base, lienzo)


def preparar_imagen(ruta):
    im = Image.open(ruta).convert("RGB")
    if ruta.parent.name == "ilustraciones":  # quitar el marco de la lámina vectorial
        m = round(im.width * 0.075)
        im = im.crop((m, m, im.width - m, im.height - m))
    # ventana 9:16 más grande que cabe en la imagen
    if im.width / im.height > W / H:
        w = round(im.height * W / H)
        x = (im.width - w) // 2
        im = im.crop((x, 0, x + w, im.height))
    else:
        h = round(im.width * H / W)
        y = (im.height - h) // 2
        im = im.crop((0, y, im.width, y + h))
    grande = im.resize((round(W * 1.25), round(H * 1.25)), Image.LANCZOS)
    if im.width < grande.width:  # imagen pequeña: recuperar algo de nitidez al ampliar
        grande = grande.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    return grande


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("num")
    ap.add_argument("--imagen")
    ap.add_argument("--foco")
    a = ap.parse_args()
    num = f"{int(a.num):02d}"
    ruta = Path(a.imagen) if a.imagen else RAIZ / "animacion" / "imagenes" / f"{num}.jpg"
    if not ruta.exists():
        ruta = RAIZ / "ilustraciones" / f"{num}.jpg"
    pintada = ruta.parent.name != "ilustraciones" and PINTADAS.get(num, {})
    foco = tuple(map(float, a.foco.split(","))) if a.foco else \
        (pintada or {}).get("foco") or FOCOS.get(num, (0.5, 0.5))
    voz = RAIZ / "animacion" / "voz" / f"{num}.mp3"
    datos = json.loads((RAIZ / "animacion" / "voz" / f"{num}.json").read_text(encoding="utf-8"))
    titulo = "Antes de despertar" if num == "00" else "Nota de quien escribió" if num == "37" else None
    if titulo is None:
        cap = next(p for p in sorted((RAIZ / "capitulos").glob(f"{num}-*.md")))
        titulo = re.search(r"^## \d+\. (.+)$", cap.read_text(encoding="utf-8"), re.M).group(1)
    dur_voz = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", str(voz)], capture_output=True, text=True).stdout)
    total = ENTRADA + dur_voz + CIERRE

    fondo = preparar_imagen(ruta)
    BW, BH = fondo.size
    brasas = None
    niebla = Niebla(*pintada["niebla"]) if pintada and "niebla" in pintada else None
    if pintada and "arena" in pintada:  # arena que el viento arrastra a ras de suelo
        niebla = Niebla(*pintada["arena"], semilla=9, color=(178, 170, 156), vel=4.5)
    apagar = pintada.get("apagar") if pintada else None
    brillos = Brillos(pintada["brillos"], BW, BH) if pintada and "brillos" in pintada else None
    humos = [Humo(pintada[k][0] * BW, pintada[k][1] * BH, BW, k[5:], *pintada[k][2:])
             for k in ("humo_sube", "humo_cae") if pintada and k in pintada]
    rojo = pintada.get("rojo") if pintada else None
    tinte = Image.new("RGBA", (W, H), (150, 14, 10, 255))
    petalos = Petalos() if pintada and pintada.get("petalos") else None
    lluvia = Lluvia() if pintada and pintada.get("lluvia") else None
    if pintada and "fuego" in pintada:
        fx, fy = pintada["fuego"]
        brasas = Brasas(fx * BW, fy * BH, BW)
    capas = {"titulo": titulo_capitulo(num, titulo), "cabecera": cabecera(num), "cierre": cierre()}
    subs = [(ENTRADA + fr[0], ENTRADA + fr[1], subtitulo(*fr[2:])) for fr in datos["frases"]]
    sombra = degradado_inferior()
    velo = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    sangre = Image.new("RGBA", (W, H), (150, 10, 12, 255))
    fogonazo = Image.new("RGBA", (W, H), (255, 190, 110, 255))
    relampago = Image.new("RGBA", (W, H), (225, 230, 255, 255))

    salida = RAIZ / "animacion" / "salida"
    salida.mkdir(parents=True, exist_ok=True)
    mp4 = salida / f"{num}.mp4"
    voz_ini = int(ENTRADA * 1000)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(voz),
           "-f", "lavfi", "-t", f"{total:.2f}", "-i", "anoisesrc=color=brown:amplitude=0.6:seed=5",
           "-filter_complex",
           f"[1:a]adelay={voz_ini}|{voz_ini},apad,atrim=0:{total:.2f}[v];"
           f"[2:a]lowpass=f=260,volume=0.10,afade=t=in:d=2,afade=t=out:st={total - 2.5:.2f}:d=2.5[f];"
           "[v][f]amix=inputs=2:duration=first:normalize=0,aresample=44100[a]",
           "-map", "0:v", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(mp4)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    n = int(total * FPS)
    for k in range(n):
        t = k / FPS
        p = suave(t / total)
        z = 1.0 + 0.22 * p                     # acercamiento lento
        vw, vh = BW / z, BH / z
        cx = BW / 2 + (foco[0] - 0.5) * BW * 0.5 * p
        cy = BH / 2 + (foco[1] - 0.5) * BH * 0.5 * p
        cx = min(max(cx, vw / 2), BW - vw / 2)
        cy = min(max(cy, vh / 2), BH - vh / 2)
        cuadro = fondo.resize((W, H), Image.BILINEAR,
                              box=(cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)).convert("RGBA")
        if niebla:
            niebla.dibujar(cuadro, t)
        for h in humos:
            h.dibujar(cuadro, t, cx - vw / 2, cy - vh / 2, W / vw)
        if petalos:
            petalos.dibujar(cuadro, t)
        if lluvia:
            ll = pintada.get("lluvia")
            zona = None
            if "lluvia_zona" in pintada:
                zx0, zy0, zx1, zy1 = pintada["lluvia_zona"]
                ox, oy, e = cx - vw / 2, cy - vh / 2, W / vw
                zona = ((zx0 * BW - ox) * e, (zy0 * BH - oy) * e, (zx1 * BW - ox) * e, (zy1 * BH - oy) * e)
            lluvia.dibujar(cuadro, t, None if ll is True else ENTRADA + ll, zona)
        if brillos:
            brillos.dibujar(cuadro, t, cx - vw / 2, cy - vh / 2, W / vw)
        if brasas:
            brasas.dibujar(cuadro, t, cx - vw / 2, cy - vh / 2, W / vw)
        if apagar:  # la luz se va acabando mientras habla
            cuadro = mezclar(cuadro, velo, apagar * suave((t - ENTRADA) / dur_voz) ** 1.3)
        destello = pintada.get("destello") if pintada else None
        if destello is not None:  # un fogonazo de fuego en la maldición
            d = t - ENTRADA - destello
            if -0.1 < d < 1.6:
                cuadro = mezclar(cuadro, fogonazo, 0.55 * max(0, min(1, (d + 0.1) / 0.15)) * math.exp(-max(0, d) * 2.6))
        for r in (pintada.get("relampagos", []) if pintada else []):
            d = t - ENTRADA - r  # relámpago: dos fogonazos blancos seguidos
            if -0.05 < d < 1.2:
                a = 0.42 * math.exp(-max(0, d) * 7) + 0.3 * math.exp(-max(0, d - 0.22) * 6) * (d > 0.22)
                cuadro = mezclar(cuadro, relampago, a)
        tinte = pintada.get("tinte") if pintada else None
        if tinte is not None:  # la imagen se tiñe de rojo, como si algo se apretara
            d = t - ENTRADA - tinte
            if -0.1 < d < 4:
                cuadro = mezclar(cuadro, sangre, 0.32 * max(0, min(1, (d + 0.1) / 0.4)) * math.exp(-max(0, d) * 0.9))
        abismo = pintada.get("abismo") if pintada else None
        if abismo is not None:  # al caer al abismo, todo se hunde en negro
            cuadro = mezclar(cuadro, velo, 0.95 * suave((t - ENTRADA - abismo) / 1.8))
        if rojo is not None:
            # el cielo enrojece mientras habla y, en el momento indicado, un pulso rojo que oscurece
            golpe = ENTRADA + rojo
            pulso = 0.0 if t < golpe else math.exp(-(t - golpe) * 1.6) * 0.30
            cuadro = mezclar(cuadro, tinte, 0.20 * suave((t - ENTRADA) / dur_voz) + pulso)
            cuadro = mezclar(cuadro, velo, 0.35 * suave((t - golpe) / 1.5))
        cuadro = Image.alpha_composite(cuadro, sombra)
        # oscuro al principio (bajo el título) y al final (bajo el cierre)
        oscuro = max(0.55 * (1 - suave((t - 1.8) / 1.6)),
                     0.82 * suave((t - (ENTRADA + dur_voz + 0.4)) / 1.0))
        cuadro = mezclar(cuadro, velo, oscuro)
        cuadro = mezclar(cuadro, capas["titulo"], opacidad(t, 0.4, ENTRADA - 0.6, 0.8, 0.6))
        cuadro = mezclar(cuadro, capas["cabecera"], opacidad(t, ENTRADA, ENTRADA + dur_voz, 0.8, 0.6) * 0.85)
        for k, (ini, fin, lienzo) in enumerate(subs):
            # que un subtítulo termine de irse antes de que entre el siguiente
            sig = subs[k + 1][0] if k + 1 < len(subs) else fin + 10
            hasta = max(ini, min(fin + 0.25, sig - 0.55))
            cuadro = mezclar(cuadro, lienzo, opacidad(t, ini - 0.15, hasta, 0.2, 0.25))
        cuadro = mezclar(cuadro, capas["cierre"], opacidad(t, ENTRADA + dur_voz + 0.9, total, 0.9, 0.1))
        cuadro = mezclar(cuadro, velo, suave((t - (total - 0.6)) / 0.6))   # fundido final a negro
        ff.stdin.write(cuadro.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print(f"Listo: {mp4.relative_to(RAIZ)} ({total:.1f} s)")


if __name__ == "__main__":
    main()
