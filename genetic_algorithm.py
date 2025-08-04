import numpy as np
import random
import pandas as pd

class GeneticAlgorithm:
    def __init__(self, sistema):
        self.sistema = sistema
    
    def inicializar_poblacion(self):
        """Crear población inicial de soluciones (cada individuo es un vector de 3 propiedades distintas)"""
        poblacion = []
        
        # Obtener perfiles configurados
        perfiles_configurados = [
            nombre for nombre, perfil in self.sistema.perfiles_familiares.items()
            if 'preferencias' in perfil
        ]
        
        if not perfiles_configurados:
            # Si no hay perfiles configurados, usar población aleatoria
            for _ in range(self.sistema.poblacion_inicial):
                individuo = random.sample(range(self.sistema.num_propiedades), 3)
                poblacion.append(individuo)
        else:
            # Crear población completamente coherente con mejor calidad inicial
            for _ in range(self.sistema.poblacion_inicial):
                # Seleccionar un perfil aleatorio para crear individuo coherente
                perfil_seleccionado = random.choice(perfiles_configurados)
                perfil = self.sistema.perfiles_familiares[perfil_seleccionado]
                modalidad_perfil = perfil['preferencias']['modalidad']
                
                # Filtrar propiedades que coincidan exactamente con la modalidad
                propiedades_coherentes = []
                for i in range(self.sistema.num_propiedades):
                    propiedad = self.sistema.catalogo.iloc[i]
                    if propiedad['modalidad'].lower() == modalidad_perfil:
                        propiedades_coherentes.append(i)
                
                if len(propiedades_coherentes) >= 3:
                    # Si hay suficientes propiedades coherentes, crear individuo coherente
                    individuo = random.sample(propiedades_coherentes, 3)
                else:
                    # Si no hay suficientes, intentar con otro perfil
                    intentos = 0
                    individuo_encontrado = False
                    
                    while intentos < 10 and not individuo_encontrado:
                        # Probar con otro perfil
                        perfil_alternativo = random.choice(perfiles_configurados)
                        perfil_alt = self.sistema.perfiles_familiares[perfil_alternativo]
                        modalidad_alt = perfil_alt['preferencias']['modalidad']
                        
                        propiedades_alt = []
                        for i in range(self.sistema.num_propiedades):
                            propiedad = self.sistema.catalogo.iloc[i]
                            if propiedad['modalidad'].lower() == modalidad_alt:
                                propiedades_alt.append(i)
                        
                        if len(propiedades_alt) >= 3:
                            individuo = random.sample(propiedades_alt, 3)
                            individuo_encontrado = True
                        else:
                            intentos += 1
                    
                    # Si no se encontró ningún perfil con suficientes propiedades, usar aleatorio
                    if not individuo_encontrado:
                        individuo = random.sample(range(self.sistema.num_propiedades), 3)
                
                poblacion.append(individuo)
        
        return poblacion
    
    def calcular_aptitud_precio(self, precio, presupuesto, modalidad_vivienda, modalidad_propiedad):
        """Calcular aptitud basada en el precio"""
        if modalidad_vivienda != modalidad_propiedad.lower():
            return 0  # Penalización total si no coincide la modalidad
        
        if precio <= presupuesto:
            ratio = precio / presupuesto
            if 0.7 <= ratio <= 0.9:
                return 1.0
            elif ratio < 0.7:
                return 0.8
            else:
                return 0.9
        else:
            exceso = (precio - presupuesto) / presupuesto
            return max(0, 1 - exceso * 2)
    
    def calcular_aptitud_habitaciones(self, hab_propiedad, hab_requeridas):
        """Calcular aptitud basada en número de habitaciones"""
        if hab_propiedad >= hab_requeridas:
            if hab_propiedad == hab_requeridas:
                return 1.0
            elif hab_propiedad <= hab_requeridas + 1:
                return 0.9
            else:
                return 0.7
        else:
            falta = hab_requeridas - hab_propiedad
            return max(0, 1 - falta * 0.3)
    
    def calcular_aptitud_area(self, area_propiedad, area_minima):
        """Calcular aptitud basada en el área"""
        if area_propiedad >= area_minima:
            ratio = area_propiedad / area_minima
            if 1.0 <= ratio <= 1.5:
                return 1.0
            elif ratio < 2.0:
                return 0.9
            else:
                return 0.7
        else:
            return max(0, area_propiedad / area_minima)
    
    def calcular_aptitud_distancias(self, propiedad, perfil):
        """Calcular aptitud basada en las distancias a puntos de interés relevantes para el perfil específico"""
        if not perfil or 'config' not in perfil:
            return 0.5
            
        prioridades = perfil['config']['prioridades']
        pesos_distancia = perfil['config']['pesos_distancia']
        
        aptitud_total = 0
        peso_total = 0
        
        for punto in prioridades:
            col_distancia = f'dist_{punto}'
            if col_distancia in self.sistema.catalogo.columns and not pd.isna(propiedad[col_distancia]):
                distancia = propiedad[col_distancia]
                peso = pesos_distancia.get(punto, 0)
                
                # Convertir distancia a aptitud (menor distancia = mayor aptitud)
                factor_distancia = 3.0  # Ajustable según necesidades
                aptitud_distancia = np.exp(-distancia / factor_distancia)
                
                aptitud_total += aptitud_distancia * peso
                peso_total += peso
        
        return aptitud_total / peso_total if peso_total > 0 else 0.5
    
    def evaluar_propiedad_para_perfil(self, propiedad, perfil):
        """Evaluar una propiedad específica para un perfil específico"""
        if not perfil or 'preferencias' not in perfil:
            return 0.5, {}
        
        preferencias = perfil['preferencias']
        
        # Calcular aptitud para cada criterio
        apt_precio = self.calcular_aptitud_precio(
            propiedad['precio'], 
            preferencias['presupuesto'],
            preferencias['modalidad'],
            propiedad['modalidad']
        )
        
        apt_habitaciones = self.calcular_aptitud_habitaciones(
            propiedad['habitaciones'],
            preferencias['habitaciones_minimas']
        )
        
        apt_area = self.calcular_aptitud_area(
            propiedad['area_m2'],
            preferencias['area_minima']
        )
        
        apt_ubicacion = 1.0 if propiedad['ciudad'] == preferencias['ciudad_preferida'] else 0.6
        
        apt_distancias = self.calcular_aptitud_distancias(propiedad, perfil)
        
        # Calcular aptitud total ponderada usando pesos por defecto
        aptitud_total = (
            self.sistema.pesos_default['precio'] * apt_precio +
            self.sistema.pesos_default['habitaciones'] * apt_habitaciones +
            self.sistema.pesos_default['area'] * apt_area +
            self.sistema.pesos_default['ubicacion'] * apt_ubicacion +
            self.sistema.pesos_default['distancias'] * apt_distancias
        )
        
        return aptitud_total, {
            'precio': apt_precio,
            'habitaciones': apt_habitaciones,
            'area': apt_area,
            'ubicacion': apt_ubicacion,
            'distancias': apt_distancias
        }
    
    def debug_disponibilidad_modalidades(self):
        """Función de debug para verificar cuántas propiedades hay por modalidad"""
        modalidades_disponibles = {}
        
        for i in range(self.sistema.num_propiedades):
            propiedad = self.sistema.catalogo.iloc[i]
            modalidad = propiedad['modalidad'].lower()
            
            if modalidad not in modalidades_disponibles:
                modalidades_disponibles[modalidad] = []
            
            modalidades_disponibles[modalidad].append(i)
        
        print("=== DEBUG: Disponibilidad por Modalidad ===")
        for modalidad, indices in modalidades_disponibles.items():
            print(f"Modalidad '{modalidad}': {len(indices)} propiedades")
        
        return modalidades_disponibles

    def evaluar_individuo_multi_perfil(self, individuo, perfiles_configurados):
        """Evaluar un individuo para todos los perfiles simultáneamente con consideración de diferencias"""
        resultados_perfiles = {}
        
        for nombre_perfil in perfiles_configurados:
            perfil = self.sistema.perfiles_familiares[nombre_perfil]
            aptitudes = []
            detalles = []
            propiedades_validas = []
            
            # Verificar que todas las propiedades coincidan con la modalidad del perfil
            modalidad_perfil = perfil['preferencias']['modalidad']
            propiedades_coinciden = True
            
            for idx in individuo:
                propiedad = self.sistema.catalogo.iloc[idx]
                modalidad_propiedad = propiedad['modalidad'].lower()
                
                # Solo evaluar si la modalidad coincide exactamente
                if modalidad_propiedad == modalidad_perfil:
                    aptitud, detalle = self.evaluar_propiedad_para_perfil(propiedad, perfil)
                    aptitudes.append(aptitud)
                    detalles.append(detalle)
                    propiedades_validas.append(propiedad)
                else:
                    # Si no coincide, marcar como no válida pero continuar evaluando
                    propiedades_coinciden = False
                    # No agregar a aptitudes para que len(aptitudes) refleje las válidas
            
            # Solo calcular aptitud si todas las propiedades coinciden
            if propiedades_coinciden and len(aptitudes) == 3:
                aptitud_promedio = np.mean(aptitudes)
                
                # Ajustar aptitud basado en las características específicas del perfil
                aptitud_ajustada = self.ajustar_aptitud_por_perfil(aptitud_promedio, perfil, propiedades_validas)
            else:
                # Si no todas coinciden, usar aptitud muy baja pero no cero
                aptitud_promedio = 0.1
                aptitud_ajustada = 0.1
                # Crear detalles para las 3 propiedades del individuo
                detalles = []
                propiedades_validas = []
                for idx in individuo:
                    propiedad = self.sistema.catalogo.iloc[idx]
                    modalidad_propiedad = propiedad['modalidad'].lower()
                    
                    if modalidad_propiedad == modalidad_perfil:
                        # Si coincide, evaluar normalmente
                        aptitud, detalle = self.evaluar_propiedad_para_perfil(propiedad, perfil)
                        detalles.append(detalle)
                        propiedades_validas.append(propiedad)
                    else:
                        # Si no coincide, crear detalle con aptitud baja
                        detalles.append({
                            'precio': 0.1, 
                            'habitaciones': 0.1, 
                            'area': 0.1, 
                            'ubicacion': 0.1, 
                            'distancias': 0.1,
                            'modalidad_coincide': False,
                            'modalidad_propiedad': modalidad_propiedad,
                            'modalidad_perfil': modalidad_perfil
                        })
                        propiedades_validas.append(propiedad)
            
            resultados_perfiles[nombre_perfil] = {
                'aptitud': aptitud_ajustada,
                'detalles': detalles,
                'propiedades': propiedades_validas,
                'modalidad_coincide': propiedades_coinciden,
                'propiedades_validas_count': len(aptitudes) if propiedades_coinciden else 0
            }
        
        return resultados_perfiles
    
    def ajustar_aptitud_por_perfil(self, aptitud_base, perfil, propiedades):
        """Ajustar la aptitud basado en las características específicas del perfil"""
        if not propiedades or len(propiedades) != 3:
            return aptitud_base
        
        # Obtener características del perfil
        composicion = perfil.get('composicion', {'adultos': 1, 'ninos': 0, 'jovenes': 0})
        total_integrantes = composicion.get('adultos', 1) + composicion.get('ninos', 0) + composicion.get('jovenes', 0)
        preferencias = perfil.get('preferencias', {})
        
        # Calcular ajustes basados en las propiedades
        ajuste_total = 0.0
        factores_ajuste = 0
        
        for propiedad in propiedades:
            # Ajuste por habitaciones vs integrantes
            hab_propiedad = propiedad.get('habitaciones', 1)
            if hab_propiedad >= total_integrantes:
                ajuste_habitaciones = 1.0
            elif hab_propiedad >= total_integrantes - 1:
                ajuste_habitaciones = 0.9
            else:
                ajuste_habitaciones = 0.7
            
            # Ajuste por área vs integrantes
            area_propiedad = propiedad.get('area_m2', 50)
            area_minima = preferencias.get('area_minima', 50)
            if area_propiedad >= area_minima * total_integrantes / 2:
                ajuste_area = 1.0
            elif area_propiedad >= area_minima:
                ajuste_area = 0.8
            else:
                ajuste_area = 0.6
            
            # Ajuste por tipo de familia
            if composicion.get('ninos', 0) > 0:
                # Familias con niños prefieren casas
                if propiedad.get('tipo_vivienda', '').lower() == 'casa':
                    ajuste_tipo = 1.0
                else:
                    ajuste_tipo = 0.8
            elif composicion.get('adultos', 1) >= 3:
                # Familias grandes prefieren casas
                if propiedad.get('tipo_vivienda', '').lower() == 'casa':
                    ajuste_tipo = 1.0
                else:
                    ajuste_tipo = 0.8
            else:
                # Familias pequeñas son más flexibles
                ajuste_tipo = 1.0
            
            # Promedio de ajustes para esta propiedad
            ajuste_propiedad = (ajuste_habitaciones + ajuste_area + ajuste_tipo) / 3
            ajuste_total += ajuste_propiedad
            factores_ajuste += 1
        
        # Ajuste final
        if factores_ajuste > 0:
            ajuste_promedio = ajuste_total / factores_ajuste
            aptitud_final = aptitud_base * ajuste_promedio
        else:
            aptitud_final = aptitud_base
        
        return min(1.0, aptitud_final)  # Limitar a máximo 1.0
    
    def evaluar_poblacion_multi_perfil(self, poblacion, perfiles_configurados):
        """Evaluar toda la población para todos los perfiles"""
        fitness_por_perfil = {perfil: [] for perfil in perfiles_configurados}
        resultados_por_perfil = {perfil: [] for perfil in perfiles_configurados}
        
        for individuo in poblacion:
            resultados = self.evaluar_individuo_multi_perfil(individuo, perfiles_configurados)
            
            for nombre_perfil in perfiles_configurados:
                fitness_por_perfil[nombre_perfil].append(resultados[nombre_perfil]['aptitud'])
                resultados_por_perfil[nombre_perfil].append(resultados[nombre_perfil])
        
        return fitness_por_perfil, resultados_por_perfil
    
    def calcular_fitness_multi_objetivo(self, fitness_por_perfil):
        """Calcular fitness combinado para optimización multi-objetivo"""
        fitness_combinado = []
        
        for i in range(len(next(iter(fitness_por_perfil.values())))):
            fitness_individuo = [fitness_por_perfil[perfil][i] for perfil in fitness_por_perfil.keys()]
            
            # Promedio simple pero efectivo
            fitness_combinado.append(np.mean(fitness_individuo))
        
        return fitness_combinado
    
    def calcular_fitness_con_diversidad(self, fitness_por_perfil, poblacion, perfiles_configurados):
        """Calcular fitness considerando diversidad entre perfiles"""
        fitness_combinado = []
        
        for i in range(len(next(iter(fitness_por_perfil.values())))):
            fitness_individuo = [fitness_por_perfil[perfil][i] for perfil in fitness_por_perfil.keys()]
            
            # Calcular diversidad basada en las propiedades del individuo
            individuo = poblacion[i]
            diversidad = self.calcular_diversidad_individuo(individuo, perfiles_configurados)
            
            # Combinar fitness con diversidad
            mejor_fitness = max(fitness_individuo)
            promedio_fitness = np.mean(fitness_individuo)
            
            # Peso: 60% mejor fitness, 20% promedio, 20% diversidad
            fitness_final = 0.6 * mejor_fitness + 0.2 * promedio_fitness + 0.2 * diversidad
            fitness_combinado.append(fitness_final)
        
        return fitness_combinado
    
    def calcular_diversidad_individuo(self, individuo, perfiles_configurados):
        """Calcular qué tan diverso es un individuo para diferentes perfiles"""
        if len(perfiles_configurados) <= 1:
            return 1.0  # No hay diversidad si solo hay un perfil
        
        # Evaluar el individuo para cada perfil
        resultados_perfiles = self.evaluar_individuo_multi_perfil(individuo, perfiles_configurados)
        
        # Calcular qué tan diferentes son las aptitudes entre perfiles
        aptitudes = [resultados_perfiles[perfil]['aptitud'] for perfil in perfiles_configurados]
        
        # Si las aptitudes son muy similares, baja diversidad
        # Si son muy diferentes, alta diversidad (cada perfil tiene necesidades específicas)
        varianza_aptitudes = np.var(aptitudes)
        diversidad = min(1.0, varianza_aptitudes * 10)  # Escalar la varianza
        
        return diversidad
    
    def optimizar_por_perfil_independiente(self, poblacion, perfiles_configurados):
        """Optimizar cada perfil de manera más independiente"""
        # Evaluar población para todos los perfiles
        fitness_por_perfil, resultados_por_perfil = self.evaluar_poblacion_multi_perfil(poblacion, perfiles_configurados)
        
        # Calcular fitness con diversidad
        fitness_combinado = self.calcular_fitness_con_diversidad(fitness_por_perfil, poblacion, perfiles_configurados)
        
        return fitness_por_perfil, resultados_por_perfil, fitness_combinado
    
    def asegurar_diversidad_resultados(self, resultados, perfiles_configurados):
        """Asegurar que cada perfil tenga resultados diferentes"""
        if len(perfiles_configurados) <= 1:
            return resultados
        
        # Obtener las mejores propiedades de cada perfil
        mejores_propiedades_por_perfil = {}
        for perfil in perfiles_configurados:
            if perfil in resultados:
                individuo = resultados[perfil]['individuo']
                propiedades = resultados[perfil]['propiedades']
                mejores_propiedades_por_perfil[perfil] = {
                    'individuo': individuo,
                    'propiedades': propiedades,
                    'aptitud': resultados[perfil]['aptitud_total']
                }
        
        # Verificar si hay propiedades repetidas entre perfiles
        propiedades_usadas = set()
        resultados_diversificados = {}
        
        for perfil in perfiles_configurados:
            if perfil in mejores_propiedades_por_perfil:
                individuo_original = mejores_propiedades_por_perfil[perfil]['individuo']
                propiedades_originales = mejores_propiedades_por_perfil[perfil]['propiedades']
                
                # Verificar si hay conflictos
                propiedades_actuales = set(individuo_original)
                conflictos = propiedades_actuales & propiedades_usadas
                
                if conflictos:
                    # Buscar un individuo alternativo para este perfil
                    individuo_alternativo = self.buscar_individuo_alternativo(
                        perfil, propiedades_usadas, perfiles_configurados
                    )
                    
                    if individuo_alternativo:
                        # Evaluar el individuo alternativo
                        resultados_alt = self.evaluar_individuo_multi_perfil(individuo_alternativo, [perfil])
                        aptitud_alt = resultados_alt[perfil]['aptitud']
                        
                        # Usar el alternativo si su aptitud es aceptable (> 80% del original)
                        aptitud_original = mejores_propiedades_por_perfil[perfil]['aptitud']
                        if aptitud_alt >= aptitud_original * 0.8:
                            resultados_diversificados[perfil] = {
                                'perfil': perfil,
                                'individuo': individuo_alternativo,
                                'aptitud_total': aptitud_alt,
                                'detalles_aptitud': resultados_alt[perfil]['detalles'],
                                'propiedades': resultados_alt[perfil]['propiedades'],
                                'gen_mejor_global': resultados[perfil].get('gen_mejor_global', 0),
                                'historial': resultados[perfil]['historial']
                            }
                            propiedades_usadas.update(individuo_alternativo)
                        else:
                            # Usar el original pero marcar el conflicto
                            resultados_diversificados[perfil] = resultados[perfil]
                            propiedades_usadas.update(individuo_original)
                    else:
                        # Usar el original si no se encuentra alternativa
                        resultados_diversificados[perfil] = resultados[perfil]
                        propiedades_usadas.update(individuo_original)
                else:
                    # No hay conflictos, usar el original
                    resultados_diversificados[perfil] = resultados[perfil]
                    propiedades_usadas.update(individuo_original)
        
        return resultados_diversificados
    
    def buscar_individuo_alternativo(self, perfil_objetivo, propiedades_excluidas, perfiles_configurados):
        """Buscar un individuo alternativo para un perfil específico"""
        # Crear población temporal para buscar alternativas
        poblacion_temp = []
        for _ in range(50):  # Buscar en 50 individuos aleatorios
            individuo = random.sample(range(self.sistema.num_propiedades), 3)
            # Verificar que no use propiedades excluidas
            if not set(individuo) & propiedades_excluidas:
                poblacion_temp.append(individuo)
        
        if not poblacion_temp:
            return None
        
        # Evaluar la población temporal
        fitness_temp, resultados_temp = self.evaluar_poblacion_multi_perfil(poblacion_temp, [perfil_objetivo])
        
        # Encontrar el mejor individuo que no use propiedades excluidas
        mejor_idx = np.argmax(fitness_temp[perfil_objetivo])
        return poblacion_temp[mejor_idx]
    
    def detectar_convergencia(self, historiales, ventana=10, tolerancia=0.001):
        """Detectar si el algoritmo ha convergido basado en la mejora del fitness"""
        if len(historiales) < ventana:
            return False
        
        # Verificar si el mejor fitness no ha mejorado significativamente en las últimas generaciones
        mejor_fitness_reciente = max(historiales['mejor'][-ventana:])
        mejor_fitness_anterior = max(historiales['mejor'][:-ventana]) if len(historiales['mejor']) > ventana else 0
        
        mejora = mejor_fitness_reciente - mejor_fitness_anterior
        
        # También verificar si el promedio se ha estabilizado
        promedio_reciente = np.mean(historiales['promedio'][-ventana:])
        promedio_anterior = np.mean(historiales['promedio'][:-ventana]) if len(historiales['promedio']) > ventana else 0
        
        estabilidad_promedio = abs(promedio_reciente - promedio_anterior)
        
        # Converger si la mejora es muy pequeña y el promedio se ha estabilizado
        return mejora < tolerancia and estabilidad_promedio < tolerancia
    
    def seleccion_torneo(self, poblacion, fitness, tamano_torneo=5):
        """Selección por torneo: más estable que selección por orden"""
        indices_seleccionados = []
        
        for _ in range(len(poblacion)):
            # Seleccionar individuos aleatorios para el torneo
            candidatos = random.sample(range(len(poblacion)), tamano_torneo)
            # El mejor del torneo pasa a la siguiente generación
            mejor_candidato = max(candidatos, key=lambda i: fitness[i])
            indices_seleccionados.append(mejor_candidato)
        
        return [poblacion[i] for i in indices_seleccionados]
    
    def cruza_un_punto(self, parejas):
        """Cruza de un punto para individuos que son vectores de 3 índices"""
        descendencia = []
        
        for padre1, padre2 in parejas:
            if np.random.random() < self.sistema.prob_cruza:
                punto = random.randint(1, 2)  # Cruza en 1 o 2
                hijo1 = padre1[:punto] + padre2[punto:]
                hijo2 = padre2[:punto] + padre1[punto:]
                
                # Asegurar que no haya repetidos en cada hijo
                hijo1 = self._arreglar_repetidos(hijo1)
                hijo2 = self._arreglar_repetidos(hijo2)
                
                descendencia.extend([hijo1, hijo2])
            else:
                descendencia.extend([padre1, padre2])
        
        return descendencia

    def _arreglar_repetidos(self, individuo):
        """Asegura que los 3 índices sean únicos, reemplazando repetidos por otros válidos"""
        nuevo = []
        usados = set()
        for idx in individuo:
            if idx not in usados:
                nuevo.append(idx)
                usados.add(idx)
            else:
                # Buscar un índice no usado
                opciones = set(range(self.sistema.num_propiedades)) - usados
                nuevo_idx = random.choice(list(opciones))
                nuevo.append(nuevo_idx)
                usados.add(nuevo_idx)
        return nuevo
    
    def mutacion_inteligente(self, poblacion, fitness):
        """Mutación que preserva los mejores individuos y mantiene coherencia de modalidad"""
        # Obtener perfiles configurados
        perfiles_configurados = [
            nombre for nombre, perfil in self.sistema.perfiles_familiares.items()
            if 'preferencias' in perfil
        ]
        
        # Ordenar por fitness
        indices_ordenados = np.argsort(fitness)[::-1]
        
        # Mutar TODOS los individuos, pero con diferentes probabilidades
        for idx in range(len(poblacion)):
            # Probabilidad de mutación basada en la posición (peores individuos mutan más)
            posicion = list(indices_ordenados).index(idx)
            prob_mutacion = self.sistema.prob_mutacion_ind * (1.0 - posicion / len(poblacion))
            
            if np.random.random() < prob_mutacion:
                gen_a_mutar = random.randint(0, 2)
                
                # Intentar mantener coherencia de modalidad en la mutación
                if perfiles_configurados:
                    # Seleccionar un perfil aleatorio para determinar modalidad
                    perfil_seleccionado = random.choice(perfiles_configurados)
                    perfil = self.sistema.perfiles_familiares[perfil_seleccionado]
                    modalidad_perfil = perfil['preferencias']['modalidad']
                    
                    # Filtrar propiedades que coincidan con la modalidad
                    propiedades_coherentes = []
                    for i in range(self.sistema.num_propiedades):
                        propiedad = self.sistema.catalogo.iloc[i]
                        if propiedad['modalidad'].lower() == modalidad_perfil:
                            propiedades_coherentes.append(i)
                    
                    # Remover la propiedad actual del individuo
                    propiedades_disponibles = set(propiedades_coherentes) - set(poblacion[idx])
                    
                    if propiedades_disponibles:
                        # Mutar a una propiedad coherente
                        nuevo_idx = random.choice(list(propiedades_disponibles))
                        poblacion[idx][gen_a_mutar] = nuevo_idx
                    else:
                        # Si no hay propiedades coherentes disponibles, usar mutación normal
                        opciones = set(range(self.sistema.num_propiedades)) - set(poblacion[idx])
                        if opciones:
                            poblacion[idx][gen_a_mutar] = random.choice(list(opciones))
                else:
                    # Mutación normal si no hay perfiles configurados
                    opciones = set(range(self.sistema.num_propiedades)) - set(poblacion[idx])
                    if opciones:
                        poblacion[idx][gen_a_mutar] = random.choice(list(opciones))
        
        return poblacion
    
    def elitismo(self, poblacion_actual, poblacion_nueva, fitness_actual):
        """Preservar los mejores individuos de la generación anterior"""
        # Encontrar los mejores individuos de la población actual
        indices_ordenados = np.argsort(fitness_actual)[::-1]
        num_elite = max(2, len(poblacion_actual) // 5)  # 20% de elite (más conservador)
        
        # Reemplazar los peores de la nueva población con los mejores de la anterior
        for i in range(num_elite):
            poblacion_nueva[-(i+1)] = poblacion_actual[indices_ordenados[i]]
        
        return poblacion_nueva
    
    def poda_eliminar_peores(self, poblacion, fitness):
        """Eliminar los peores individuos para mantener el tamaño máximo"""
        if len(poblacion) > self.sistema.poblacion_maxima:
            indices_ordenados = np.argsort(fitness)[::-1]
            indices_mejores = indices_ordenados[:self.sistema.poblacion_maxima]
            return [poblacion[idx] for idx in indices_mejores]
        return poblacion
    
    def calcular_estadisticas_tradicionales(self, fitness_por_perfil):
        """Calcular estadísticas tradicionales"""
        estadisticas = {}
        
        for perfil, fitness_list in fitness_por_perfil.items():
            mejor = max(fitness_list)
            promedio = np.mean(fitness_list)
            peor = np.percentile(fitness_list, 15)
            
            estadisticas[perfil] = {
                'mejor': mejor,
                'promedio': promedio,
                'peor': peor
            }
        
        return estadisticas

    def suavizar_estadisticas(self, historiales, ventana=2):
        """Suavizar las estadísticas para reducir fluctuaciones manteniendo distribución"""
        historiales_suavizados = {}
        
        for perfil, datos in historiales.items():
            historiales_suavizados[perfil] = {}
            for tipo, valores in datos.items():
                if len(valores) >= ventana:
                    # Aplicar promedio móvil con ventana más pequeña
                    suavizados = []
                    for i in range(len(valores)):
                        inicio = max(0, i - ventana + 1)
                        fin = i + 1
                        promedio = np.mean(valores[inicio:fin])
                        suavizados.append(promedio)
                    historiales_suavizados[perfil][tipo] = suavizados
                else:
                    historiales_suavizados[perfil][tipo] = valores
        
        return historiales_suavizados

    def ejecutar_multi_perfil(self, perfiles_configurados):
        """Ejecutar algoritmo genético para múltiples perfiles simultáneamente"""
        # Debug: mostrar disponibilidad de propiedades por modalidad
        self.debug_disponibilidad_modalidades()
        
        poblacion = self.inicializar_poblacion()
        
        # Historiales por perfil
        historiales = {perfil: {'mejor': [], 'promedio': [], 'peor': []} for perfil in perfiles_configurados}
        historial_combinado = {'mejor': [], 'promedio': [], 'peor': []}
        
        mejor_global_por_perfil = {perfil: float('-inf') for perfil in perfiles_configurados}
        gen_mejor_global_por_perfil = {perfil: 0 for perfil in perfiles_configurados}
        individuo_mejor_global_por_perfil = {perfil: None for perfil in perfiles_configurados}
        detalles_mejor_global_por_perfil = {perfil: None for perfil in perfiles_configurados}
        propiedades_mejor_global_por_perfil = {perfil: None for perfil in perfiles_configurados}
        
        # Ejecutar TODAS las generaciones configuradas
        for gen in range(self.sistema.generaciones):
            # Evaluar población para todos los perfiles
            fitness_por_perfil, resultados_por_perfil = self.evaluar_poblacion_multi_perfil(poblacion, perfiles_configurados)
            
            # Calcular fitness combinado
            fitness_combinado = self.calcular_fitness_multi_objetivo(fitness_por_perfil)
            
            # Guardar estadísticas por perfil
            for perfil in perfiles_configurados:
                # Usar estadísticas tradicionales para mejor distribución visual
                estadisticas = self.calcular_estadisticas_tradicionales({perfil: fitness_por_perfil[perfil]})
                stats = estadisticas[perfil]
                
                historiales[perfil]['mejor'].append(stats['mejor'])
                historiales[perfil]['promedio'].append(stats['promedio'])
                historiales[perfil]['peor'].append(stats['peor'])
                
                # Actualizar mejor global por perfil
                mejor_gen_real = max(fitness_por_perfil[perfil])
                if mejor_gen_real > mejor_global_por_perfil[perfil]:
                    mejor_global_por_perfil[perfil] = mejor_gen_real
                    gen_mejor_global_por_perfil[perfil] = gen
                    idx_mejor_gen = np.argmax(fitness_por_perfil[perfil])
                    individuo_mejor_global_por_perfil[perfil] = poblacion[idx_mejor_gen]
                    detalles_mejor_global_por_perfil[perfil] = resultados_por_perfil[perfil][idx_mejor_gen]['detalles']
                    propiedades_mejor_global_por_perfil[perfil] = resultados_por_perfil[perfil][idx_mejor_gen]['propiedades']
            
            # Guardar estadísticas combinadas
            estadisticas_combinadas = self.calcular_estadisticas_tradicionales({'combinado': fitness_combinado})
            stats_combinado = estadisticas_combinadas['combinado']
            
            historial_combinado['mejor'].append(stats_combinado['mejor'])
            historial_combinado['promedio'].append(stats_combinado['promedio'])
            historial_combinado['peor'].append(stats_combinado['peor'])
            
            # Operadores genéticos usando fitness combinado
            poblacion_seleccionada = self.seleccion_torneo(poblacion, fitness_combinado)
            
            # Crear parejas para cruza
            parejas = []
            for i in range(0, len(poblacion_seleccionada) - 1, 2):
                parejas.append((poblacion_seleccionada[i], poblacion_seleccionada[i + 1]))
            
            # Cruza
            descendencia = self.cruza_un_punto(parejas)
            
            # Mutación inteligente
            descendencia_mutada = self.mutacion_inteligente(descendencia, fitness_combinado)
            
            # Evaluar descendencia
            fitness_descendencia, _ = self.evaluar_poblacion_multi_perfil(descendencia_mutada, perfiles_configurados)
            fitness_descendencia_combinado = self.calcular_fitness_multi_objetivo(fitness_descendencia)
            
            # Aplicar elitismo
            descendencia_con_elite = self.elitismo(poblacion, descendencia_mutada, fitness_combinado)
            
            # Poda
            poblacion = self.poda_eliminar_peores(descendencia_con_elite, fitness_descendencia_combinado)
        
        # Preparar resultados
        resultados = {}
        
        # Suavizar historiales para reducir fluctuaciones
        historiales_suavizados = self.suavizar_estadisticas(historiales, ventana=3)
        historial_combinado_suavizado = self.suavizar_estadisticas({'_combinado': historial_combinado}, ventana=3)['_combinado']
        
        for perfil in perfiles_configurados:
            resultados[perfil] = {
                'perfil': perfil,
                'individuo': individuo_mejor_global_por_perfil[perfil],
                'aptitud_total': mejor_global_por_perfil[perfil],
                'detalles_aptitud': detalles_mejor_global_por_perfil[perfil],
                'propiedades': propiedades_mejor_global_por_perfil[perfil],
                'gen_mejor_global': gen_mejor_global_por_perfil[perfil],
                'historial': {
                    'mejor': historiales_suavizados[perfil]['mejor'],
                    'promedio': historiales_suavizados[perfil]['promedio'],
                    'peor': historiales_suavizados[perfil]['peor'],
                    'mejor_global': mejor_global_por_perfil[perfil],
                    'gen_mejor_global': gen_mejor_global_por_perfil[perfil]
                }
            }
        
        # Agregar historial combinado suavizado
        resultados['_combinado'] = {
            'historial': historial_combinado_suavizado
        }
        
        return resultados
    
    def ejecutar_para_perfil(self, nombre_perfil):
        """Ejecutar algoritmo genético para un perfil específico"""
        # Verificar que el perfil existe y tiene preferencias
        if nombre_perfil not in self.sistema.perfiles_familiares:
            raise ValueError(f"Perfil '{nombre_perfil}' no encontrado")
        
        perfil = self.sistema.perfiles_familiares[nombre_perfil]
        if 'preferencias' not in perfil:
            raise ValueError(f"Perfil '{nombre_perfil}' no tiene preferencias configuradas")
        
        # Ejecutar multi-perfil con solo este perfil
        resultados = self.ejecutar_multi_perfil([nombre_perfil])
        return resultados[nombre_perfil]
    
    def ejecutar_comparacion_todos_perfiles(self):
        """Ejecutar algoritmo genético para todos los perfiles por separado"""
        # Obtener perfiles con preferencias configuradas
        perfiles_configurados = [
            nombre for nombre, perfil in self.sistema.perfiles_familiares.items()
            if 'preferencias' in perfil
        ]
        
        if not perfiles_configurados:
            raise ValueError("No hay perfiles con preferencias configuradas")
        
        resultados = {}
        for nombre_perfil in perfiles_configurados:
            try:
                resultado = self.ejecutar_para_perfil(nombre_perfil)
                resultados[nombre_perfil] = resultado
            except Exception as e:
                print(f"Error ejecutando para perfil {nombre_perfil}: {e}")
                continue
        
        return resultados 