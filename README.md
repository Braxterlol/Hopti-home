# 🏠 HOGAR OPTIMAL - Sistema Multi-Perfil

Sistema inteligente de recomendación de viviendas usando algoritmos genéticos con gestión de múltiples perfiles familiares.

## 📁 Estructura Modular del Proyecto

El proyecto ha sido modularizado para mejorar la mantenibilidad y legibilidad del código:

### 🎯 Archivos Principales

- **`main.py`** - Punto de entrada principal de la aplicación
- **`models.py`** - Modelo de datos y lógica de negocio
- **`genetic_algorithm.py`** - Implementación del algoritmo genético
- **`ui_components.py`** - Componentes de interfaz de usuario

### 📋 Descripción de Módulos

#### 1. `main.py` - Orquestador Principal
- Configuración de la aplicación Streamlit
- Gestión del estado de la sesión
- Coordinación entre módulos
- Estructura de pestañas principales

#### 2. `models.py` - Modelo de Datos
**Clase Principal:** `HogarOptimalDinamico`
- Carga y gestión del catálogo de viviendas
- Gestión de perfiles familiares
- Configuración de preferencias
- Lógica de composición familiar

**Funcionalidades:**
- Carga de datos CSV
- Creación de perfiles familiares
- Gestión de preferencias por perfil
- Configuración automática de prioridades según composición familiar

#### 3. `genetic_algorithm.py` - Algoritmo Genético
**Clase Principal:** `GeneticAlgorithm`
- Implementación completa del algoritmo genético
- Funciones de evaluación de aptitud
- Operadores genéticos (selección, cruza, mutación)
- Ejecución y seguimiento de evolución

**Funcionalidades:**
- Evaluación de propiedades por criterios múltiples
- Cálculo de aptitud basado en distancias
- Operadores de cruza y mutación
- Gestión de población y generaciones

#### 4. `ui_components.py` - Componentes de UI
**Funciones Principales:**
- `configurar_perfil_individual()` - Formularios de configuración
- `mostrar_resumen_configuraciones()` - Resumen de configuraciones
- `mostrar_resultado_individual()` - Visualización de resultados
- `mostrar_comparacion_perfiles()` - Comparación entre perfiles

**Funcionalidades:**
- Formularios interactivos para preferencias
- Visualizaciones con matplotlib
- Gráficos de evolución del algoritmo
- Tablas comparativas

## 🚀 Cómo Ejecutar

1. **Instalar dependencias:**
```bash
pip install streamlit pandas numpy matplotlib seaborn
```

2. **Ejecutar la aplicación:**
```bash
cd proyecto
streamlit run main.py
```

## 🔧 Configuración

### Parámetros del Algoritmo Genético
- **Población Inicial:** 10-50 individuos
- **Población Máxima:** 20-100 individuos
- **Probabilidad de Cruza:** 0.0-1.0
- **Probabilidad de Mutación:** 0.0-1.0
- **Generaciones:** 10-100

### Tipos de Perfiles Familiares
- **Niños pequeños:** Prioriza escuelas, parques, centros de salud
- **Jóvenes:** Prioriza preparatoria, universidad, transporte público
- **Adultos:** Prioriza transporte, plazas comerciales, bancos

## 📊 Funcionalidades

### 1. Gestión de Perfiles Familiares
- Crear hasta 3 perfiles diferentes
- Configuración automática de prioridades
- Gestión de composición familiar

### 2. Configuración de Preferencias
- Modalidad (venta/renta)
- Presupuesto
- Características de vivienda
- Ubicación preferida

### 3. Búsqueda Inteligente
- Algoritmo genético multi-criterio
- Evaluación por distancias a puntos de interés
- Recomendación de top 3 propiedades

### 4. Visualización de Resultados
- Gráficos de evolución del algoritmo
- Comparación entre perfiles
- Análisis detallado por criterio

## 🎯 Ventajas de la Modularización

1. **Mantenibilidad:** Código organizado por responsabilidades
2. **Reutilización:** Componentes independientes
3. **Testabilidad:** Módulos aislados para testing
4. **Escalabilidad:** Fácil agregar nuevas funcionalidades
5. **Legibilidad:** Código más fácil de entender

## 🔄 Flujo de Trabajo

1. **Crear Perfiles** → Definir composición familiar
2. **Configurar Preferencias** → Establecer criterios de búsqueda
3. **Ejecutar Búsqueda** → Algoritmo genético encuentra mejores opciones
4. **Analizar Resultados** → Visualizar y comparar recomendaciones

## 📈 Mejoras Futuras

- Persistencia de datos entre sesiones
- Más criterios de evaluación
- Optimización de rendimiento
- Interfaz más avanzada
- Exportación de resultados 