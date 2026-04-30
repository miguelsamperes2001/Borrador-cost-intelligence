"""
Genera datos sintéticos realistas para el demo de SGI.
Una planta de lácteos con 90 días de producción, múltiples líneas, SKUs, turnos, operadores.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

# ════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN MAESTRA
# ════════════════════════════════════════════════════════════════════
PLANTA = "AlimentosCo · Planta Sopó"
FECHA_INICIO = datetime(2026, 1, 1)
FECHA_FIN = datetime(2026, 3, 31)  # 90 días
PRECIO_VAPOR_COP_KG = 850  # COP por kg de vapor
PRECIO_ENERGIA_COP_KWH = 580  # COP por kWh

# Líneas y SKUs
LINEAS = ["L01-Pasteurización", "L02-Yogurt", "L03-Queso"]

SKUS = {
    "L01-Pasteurización": [
        {"sku": "Leche UHT Entera 1L",     "vapor_std_kg_u": 0.82, "precio_venta": 4500, "vol_mensual": 16000},
        {"sku": "Leche UHT Deslact. 1L",   "vapor_std_kg_u": 0.95, "precio_venta": 5200, "vol_mensual": 11000},
        {"sku": "Leche UHT Entera 200ml",  "vapor_std_kg_u": 0.18, "precio_venta": 1200, "vol_mensual": 28000},
        {"sku": "Crema de Leche 200ml",    "vapor_std_kg_u": 0.42, "precio_venta": 3800, "vol_mensual": 6500},
    ],
    "L02-Yogurt": [
        {"sku": "Yogurt Natural 1L",       "vapor_std_kg_u": 1.15, "precio_venta": 6200, "vol_mensual": 12500},
        {"sku": "Yogurt Fresa 1L",         "vapor_std_kg_u": 1.22, "precio_venta": 6800, "vol_mensual": 9800},
        {"sku": "Yogurt Griego 150g",      "vapor_std_kg_u": 0.28, "precio_venta": 3500, "vol_mensual": 18500},
        {"sku": "Kumis 1L",                "vapor_std_kg_u": 1.05, "precio_venta": 5800, "vol_mensual": 5200},
    ],
    "L03-Queso": [
        {"sku": "Queso Fresco 500g",       "vapor_std_kg_u": 2.40, "precio_venta": 12500, "vol_mensual": 6200},
        {"sku": "Queso Mozzarella 1kg",    "vapor_std_kg_u": 3.10, "precio_venta": 24000, "vol_mensual": 5400},
        {"sku": "Queso Doble Crema 500g",  "vapor_std_kg_u": 2.85, "precio_venta": 14500, "vol_mensual": 4100},
    ],
}

# Operadores con perfiles distintos
OPERADORES = {
    "L01-Pasteurización": {
        "Mañana": {"Carlos Rodríguez": 0.96, "Andrés Pérez": 1.02},
        "Tarde":  {"Luis Mendoza": 0.99, "Diego Castro": 1.04},
        "Noche":  {"Javier Ortiz": 1.08, "Roberto Gómez": 1.12},  # Noche peor
    },
    "L02-Yogurt": {
        "Mañana": {"Sandra Vargas": 0.95, "María López": 0.98},
        "Tarde":  {"Patricia Ruiz": 1.01, "Carolina Díaz": 1.03},
        "Noche":  {"Adriana Torres": 1.10, "Mónica Restrepo": 1.06},
    },
    "L03-Queso": {
        "Mañana": {"Fernando Ramírez": 0.97, "Hugo Martínez": 1.00},
        "Tarde":  {"Camilo Rojas": 1.03, "Sergio Henao": 1.05},
        "Noche":  {"Wilson Acosta": 1.15, "Jaime Quintero": 1.13},  # Noche-Queso muy malo
    },
}

TURNOS = ["Mañana", "Tarde", "Noche"]
TURNO_HORAS = {"Mañana": (6, 14), "Tarde": (14, 22), "Noche": (22, 30)}

# ════════════════════════════════════════════════════════════════════
# GENERAR ÓRDENES
# ════════════════════════════════════════════════════════════════════
ordenes = []
orden_id = 100000

current_date = FECHA_INICIO
while current_date <= FECHA_FIN:
    if current_date.weekday() == 6:  # Domingo no se produce
        current_date += timedelta(days=1)
        continue

    for linea in LINEAS:
        for turno in TURNOS:
            # Cantidad de órdenes por turno (1-3)
            n_ordenes = random.choices([1, 2, 3], weights=[20, 50, 30])[0]

            for _ in range(n_ordenes):
                orden_id += 1
                sku_info = random.choice(SKUS[linea])
                operador = random.choice(list(OPERADORES[linea][turno].keys()))
                factor_op = OPERADORES[linea][turno][operador]

                # Cantidad producida (aleatoria pero coherente)
                cant_promedio = sku_info["vol_mensual"] / 60  # 60 órdenes/mes aprox
                cantidad = int(cant_promedio * np.random.uniform(0.7, 1.3))

                # Vapor estándar
                vapor_std = sku_info["vapor_std_kg_u"] * cantidad

                # Vapor real con variabilidad
                # - factor operador
                # - ruido aleatorio
                # - efecto turno noche (peor)
                # - efecto día semana (lunes peor por arranque)
                ruido = np.random.uniform(0.95, 1.05)
                factor_dia = 1.05 if current_date.weekday() == 0 else 1.0  # lunes peor

                vapor_real = vapor_std * factor_op * ruido * factor_dia

                # Tiempo de operación
                tiempo_planificado = cantidad * 0.0012  # horas
                tiempo_real = tiempo_planificado * np.random.uniform(1.0, 1.18)

                # Energía
                energia_std = cantidad * 0.08
                energia_real = energia_std * np.random.uniform(0.95, 1.15)

                # Estado (con sesgos)
                if vapor_real / vapor_std > 1.10:
                    estado = "Desviación crítica"
                elif vapor_real / vapor_std > 1.05:
                    estado = "Revisar"
                else:
                    estado = "OK"

                hora_inicio = current_date.replace(hour=TURNO_HORAS[turno][0]) + timedelta(minutes=random.randint(0, 240))

                ordenes.append({
                    "orden_id": f"OP-{orden_id}",
                    "fecha": current_date.strftime("%Y-%m-%d"),
                    "hora_inicio": hora_inicio.strftime("%Y-%m-%d %H:%M"),
                    "linea": linea,
                    "sku": sku_info["sku"],
                    "turno": turno,
                    "operador": operador,
                    "cantidad_producida": cantidad,
                    "vapor_std_kg": round(vapor_std, 1),
                    "vapor_real_kg": round(vapor_real, 1),
                    "vapor_kg_por_unidad": round(vapor_real/cantidad, 4),
                    "costo_vapor_std_cop": round(vapor_std * PRECIO_VAPOR_COP_KG),
                    "costo_vapor_real_cop": round(vapor_real * PRECIO_VAPOR_COP_KG),
                    "desviacion_cop": round((vapor_real - vapor_std) * PRECIO_VAPOR_COP_KG),
                    "desviacion_pct": round((vapor_real/vapor_std - 1) * 100, 1),
                    "tiempo_plan_h": round(tiempo_planificado, 2),
                    "tiempo_real_h": round(tiempo_real, 2),
                    "energia_real_kwh": round(energia_real, 1),
                    "costo_energia_cop": round(energia_real * PRECIO_ENERGIA_COP_KWH),
                    "precio_venta_unitario": sku_info["precio_venta"],
                    "ingreso_orden_cop": cantidad * sku_info["precio_venta"],
                    "estado": estado,
                })
    current_date += timedelta(days=1)

df_ordenes = pd.DataFrame(ordenes)
print(f"✓ {len(df_ordenes)} órdenes generadas")
print(f"  Período: {FECHA_INICIO.date()} a {FECHA_FIN.date()}")
print(f"  Líneas: {df_ordenes['linea'].nunique()}")
print(f"  SKUs: {df_ordenes['sku'].nunique()}")
print(f"  Operadores: {df_ordenes['operador'].nunique()}")

# Guardar en outputs (junto a app.py)
os.makedirs("/home/claude/sgi_demo", exist_ok=True)
df_ordenes.to_csv("/home/claude/sgi_demo/ordenes.csv", index=False)

# Stats rápidos
print("\nResumen:")
print(f"  Costo total vapor real: ${df_ordenes['costo_vapor_real_cop'].sum()/1e6:.1f}M COP")
print(f"  Costo total vapor std:  ${df_ordenes['costo_vapor_std_cop'].sum()/1e6:.1f}M COP")
print(f"  Desviación total:       ${df_ordenes['desviacion_cop'].sum()/1e6:.1f}M COP")
print(f"  Órdenes desviación crítica: {(df_ordenes['estado']=='Desviación crítica').sum()}")
print(f"  Órdenes OK: {(df_ordenes['estado']=='OK').sum()}")
