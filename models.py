import numpy as np
import pandas as pd
import random
import streamlit as st
from typing import List, Dict, Tuple

class HogarOptimalDinamico:
    def __init__(self, ruta_csv="catalogo_inmobiliario_tuxtla.csv", poblacion_inicial=20, poblacion_maxima=50, 
                 prob_cruza=0.8, prob_mutacion_ind=0.3, prob_mutacion_gen=0.1, 
                 generaciones=50):
        
        # Cargar catálogo de viviendas
        self.cargar_catalogo(ruta_csv)
        
        # Parámetros del algoritmo genético
        self.poblacion_inicial = poblacion_inicial
        self.poblacion_maxima = poblacion_maxima
        self.prob_cruza = prob_cruza
        self.prob_mutacion_ind = prob_mutacion_ind
        self.prob_mutacion_gen = prob_mutacion_gen
        self.generaciones = generaciones
        
        # Pesos por defecto para la función de aptitud
        self.pesos_default = {
            'precio': 0.25,
            'habitaciones': 0.20,
            'area': 0.15,
            'ubicacion': 0.20,
            'distancias': 0.20
        }
        
        # Configuración base para diferentes tipos de perfiles
        self.config_perfiles = {
            'ninos_pequenos': {
                'prioridades': ['primaria', 'secundaria', 'parque', 'centro_salud', 'supermercado'],
                'pesos_distancia': {'primaria': 0.3, 'secundaria': 0.2, 'parque': 0.2, 'centro_salud': 0.15, 'supermercado': 0.15}
            },
            'jovenes': {
                'prioridades': ['preparatoria', 'universidad', 'transporte_publico', 'plaza_comercial', 'centro_deportivo'],
                'pesos_distancia': {'preparatoria': 0.25, 'universidad': 0.25, 'transporte_publico': 0.2, 'plaza_comercial': 0.15, 'centro_deportivo': 0.15}
            },
            'adultos': {
                'prioridades': ['transporte_publico', 'plaza_comercial', 'banco', 'hospital', 'centro_deportivo'],
                'pesos_distancia': {'transporte_publico': 0.25, 'plaza_comercial': 0.2, 'banco': 0.2, 'hospital': 0.2, 'centro_deportivo': 0.15}
            }
        }
        
        # Variables para almacenar múltiples perfiles familiares
        self.perfiles_familiares = {}  # Almacenar hasta 3 perfiles
        self.perfil_activo = None      # Perfil seleccionado para trabajar
        
        # Variables de seguimiento
        self.historial_mejor = []
        self.historial_promedio = []
        self.historial_peor = []
        
    def cargar_catalogo(self, ruta_csv):
        """Cargar el catálogo de viviendas desde CSV"""
        try:
            self.catalogo = pd.read_csv(ruta_csv)
            
            # Identificar columnas de distancia
            self.columnas_distancia = [col for col in self.catalogo.columns if col.startswith('dist_')]
            
            # Columnas necesarias básicas
            columnas_necesarias = [
                'id_propiedad', 'ciudad', 'colonia', 'tipo_vivienda', 'modalidad',
                'precio', 'habitaciones', 'banos', 'area_m2', 'estacionamientos',
                'servicios_incluidos', 'piso', 'antiguedad_anos', 'direccion'
            ]
            
            # Verificar que las columnas existen
            columnas_disponibles = [col for col in columnas_necesarias if col in self.catalogo.columns]
            columnas_disponibles.extend(self.columnas_distancia)
            
            self.catalogo = self.catalogo[columnas_disponibles].copy()
            
            # Limpiar datos
            self.catalogo = self.catalogo.dropna(subset=['precio', 'habitaciones', 'area_m2'])
            self.catalogo['precio'] = pd.to_numeric(self.catalogo['precio'], errors='coerce')
            self.catalogo['habitaciones'] = pd.to_numeric(self.catalogo['habitaciones'], errors='coerce')
            self.catalogo['area_m2'] = pd.to_numeric(self.catalogo['area_m2'], errors='coerce')
            
            # Limpiar columnas de distancia
            for col in self.columnas_distancia:
                self.catalogo[col] = pd.to_numeric(self.catalogo[col], errors='coerce')
            
            # Eliminar filas con valores NaN en datos críticos
            self.catalogo = self.catalogo.dropna(subset=['precio', 'habitaciones', 'area_m2'])
            
            self.num_propiedades = len(self.catalogo)
            
            if self.num_propiedades == 0:
                raise ValueError("No hay propiedades válidas en el catálogo")
                
            st.success(f"Catálogo cargado: {self.num_propiedades} propiedades disponibles")
            st.info(f"Columnas de distancia encontradas: {len(self.columnas_distancia)}")
            
        except FileNotFoundError:
            st.error(f"No se encontró el archivo {ruta_csv}")
            self.crear_datos_ejemplo()
        except Exception as e:
            st.error(f"Error al cargar el catálogo: {str(e)}")
            self.crear_datos_ejemplo()
    
    def crear_datos_ejemplo(self):
        """Crear datos de ejemplo si no se puede cargar el archivo CSV"""
        st.warning("Creando datos de ejemplo para demostración...")
        
        # Datos de ejemplo con distancias
        np.random.seed(42)
        n_propiedades = 100
        
        ciudades = ['Tuxtla Gutiérrez', 'San Cristóbal', 'Tapachula']
        colonias = ['Centro', 'Norte', 'Sur', 'Oriente', 'Poniente', 'Residencial']
        tipos = ['Casa', 'Departamento']
        modalidades = ['Venta', 'Renta']
        
        # Puntos de interés para generar distancias
        puntos_interes = [
            'supermercado', 'primaria', 'secundaria', 'preparatoria', 'universidad',
            'hospital', 'centro_salud', 'plaza_comercial', 'mercado', 'parque',
            'banco', 'gasolinera', 'farmacia', 'centro_deportivo', 'transporte_publico'
        ]
        
        data = {
            'id_propiedad': [f'PROP_{i+1:03d}' for i in range(n_propiedades)],
            'ciudad': np.random.choice(ciudades, n_propiedades),
            'colonia': np.random.choice(colonias, n_propiedades),
            'tipo_vivienda': np.random.choice(tipos, n_propiedades),
            'modalidad': np.random.choice(modalidades, n_propiedades),
            'precio': np.random.randint(500000, 3000000, n_propiedades),
            'habitaciones': np.random.randint(1, 6, n_propiedades),
            'banos': np.random.randint(1, 4, n_propiedades),
            'area_m2': np.random.randint(50, 300, n_propiedades),
            'estacionamientos': np.random.randint(0, 3, n_propiedades),
            'servicios_incluidos': np.random.choice(['Básicos', 'Completos', 'Premium'], n_propiedades),
            'piso': np.random.randint(1, 5, n_propiedades),
            'antiguedad_anos': np.random.randint(0, 20, n_propiedades),
            'direccion': [f"Calle {i+1}, Colonia Ejemplo" for i in range(n_propiedades)]
        }
        
        # Ajustar precios para rentas (más realista)
        for i in range(n_propiedades):
            if data['modalidad'][i] == 'Renta':
                data['precio'][i] = np.random.randint(3000, 25000)  # Precios de renta más realistas
        
        # Agregar distancias a puntos de interés (en km)
        for punto in puntos_interes:
            data[f'dist_{punto}'] = np.round(np.random.uniform(0.5, 15.0, n_propiedades), 1)
        
        self.catalogo = pd.DataFrame(data)
        self.num_propiedades = len(self.catalogo)
        self.columnas_distancia = [f'dist_{punto}' for punto in puntos_interes]
    
    def crear_perfil_familiar(self, nombre_perfil, num_adultos, num_ninos, num_jovenes):
        """Crear un nuevo perfil familiar y agregarlo a la colección"""
        composicion_familiar = {
            'adultos': num_adultos,
            'ninos': num_ninos,
            'jovenes': num_jovenes
        }
        
        # Crear perfil familiar unificado
        total_integrantes = num_adultos + num_ninos + num_jovenes
        
        # Combinar prioridades y pesos según la composición familiar
        prioridades_combinadas = []
        pesos_combinados = {}
        
        # Agregar prioridades de niños si los hay
        if num_ninos > 0:
            peso_ninos = num_ninos / total_integrantes
            config_ninos = self.config_perfiles['ninos_pequenos']
            for prioridad in config_ninos['prioridades']:
                if prioridad not in prioridades_combinadas:
                    prioridades_combinadas.append(prioridad)
                    pesos_combinados[prioridad] = 0
                pesos_combinados[prioridad] += config_ninos['pesos_distancia'][prioridad] * peso_ninos
        
        # Agregar prioridades de jóvenes si los hay
        if num_jovenes > 0:
            peso_jovenes = num_jovenes / total_integrantes
            config_jovenes = self.config_perfiles['jovenes']
            for prioridad in config_jovenes['prioridades']:
                if prioridad not in prioridades_combinadas:
                    prioridades_combinadas.append(prioridad)
                    pesos_combinados[prioridad] = 0
                pesos_combinados[prioridad] += config_jovenes['pesos_distancia'][prioridad] * peso_jovenes
        
        # Agregar prioridades de adultos (siempre hay al menos 1)
        peso_adultos = num_adultos / total_integrantes
        config_adultos = self.config_perfiles['adultos']
        for prioridad in config_adultos['prioridades']:
            if prioridad not in prioridades_combinadas:
                prioridades_combinadas.append(prioridad)
                pesos_combinados[prioridad] = 0
            pesos_combinados[prioridad] += config_adultos['pesos_distancia'][prioridad] * peso_adultos
        
        # Normalizar pesos
        suma_pesos = sum(pesos_combinados.values())
        if suma_pesos > 0:
            for prioridad in pesos_combinados:
                pesos_combinados[prioridad] /= suma_pesos
        
        # Crear el perfil familiar y guardarlo
        perfil_familiar = {
            'nombre': nombre_perfil,
            'composicion': composicion_familiar,
            'total_integrantes': total_integrantes,
            'config': {
                'prioridades': prioridades_combinadas,
                'pesos_distancia': pesos_combinados
            }
        }
        
        # Guardar en la colección de perfiles
        self.perfiles_familiares[nombre_perfil] = perfil_familiar
        
        return perfil_familiar
    
    def seleccionar_perfil_activo(self, nombre_perfil):
        """Seleccionar cuál perfil usar para las operaciones"""
        if nombre_perfil in self.perfiles_familiares:
            self.perfil_activo = nombre_perfil
            return True
        return False
    
    def obtener_perfil_activo(self):
        """Obtener el perfil actualmente seleccionado"""
        if self.perfil_activo and self.perfil_activo in self.perfiles_familiares:
            return self.perfiles_familiares[self.perfil_activo]
        return None
    
    def establecer_preferencias_familiares(self, nombre_perfil, preferencias):
        """Establecer las preferencias para un perfil específico"""
        if nombre_perfil in self.perfiles_familiares:
            self.perfiles_familiares[nombre_perfil]['preferencias'] = preferencias
            return True
        return False 