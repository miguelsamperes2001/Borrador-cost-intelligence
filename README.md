# SGI · Cost Intelligence Platform — Demo Funcional

Demo en Streamlit de la plataforma SGI de Cost Intelligence para plantas industriales.
Funcional con datos simulados de una planta de lácteos (90 días, 1,445 órdenes, 3 líneas, 11 SKUs, 18 operadores).

---

## Cómo correr el demo

### 1. Instalar dependencias

```bash
pip install streamlit pandas numpy plotly
```

### 2. Generar los datos (solo la primera vez)

```bash
python3 generar_datos.py
```

Esto crea `ordenes.csv` con 1,445 órdenes simuladas.

### 3. Lanzar la aplicación

```bash
streamlit run app.py
```

Abre automáticamente en `http://localhost:8501`

---

## Los 5 módulos del demo

### 1 · Centro de Decisiones
La pantalla que ve el director cuando llega los lunes a las 7am.
- 4 KPIs principales (desviación total, costo real, órdenes críticas, ahorro potencial)
- 3 alertas concretas que necesitan atención esta semana, con costo de no actuar
- Evolución temporal del costo real vs estándar

### 2 · Costo Real por Orden
La trazabilidad que el ERP no tiene.
- Top 20 órdenes con mayor desviación
- Distribución del consumo por SKU (rango min-max-promedio)
- Histórico completo navegable con filtros y búsqueda

### 3 · Análisis de Causas Raíz
Por qué se pierde plata. Cruce automático.
- Por turno (Mañana/Tarde/Noche)
- Por operador (ranking con benchmarks internos)
- Heatmap línea × SKU
- Pareto general (80% de la pérdida en pocas combinaciones)

### 4 · Recomendaciones IA
5 acciones específicas para implementar este mes.
- Cada una con descripción del problema, acción concreta, impacto en pesos
- Ordenadas por prioridad e impacto
- Suma anual proyectada

### 5 · Simulador de Escenarios
Modela el impacto de cambios operativos antes de ejecutarlos.
- Sliders para combinar acciones
- Cálculo en tiempo real del ahorro proyectado
- Desglose por iniciativa
- Proyección a 12 meses

---

## Estructura de datos

El demo se alimenta de `ordenes.csv` con las siguientes columnas:

| Campo | Descripción |
|---|---|
| orden_id | Identificador único de orden |
| fecha | Fecha de producción |
| linea | Línea productiva |
| sku | SKU producido |
| turno | Mañana / Tarde / Noche |
| operador | Operador asignado |
| cantidad_producida | Unidades producidas |
| vapor_std_kg | Vapor estándar (BOM) |
| vapor_real_kg | Vapor real medido |
| desviacion_cop | Desviación en pesos |
| desviacion_pct | Desviación porcentual |
| estado | OK / Revisar / Desviación crítica |

En producción real, este CSV se reemplazaría por:
- Cruce ERP × planilla digital × medidor (caudalímetro/smartmeter)
- O por importación directa desde SAP / Siigo / Microsoft Dynamics

---

## Personalización rápida

Para adaptar el demo a otra industria, edita `generar_datos.py`:

- Cambia `LINEAS` y `SKUS` por las de la planta objetivo
- Ajusta `vapor_std_kg_u` por el insumo crítico (gas, energía, reactivo, etc.)
- Modifica `OPERADORES` para reflejar el equipo real

El resto de la app (app.py) funciona automáticamente con la nueva estructura.

---

## Próximos pasos sugeridos

1. **Conectores reales** — APIs de SAP Business One, Siigo, Microsoft Dynamics
2. **Onboarding self-service** — formulario de carga de archivos con mapeo automático
3. **Alertas por email/WhatsApp** — cuando una orden cruza umbrales críticos
4. **Modelos predictivos reales** — entrenamiento con datos históricos del cliente
5. **Multi-tenant** — varios clientes en la misma instancia con datos aislados

---

**SGI · Operations Intelligence**
Miguel Samper Escobar · msamperes@hotmail.com · 316 231 7035
solucionesgi.com
