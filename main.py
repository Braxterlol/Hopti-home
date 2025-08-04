import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns

# Importar módulos personalizados
from models import HogarOptimalDinamico
from genetic_algorithm import GeneticAlgorithm
from ui_components import (
    configurar_perfil_individual,
    mostrar_resumen_configuraciones,
    mostrar_resultado_individual,
    mostrar_comparacion_perfiles
)

def main():
    st.set_page_config(
        page_title="HOGAR OPTIMAL - Sistema Multi-Perfil",
        page_icon="🏠",
        layout="wide"
    )
    
    st.title("🏠 HOGAR OPTIMAL - Sistema Multi-Perfil")
    st.markdown("### Sistema Inteligente con Gestión de Múltiples Perfiles Familiares")
    
    # Sidebar para configuración
    st.sidebar.title("Configuración del Sistema")
    
    # Configuración del archivo CSV
    st.sidebar.subheader("Archivo de Datos")
    ruta_csv = st.sidebar.text_input("Ruta del archivo CSV:", value="catalogo_inmobiliario_tuxtla.csv")
    
    # Parámetros del algoritmo genético - MEJORADOS PARA CONVERGENCIA
    st.sidebar.subheader("Parámetros del Algoritmo Genético")
    poblacion_inicial = st.sidebar.slider("Población Inicial:", 20, 100, 40)  # Aumentado
    poblacion_maxima = st.sidebar.slider("Población Máxima:", 30, 150, 80)   # Aumentado
    prob_cruza = st.sidebar.slider("Probabilidad de Cruza:", 0.0, 1.0, 0.85) # Aumentado
    prob_mutacion_ind = st.sidebar.slider("Prob. Mutación Individuo:", 0.0, 1.0, 0.15) # Reducido
    prob_mutacion_gen = st.sidebar.slider("Prob. Mutación Gen:", 0.0, 1.0, 0.05) # Reducido
    generaciones = st.sidebar.slider("Generaciones:", 20, 200, 80)  # Aumentado
    
    # Información sobre mejoras
    with st.sidebar.expander("ℹ️ Mejoras de Convergencia"):
        st.markdown("""
        **Nuevas características:**
        - ✅ Selección por torneo (más estable)
        - ✅ Elitismo (preserva mejores)
        - ✅ Mutación inteligente
        - ✅ **Ejecución completa de generaciones**
        - ✅ Parámetros optimizados
        - ✅ **NUEVO: Optimización multi-perfil simultánea**
        
        **Nota:** El algoritmo ejecuta todas las generaciones configuradas para garantizar convergencia completa.
        """)
    
    # Inicializar sistema si no existe
    if 'sistema' not in st.session_state:
        sistema = HogarOptimalDinamico(
            ruta_csv=ruta_csv,
            poblacion_inicial=poblacion_inicial,
            poblacion_maxima=poblacion_maxima,
            prob_cruza=prob_cruza,
            prob_mutacion_ind=prob_mutacion_ind,
            prob_mutacion_gen=prob_mutacion_gen,
            generaciones=generaciones
        )
        st.session_state.sistema = sistema
    else:
        sistema = st.session_state.sistema
    
    # Inicializar algoritmo genético
    if 'genetic_algorithm' not in st.session_state:
        st.session_state.genetic_algorithm = GeneticAlgorithm(sistema)
    
    genetic_algorithm = st.session_state.genetic_algorithm
    
    # Crear pestañas principales
    tab1, tab2, tab3 = st.tabs(["Crear Perfiles Familiares", "Configurar Preferencias", "Ejecutar y Resultados"])
    
    # Pestaña 1: Crear Perfiles Familiares
    with tab1:
        st.header("👨‍👩‍👧‍👦 Crear y Gestionar Perfiles Familiares")
        
        st.markdown("""
        Crea hasta **3 perfiles familiares diferentes** para comparar opciones de vivienda según diferentes composiciones familiares.
        """)
        
        # Mostrar perfiles existentes
        if sistema.perfiles_familiares:
            st.subheader("📋 Perfiles Creados")
            
            cols_perfiles = st.columns(min(3, len(sistema.perfiles_familiares)))
            
            for i, (nombre, perfil) in enumerate(sistema.perfiles_familiares.items()):
                with cols_perfiles[i % len(cols_perfiles)]:
                    with st.container():
                        st.markdown(f"**🏠 {nombre}**")
                        composicion = perfil['composicion']
                        st.write(f"👨‍👩 Adultos: {composicion['adultos']}")
                        st.write(f"👶 Niños: {composicion['ninos']}")
                        st.write(f"👦 Jóvenes: {composicion['jovenes']}")
                        st.write(f"**Total:** {perfil['total_integrantes']} integrantes")
                        
                        # Indicador si tiene preferencias configuradas
                        if 'preferencias' in perfil:
                            st.success("✅ Preferencias configuradas")
                        else:
                            st.warning("⚠️ Pendiente configurar preferencias")
                        
                        # Mostrar las top 3 prioridades
                        prioridades = perfil['config']['prioridades'][:3]
                        if prioridades:
                            st.write("**Top prioridades:**")
                            for j, prioridad in enumerate(prioridades, 1):
                                st.write(f"  {j}. {prioridad.replace('_', ' ').title()}")
                        
                        # Botón para eliminar perfil
                        if st.button(f"🗑️ Eliminar", key=f"eliminar_{nombre}"):
                            del sistema.perfiles_familiares[nombre]
                            if sistema.perfil_activo == nombre:
                                sistema.perfil_activo = None
                            st.rerun()
        
        st.divider()
        
        # Formulario para crear nuevo perfil
        st.subheader("➕ Crear Nuevo Perfil Familiar")
        
        if len(sistema.perfiles_familiares) >= 3:
            st.warning("⚠️ Ya tienes 3 perfiles creados. Elimina alguno para crear uno nuevo.")
        else:
            with st.form("form_nuevo_perfil"):
                # Nombre del perfil
                nombre_perfil = st.text_input(
                    "Nombre del perfil:",
                    placeholder="Ej: Familia García, Los Martinez, etc."
                )
                
                # Composición familiar
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    num_adultos = st.number_input(
                        "👨‍👩 Número de adultos:",
                        min_value=1, max_value=4, value=2
                    )
                
                with col2:
                    num_ninos = st.number_input(
                        "👶 Número de niños (0-12 años):",
                        min_value=0, max_value=5, value=0
                    )
                
                with col3:
                    num_jovenes = st.number_input(
                        "👦 Número de jóvenes (13-18 años):",
                        min_value=0, max_value=3, value=0
                    )
                
                # Botón para crear perfil
                submitted = st.form_submit_button("🎯 Crear Perfil Familiar")
                
                if submitted:
                    if nombre_perfil and nombre_perfil not in sistema.perfiles_familiares:
                        if num_adultos + num_ninos + num_jovenes > 0:
                            perfil_creado = sistema.crear_perfil_familiar(
                                nombre_perfil, num_adultos, num_ninos, num_jovenes
                            )
                            st.success(f"✅ Perfil '{nombre_perfil}' creado exitosamente!")
                            st.rerun()
                        else:
                            st.error("⚠️ Debe haber al menos 1 integrante en la familia")
                    elif not nombre_perfil:
                        st.error("⚠️ Por favor ingresa un nombre para el perfil")
                    else:
                        st.error("⚠️ Ya existe un perfil con ese nombre")

    # Pestaña 2: Configurar Preferencias
    with tab2:
        st.header("⚙️ Configurar Preferencias de Vivienda")
        
        if not sistema.perfiles_familiares:
            st.warning("⚠️ Primero crea al menos un perfil familiar en la pestaña anterior")
        else:
            st.markdown("### 🎯 Configuración para Todos los Perfiles")
            st.markdown("Configura las preferencias de vivienda para cada perfil familiar creado.")
            
            # Configurar cada perfil en pestañas separadas
            nombres_perfiles = list(sistema.perfiles_familiares.keys())
            
            if len(nombres_perfiles) == 1:
                # Si solo hay un perfil, mostrar directamente
                perfil_tabs = [nombres_perfiles[0]]
                tab_actual = st.container()
                configurar_perfil_individual(sistema, nombres_perfiles[0], tab_actual)
            else:
                # Si hay múltiples perfiles, crear sub-pestañas
                perfil_tabs = st.tabs([f"👨‍👩‍👧‍👦 {nombre}" for nombre in nombres_perfiles])
                
                for i, nombre_perfil in enumerate(nombres_perfiles):
                    with perfil_tabs[i]:
                        configurar_perfil_individual(sistema, nombre_perfil, st.container())
            
            # Mostrar resumen de configuraciones
            st.divider()
            mostrar_resumen_configuraciones(sistema)

    # Pestaña 3: Ejecutar y Resultados
    with tab3:
        st.header("🚀 Ejecutar Búsqueda y Ver Resultados")
        
        # Verificar si hay perfiles con preferencias
        perfiles_con_preferencias = [
            nombre for nombre, perfil in sistema.perfiles_familiares.items()
            if 'preferencias' in perfil
        ]
        
        if not perfiles_con_preferencias:
            st.warning("⚠️ No hay perfiles con preferencias configuradas. "
                      "Configura al menos un perfil en la pestaña anterior.")
        else:
            st.success(f"✅ {len(perfiles_con_preferencias)} perfil(es) listo(s) para ejecutar")
            
            # Mostrar perfiles listos
            with st.expander("📋 Ver Perfiles Listos para Ejecutar"):
                for nombre in perfiles_con_preferencias:
                    perfil = sistema.perfiles_familiares[nombre]
                    pref = perfil['preferencias']
                    st.write(f"**{nombre}:** {pref['modalidad']} - ${pref['presupuesto']:,} - "
                            f"{pref['habitaciones_minimas']} hab - {pref['area_minima']}m²")
            
            st.divider()
            
            # Opciones de ejecución
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.subheader("🎯 Ejecución Individual")
                perfil_individual = st.selectbox(
                    "Selecciona perfil:",
                    perfiles_con_preferencias,
                    key="selector_individual"
                )
                
                if st.button("🔍 Ejecutar para este perfil", type="primary"):
                    with st.spinner(f"Ejecutando algoritmo para {perfil_individual}..."):
                        resultado = genetic_algorithm.ejecutar_para_perfil(perfil_individual)
                        st.session_state[f'resultado_{perfil_individual}'] = resultado
                        st.success(f"✅ Búsqueda completada para {perfil_individual}")
            
            with col2:
                st.subheader("🔄 Ejecución Separada")
                st.markdown("Ejecutar cada perfil por separado")
                
                perfiles_listos = len(perfiles_con_preferencias)
                if perfiles_listos > 1:
                    st.info(f"Se ejecutará para {perfiles_listos} perfiles: {', '.join(perfiles_con_preferencias)}")
                elif perfiles_listos == 1:
                    st.info(f"Solo hay 1 perfil configurado: {perfiles_con_preferencias[0]}")
                
                if st.button("🔍 Ejecutar Separadamente", type="secondary"):
                    with st.spinner("Ejecutando algoritmos para todos los perfiles..."):
                        resultados = genetic_algorithm.ejecutar_comparacion_todos_perfiles()
                        st.session_state['resultados_comparativos'] = resultados
                        
                        # Mostrar mensaje de éxito con formato mejorado
                        st.success(f"✅ Búsqueda completada para {len(resultados)} perfil(es)")
                        
                        # Mostrar resumen rápido
                        st.markdown("**🎯 Resumen de Resultados:**")
                        for nombre, resultado in resultados.items():
                            propiedad = resultado['propiedades'] # Ahora es una lista de 3 propiedades
                            aptitud = resultado['aptitud_total']
                            st.write(f"• **{nombre}:** {propiedad[0]['id_propiedad']}, {propiedad[1]['id_propiedad']}, {propiedad[2]['id_propiedad']} (Aptitud: {aptitud:.3f})")
            
            with col3:
                st.subheader("🚀 Ejecución Unificada")
                st.markdown("**NUEVO:** Optimizar todos los perfiles simultáneamente")
                
                if len(perfiles_con_preferencias) > 1:
                    st.info(f"Optimización multi-objetivo para {len(perfiles_con_preferencias)} perfiles")
                    st.markdown("**Ventajas:**")
                    st.markdown("• Una sola ejecución")
                    st.markdown("• Fitness combinado")
                    st.markdown("• Mejor convergencia")
                else:
                    st.info("Se necesita más de 1 perfil para optimización multi-objetivo")
                
                if st.button("🚀 Ejecutar Unificada", type="primary", disabled=len(perfiles_con_preferencias) <= 1):
                    with st.spinner("Ejecutando optimización multi-objetivo..."):
                        resultados = genetic_algorithm.ejecutar_multi_perfil(perfiles_con_preferencias)
                        st.session_state['resultados_multi_perfil'] = resultados
                        
                        # Mostrar mensaje de éxito
                        st.success(f"✅ Optimización multi-objetivo completada para {len(perfiles_con_preferencias)} perfil(es)")
                        
                        # Mostrar resumen rápido
                        st.markdown("**🎯 Resumen de Resultados Multi-Objetivo:**")
                        for nombre in perfiles_con_preferencias:
                            if nombre in resultados:
                                resultado = resultados[nombre]
                                propiedad = resultado['propiedades']
                                aptitud = resultado['aptitud_total']
                                st.write(f"• **{nombre}:** {propiedad[0]['id_propiedad']}, {propiedad[1]['id_propiedad']}, {propiedad[2]['id_propiedad']} (Aptitud: {aptitud:.3f})")

            
            st.divider()
            
            # Mostrar resultados individuales
            st.subheader("📊 Resultados por Perfil")
            
            for nombre_perfil in perfiles_con_preferencias:
                if f'resultado_{nombre_perfil}' in st.session_state:
                    resultado = st.session_state[f'resultado_{nombre_perfil}']
                    mostrar_resultado_individual(resultado, sistema)
            
            # Mostrar comparación si existe
            if 'resultados_comparativos' in st.session_state:
                st.divider()
                st.subheader("🔍 Comparación entre Perfiles (Ejecución Separada)")
                mostrar_comparacion_perfiles(st.session_state['resultados_comparativos'], sistema)
            
            # Mostrar resultados multi-perfil si existe
            if 'resultados_multi_perfil' in st.session_state:
                st.divider()
                st.subheader("🚀 Resultados de Optimización Multi-Objetivo")
                
                # Mostrar gráfica de evolución combinada
                resultados_multi = st.session_state['resultados_multi_perfil']
                if '_combinado' in resultados_multi:
                    historial_combinado = resultados_multi['_combinado']['historial']
                    
                    st.markdown("### 📈 Evolución del Fitness")
                    fig, ax = plt.subplots(figsize=(12, 6))
                    generaciones = range(len(historial_combinado['mejor']))
                    ax.plot(generaciones, historial_combinado['mejor'], 'g-', label='Mejor fitness', linewidth=3)
                    ax.plot(generaciones, historial_combinado['promedio'], 'b-', label='Promedio fitness', linewidth=2)
                    ax.plot(generaciones, historial_combinado['peor'], 'r-', label='Peor fitness', linewidth=1)
                    
                    ax.set_xlabel('Generación')
                    ax.set_ylabel('Fitness Combinado')
                    ax.set_title('Evolución del Algoritmo Genético Multi-Objetivo')
                    ax.legend()
                    ax.grid(True, alpha=0.3)
                    ax.set_ylim(0, 1.1)
                    plt.tight_layout()
                    st.pyplot(fig)
                    plt.close()
                    
                    # Mostrar estadísticas
                    mejor_final = max(historial_combinado['mejor'])
                    mejor_inicial = historial_combinado['mejor'][0]
                    mejora = ((mejor_final - mejor_inicial) / mejor_inicial) * 100
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Mejor Fitness Final", f"{mejor_final:.3f}")
                    with col2:
                        st.metric("Mejora Total", f"{mejora:.1f}%")
                    with col3:
                        st.metric("Generaciones", len(historial_combinado['mejor']))
                
                # Mostrar resultados por perfil
                for nombre_perfil in perfiles_con_preferencias:
                    if nombre_perfil in resultados_multi:
                        resultado = resultados_multi[nombre_perfil]
                        mostrar_resultado_individual(resultado, sistema)

if __name__ == "__main__":
    main() 