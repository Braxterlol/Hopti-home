import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

def configurar_perfil_individual(sistema, nombre_perfil, container):
    """Configurar preferencias para un perfil específico"""
    with container:
        perfil = sistema.perfiles_familiares[nombre_perfil]
        
        st.subheader(f"📋 {nombre_perfil}")
        st.markdown(f"**Composición:** {perfil['composicion']['adultos']} adultos, "
                   f"{perfil['composicion']['ninos']} niños, {perfil['composicion']['jovenes']} jóvenes")
        
        # Mostrar prioridades automáticas del perfil
        with st.expander("🎯 Ver Prioridades Automáticas del Perfil"):
            st.markdown("**Puntos de interés prioritarios según la composición familiar:**")
            prioridades = perfil['config']['prioridades']
            pesos = perfil['config']['pesos_distancia']
            
            for prioridad in prioridades:
                peso_porcentaje = pesos.get(prioridad, 0) * 100
                st.write(f"• **{prioridad.replace('_', ' ').title()}:** {peso_porcentaje:.1f}% de importancia")
        
        # Obtener preferencias existentes si las hay
        preferencias_existentes = perfil.get('preferencias', {})
        
        # Formulario de preferencias
        with st.form(f"form_preferencias_{nombre_perfil}"):
            st.markdown("🏠 **Preferencias de Vivienda**")
            
            # Configuración en columnas
            col1, col2 = st.columns(2)
            
            with col1:
                modalidad = st.selectbox(
                    "💰 Modalidad de vivienda:",
                    ["venta", "renta"],
                    index=0 if preferencias_existentes.get('modalidad', 'venta') == 'venta' else 1,
                    key=f"modalidad_{nombre_perfil}"
                )
                
                # MODIFICACIÓN 2: Ajustar validación de presupuesto según modalidad
                if modalidad == "venta":
                    presupuesto_min = 100000
                    presupuesto_max = 10000000
                    presupuesto_default = preferencias_existentes.get('presupuesto', 1500000)
                    presupuesto_step = 50000
                    presupuesto_label = "💵 Presupuesto ($):"
                else:  # renta
                    presupuesto_min = 1000  # Cambiado de 4000 a 1000 para mayor flexibilidad
                    presupuesto_max = 50000
                    presupuesto_default = preferencias_existentes.get('presupuesto', 8000)
                    presupuesto_step = 500
                    presupuesto_label = "💵 Presupuesto mensual ($):"
                
                presupuesto = st.number_input(
                    presupuesto_label,
                    min_value=presupuesto_min,
                    max_value=presupuesto_max,
                    value=min(max(presupuesto_default, presupuesto_min), presupuesto_max),
                    step=presupuesto_step,
                    key=f"presupuesto_{nombre_perfil}"
                )
                
                habitaciones_minimas = st.number_input(
                    "🛏️ Habitaciones mínimas:",
                    min_value=1, max_value=6,
                    value=preferencias_existentes.get('habitaciones_minimas', max(2, perfil['total_integrantes'])),
                    key=f"habitaciones_{nombre_perfil}"
                )
                
                area_minima = st.number_input(
                    "📐 Área mínima (m²):",
                    min_value=30, max_value=500,
                    value=preferencias_existentes.get('area_minima', max(60, perfil['total_integrantes'] * 25)),
                    key=f"area_{nombre_perfil}"
                )
            
            with col2:
                # Obtener ciudades disponibles del catálogo
                ciudades_disponibles = sistema.catalogo['ciudad'].unique().tolist()
                ciudad_default = preferencias_existentes.get('ciudad_preferida', ciudades_disponibles[0])
                ciudad_preferida = st.selectbox(
                    "🌍 Ciudad preferida:",
                    ciudades_disponibles,
                    index=ciudades_disponibles.index(ciudad_default) if ciudad_default in ciudades_disponibles else 0,
                    key=f"ciudad_{nombre_perfil}"
                )
                
                tipo_vivienda_opciones = ["Casa", "Departamento", "Cualquiera"]
                tipo_default = preferencias_existentes.get('tipo_vivienda_preferido', 'Cualquiera')
                tipo_vivienda_preferido = st.selectbox(
                    "🏠 Tipo de vivienda:",
                    tipo_vivienda_opciones,
                    index=tipo_vivienda_opciones.index(tipo_default) if tipo_default in tipo_vivienda_opciones else 2,
                    key=f"tipo_{nombre_perfil}"
                )
                
                estacionamientos_minimos = st.number_input(
                    "🚗 Estacionamientos mínimos:",
                    min_value=0, max_value=3,
                    value=preferencias_existentes.get('estacionamientos_minimos', min(2, perfil['composicion']['adultos'])),
                    key=f"estacionamientos_{nombre_perfil}"
                )
                
                antiguedad_maxima = st.number_input(
                    "📅 Antigüedad máxima (años):",
                    min_value=0, max_value=50,
                    value=preferencias_existentes.get('antiguedad_maxima', 15),
                    key=f"antiguedad_{nombre_perfil}"
                )
            
            # Botón para guardar preferencias
            submitted_pref = st.form_submit_button(f"💾 Guardar Preferencias para {nombre_perfil}")
            
            if submitted_pref:
                preferencias = {
                    'modalidad': modalidad,
                    'presupuesto': presupuesto,
                    'habitaciones_minimas': habitaciones_minimas,
                    'area_minima': area_minima,
                    'ciudad_preferida': ciudad_preferida,
                    'tipo_vivienda_preferido': tipo_vivienda_preferido,
                    'estacionamientos_minimos': estacionamientos_minimos,
                    'antiguedad_maxima': antiguedad_maxima
                }
                
                if sistema.establecer_preferencias_familiares(nombre_perfil, preferencias):
                    st.success(f"✅ Preferencias guardadas para {nombre_perfil}")
                    st.rerun()
                else:
                    st.error("❌ Error al guardar las preferencias")
        
        # Mostrar preferencias actuales si existen
        if 'preferencias' in perfil:
            with st.expander(f"📋 Ver Preferencias Actuales de {nombre_perfil}"):
                pref = perfil['preferencias']
                st.write(f"**Modalidad:** {pref['modalidad'].title()}")
                st.write(f"**Presupuesto:** ${pref['presupuesto']:,}")
                st.write(f"**Habitaciones mínimas:** {pref['habitaciones_minimas']}")
                st.write(f"**Área mínima:** {pref['area_minima']} m²")
                st.write(f"**Ciudad preferida:** {pref['ciudad_preferida']}")
                st.write(f"**Tipo de vivienda:** {pref['tipo_vivienda_preferido']}")


def mostrar_resumen_configuraciones(sistema):
    """Mostrar resumen de todas las configuraciones"""
    st.subheader("📊 Resumen de Configuraciones")
    
    perfiles_configurados = []
    perfiles_pendientes = []
    
    for nombre, perfil in sistema.perfiles_familiares.items():
        if 'preferencias' in perfil:
            perfiles_configurados.append(nombre)
        else:
            perfiles_pendientes.append(nombre)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if perfiles_configurados:
            st.success(f"✅ **{len(perfiles_configurados)} Perfil(es) Configurado(s):**")
            for nombre in perfiles_configurados:
                perfil = sistema.perfiles_familiares[nombre]
                pref = perfil['preferencias']
                st.write(f"• **{nombre}:** {pref['modalidad']} - ${pref['presupuesto']:,} - {pref['habitaciones_minimas']} hab")
    
    with col2:
        if perfiles_pendientes:
            st.warning(f"⚠️ **{len(perfiles_pendientes)} Perfil(es) Pendiente(s):**")
            for nombre in perfiles_pendientes:
                st.write(f"• {nombre}")
        elif perfiles_configurados:
            st.info("🎉 ¡Todos los perfiles están configurados!")


def mostrar_resultado_individual(resultado, sistema):
    """Mostrar resultado detallado para un perfil individual"""
    nombre_perfil = resultado['perfil']
    propiedades = resultado['propiedades']  # Ahora es una lista de 3 propiedades
    aptitud = resultado['aptitud_total']
    detalles = resultado['detalles_aptitud']  # Lista de 3 detalles
    gen_mejor_global = resultado.get('gen_mejor_global', None)
    
    with st.expander(f"📋 Resultado para {nombre_perfil} (Aptitud: {aptitud:.3f})"):
        st.markdown("### 🏠 Propiedades Recomendadas (Top 3 de la evolución)")
        
        # Tabla resumen de las 3 propiedades
        st.markdown("#### 📊 Tabla Resumen de Propiedades")
        datos_tabla = []
        for i, propiedad in enumerate(propiedades, 1):
            datos_tabla.append({
                'Opción': f"Opción {i}",
                'ID': propiedad.get('id_propiedad', ''),
                'Tipo': propiedad.get('tipo_vivienda', ''),
                'Modalidad': propiedad.get('modalidad', ''),
                'Precio': f"${propiedad.get('precio', 0):,}",
                'Habitaciones': propiedad.get('habitaciones', ''),
                'Baños': propiedad.get('banos', ''),
                'Área (m²)': propiedad.get('area_m2', ''),
                'Ciudad': propiedad.get('ciudad', ''),
                'Colonia': propiedad.get('colonia', ''),
                'Estacionamientos': propiedad.get('estacionamientos', ''),
                'Antigüedad (años)': propiedad.get('antiguedad_anos', ''),
                'Aptitud': f"{detalles[i-1].get('precio', 0):.3f}"
            })
        
        df_propiedades = pd.DataFrame(datos_tabla)
        st.dataframe(df_propiedades, use_container_width=True)
        
        # Detalles individuales de cada propiedad
        for i, (propiedad, detalle) in enumerate(zip(propiedades, detalles), 1):
            st.markdown(f"#### Opción {i}")
            col1, col2 = st.columns(2)
            with col1:
                caracteristicas = [
                    ("ID", propiedad.get('id_propiedad', '')),
                    ("Tipo", propiedad.get('tipo_vivienda', '')),
                    ("Modalidad", propiedad.get('modalidad', '')),
                    ("Precio", f"${propiedad.get('precio', 0):,}"),
                    ("Habitaciones", propiedad.get('habitaciones', '')),
                    ("Baños", propiedad.get('banos', '')),
                    ("Área", f"{propiedad.get('area_m2', '')} m²"),
                    ("Ciudad", propiedad.get('ciudad', '')),
                    ("Colonia", propiedad.get('colonia', '')),
                    ("Estacionamientos", propiedad.get('estacionamientos', '')),
                    ("Servicios incluidos", propiedad.get('servicios_incluidos', '')),
                    ("Piso", propiedad.get('piso', '')),
                    ("Antigüedad (años)", propiedad.get('antiguedad_anos', '')),
                    ("Dirección", propiedad.get('direccion', '')),
                ]
                for nombre, valor in caracteristicas:
                    st.write(f"**{nombre}:** {valor}")
            with col2:
                st.markdown("### 📈 Aptitud por Criterio")
                criterios = ['precio', 'habitaciones', 'area', 'ubicacion', 'distancias']
                valores = [detalle[criterio] for criterio in criterios]
                fig, ax = plt.subplots(figsize=(8, 5))
                bars = ax.barh(criterios, valores, color=['#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#1f77b4'])
                ax.set_xlabel('Aptitud')
                ax.set_title(f'Aptitud por Criterio - {nombre_perfil} (Opción {i})')
                ax.set_xlim(0, 1)
                for j, (criterio, valor) in enumerate(zip(criterios, valores)):
                    ax.text(valor + 0.01, j, f'{valor:.3f}', va='center')
                plt.tight_layout()
                st.pyplot(fig)
                plt.close()
            
            perfil = sistema.perfiles_familiares[nombre_perfil]
            if 'config' in perfil:
                st.markdown("### 🗺️ Distancias a Puntos de Interés Relevantes")
                prioridades = perfil['config']['prioridades']
                cols_dist = st.columns(3)
                for k, punto in enumerate(prioridades[:9]):
                    col_idx = k % 3
                    col_distancia = f'dist_{punto}'
                    if col_distancia in propiedad.index and not pd.isna(propiedad[col_distancia]):
                        with cols_dist[col_idx]:
                            distancia = propiedad[col_distancia]
                            if distancia <= 2:
                                color = "🟢"
                            elif distancia <= 5:
                                color = "🟡"
                            else:
                                color = "🔴"
                            st.write(f"{color} **{punto.replace('_', ' ').title()}:** {distancia} km")
        
        # Información sobre la ejecución
        if gen_mejor_global is not None:
            st.info(f"🔝 Máxima compatibilidad alcanzada: {aptitud:.3f} (Generación {gen_mejor_global+1})")


def mostrar_comparacion_perfiles(resultados, sistema):
    """Mostrar comparación entre todos los perfiles"""
    if len(resultados) < 2:
        st.info("Se necesitan al menos 2 perfiles para mostrar comparación")
        return
    
    # Tabla comparativa
    st.markdown("### 📊 Tabla Comparativa")
    datos_comparacion = []
    for nombre_perfil, resultado in resultados.items():
        propiedades = resultado['propiedades']
        aptitud = resultado['aptitud_total']
        datos_comparacion.append({
            'Perfil': nombre_perfil,
            'Aptitud Total': f"{aptitud:.3f}",
            # Propiedad 1
            'ID 1': propiedades[0]['id_propiedad'],
            'Tipo 1': propiedades[0]['tipo_vivienda'],
            'Precio 1': f"${propiedades[0]['precio']:,}",
            'Habitaciones 1': propiedades[0]['habitaciones'],
            'Área 1': propiedades[0]['area_m2'],
            'Ciudad 1': propiedades[0]['ciudad'],
            'Colonia 1': propiedades[0]['colonia'],
            'Dirección 1': propiedades[0]['direccion'],
            # Propiedad 2
            'ID 2': propiedades[1]['id_propiedad'],
            'Tipo 2': propiedades[1]['tipo_vivienda'],
            'Precio 2': f"${propiedades[1]['precio']:,}",
            'Habitaciones 2': propiedades[1]['habitaciones'],
            'Área 2': propiedades[1]['area_m2'],
            'Ciudad 2': propiedades[1]['ciudad'],
            'Colonia 2': propiedades[1]['colonia'],
            'Dirección 2': propiedades[1]['direccion'],
            # Propiedad 3
            'ID 3': propiedades[2]['id_propiedad'],
            'Tipo 3': propiedades[2]['tipo_vivienda'],
            'Precio 3': f"${propiedades[2]['precio']:,}",
            'Habitaciones 3': propiedades[2]['habitaciones'],
            'Área 3': propiedades[2]['area_m2'],
            'Ciudad 3': propiedades[2]['ciudad'],
            'Colonia 3': propiedades[2]['colonia'],
            'Dirección 3': propiedades[2]['direccion'],
        })
    df_comparacion = pd.DataFrame(datos_comparacion)
    st.dataframe(df_comparacion, use_container_width=True)
    
    # Gráfico comparativo de aptitudes
    st.markdown("### 📊 Comparación de Aptitudes por Criterio")
    perfiles = list(resultados.keys())
    criterios = ['precio', 'habitaciones', 'area', 'ubicacion', 'distancias']
    # Crear matriz de datos
    matriz_aptitudes = []
    for criterio in criterios:
        fila = []
        for perfil in perfiles:
            detalles = resultados[perfil]['detalles_aptitud']  # lista de 3 diccionarios
            aptitud_criterio = np.mean([d[criterio] for d in detalles])
            fila.append(aptitud_criterio)
        matriz_aptitudes.append(fila)
    # Gráfico de barras agrupadas
    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(criterios))
    width = 0.8 / len(perfiles)
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    for i, perfil in enumerate(perfiles):
        valores = [matriz_aptitudes[j][i] for j in range(len(criterios))]
        offset = (i - len(perfiles)/2 + 0.5) * width
        bars = ax.bar(x + offset, valores, width, label=perfil, 
                     color=colors[i % len(colors)], alpha=0.8)
        # Agregar valores en las barras
        for j, valor in enumerate(valores):
            ax.text(x[j] + offset, valor + 0.01, f'{valor:.2f}', 
                   ha='center', va='bottom', fontsize=8)
    ax.set_xlabel('Criterios')
    ax.set_ylabel('Aptitud')
    ax.set_title('Comparación de Aptitudes por Criterio')
    ax.set_xticks(x)
    ax.set_xticklabels([c.title() for c in criterios])
    ax.legend()
    ax.set_ylim(0, 1.1)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
    
    # NUEVA GRÁFICA UNIFICADA DE EVOLUCIÓN
    st.markdown("### 📈 Evolución Unificada del Algoritmo Genético")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    
    # Gráfica 1: Mejor fitness por perfil
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    for i, (nombre_perfil, resultado) in enumerate(resultados.items()):
        historial = resultado.get('historial', {})
        if historial and 'mejor' in historial:
            generaciones = range(len(historial['mejor']))
            ax1.plot(generaciones, historial['mejor'], 
                    color=colors[i % len(colors)], 
                    linewidth=2, 
                    label=f'{nombre_perfil} (Máx: {max(historial["mejor"]):.3f})',
                    alpha=0.8)
            
            # Marcar el mejor global
            mejor_global = historial.get('mejor_global', None)
            gen_mejor_global = historial.get('gen_mejor_global', None)
            if mejor_global is not None and gen_mejor_global is not None:
                ax1.scatter([gen_mejor_global], [mejor_global], 
                           color=colors[i % len(colors)], s=100, zorder=5, alpha=0.8)
    
    ax1.set_xlabel('Generación')
    ax1.set_ylabel('Mejor Aptitud')
    ax1.set_title('Evolución del Mejor Fitness por Perfil')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(0, 1.1)
    
    # Gráfica 2: Promedio de fitness por perfil
    for i, (nombre_perfil, resultado) in enumerate(resultados.items()):
        historial = resultado.get('historial', {})
        if historial and 'promedio' in historial:
            generaciones = range(len(historial['promedio']))
            ax2.plot(generaciones, historial['promedio'], 
                    color=colors[i % len(colors)], 
                    linewidth=1.5, 
                    label=f'{nombre_perfil} (Prom: {np.mean(historial["promedio"]):.3f})',
                    alpha=0.7)
    
    ax2.set_xlabel('Generación')
    ax2.set_ylabel('Aptitud Promedio')
    ax2.set_title('Evolución del Fitness Promedio por Perfil')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, 1.1)
    
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
    
    # Análisis de convergencia
    st.markdown("### 🔍 Análisis de Convergencia")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📊 Estadísticas de Convergencia:**")
        for nombre_perfil, resultado in resultados.items():
            historial = resultado.get('historial', {})
            if historial and 'mejor' in historial:
                mejor_final = max(historial['mejor'])
                mejor_inicial = historial['mejor'][0]
                mejora = ((mejor_final - mejor_inicial) / mejor_inicial) * 100
                st.write(f"**{nombre_perfil}:**")
                st.write(f"  - Mejor inicial: {mejor_inicial:.3f}")
                st.write(f"  - Mejor final: {mejor_final:.3f}")
                st.write(f"  - Mejora: {mejora:.1f}%")
    
    with col2:
        st.markdown("**🎯 Recomendaciones para Mejorar Convergencia:**")
        st.write("• Aumentar población inicial")
        st.write("• Reducir probabilidad de mutación")
        st.write("• Aumentar número de generaciones")
        st.write("• Ajustar pesos de criterios")
    
    # Ranking final
    st.markdown("### 🏆 Ranking Final")
    ranking = sorted(resultados.items(), key=lambda x: x[1]['aptitud_total'], reverse=True)
    for i, (nombre_perfil, resultado) in enumerate(ranking, 1):
        aptitud = resultado['aptitud_total']
        propiedades = resultado['propiedades'] # Ahora es una lista de 3 propiedades
        # Emoji según posición
        if i == 1:
            emoji = "🥇"
        elif i == 2:
            emoji = "🥈"
        elif i == 3:
            emoji = "🥉"
        else:
            emoji = f"{i}º"
        st.markdown(f"**{emoji} {nombre_perfil}** - Aptitud: {aptitud:.3f}")
        for j, prop in enumerate(propiedades, 1):
            st.markdown(f"""
            - **Opción {j}:** {prop['id_propiedad']} - {prop['tipo_vivienda']}  
              Precio: ${prop['precio']:,}  
              Habitaciones: {prop['habitaciones']}  
              Área: {prop['area_m2']} m²  
              Ciudad: {prop['ciudad']}  
              Colonia: {prop['colonia']}  
              Dirección: {prop['direccion']}
            """) 