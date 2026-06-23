import streamlit as st
import sympy as sp
import numpy as np
import matplotlib.pyplot as plt
import re
from io import BytesIO
from datetime import datetime
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image
)

from reportlab.lib.styles import getSampleStyleSheet
# Configuración de página
st.set_page_config(
    page_title="Calculadora Matemática",
    page_icon="",
    layout="wide"
)

# Variable simbólica
x = sp.Symbol('x')

def validar_funcion(funcion):
    """
    Valida la función ingresada por el usuario.
    """

    # Solo caracteres permitidos
    if not re.match(r'^[0-9a-zA-Z+\-*/().\s^]+$', funcion):
        raise ValueError(
            "La expresión contiene caracteres no permitidos."
        )

    # Limitar longitud de números
    for numero in re.findall(r'\d+', funcion):
        if len(numero) > 10:
            raise ValueError(
                "No se permiten números con más de 10 dígitos."
            )

    try:
        expr = sp.sympify(funcion)

    except:
        raise ValueError(
            "La expresión matemática no es válida."
        )

    # Debe contener la variable x
    if x not in expr.free_symbols:
        raise ValueError(
            "La función debe contener la variable x."
        )

    return expr

def latex_a_imagen(latex_str):

    buffer = BytesIO()

    fig = plt.figure(figsize=(6,1))

    fig.text(
        0.05,
        0.5,
        f"${latex_str}$",
        fontsize=18
    )

    plt.axis('off')

    fig.savefig(
        buffer,
        format='png',
        bbox_inches='tight',
        transparent=True
    )

    plt.close(fig)

    buffer.seek(0)

    return buffer
def generar_reporte_pdf(
        titulo,
        resultado,
        latex_funcion,
        latex_resultado,
        fig):

    pdf_buffer = BytesIO()

    doc = SimpleDocTemplate(pdf_buffer)

    styles = getSampleStyleSheet()

    elementos = []
    
    elementos.append(
        Paragraph(titulo, styles["Title"])
    )

    elementos.append(
        Spacer(1,20)
    )

    elementos.append(
        Paragraph(
            "Función:",
            styles["Heading2"]
        )
    )

    img_funcion = latex_a_imagen(
        latex_funcion
    )

    elementos.append(
        Image(
            img_funcion,
            width=250,
            height=50
        )
    )

    elementos.append(
        Spacer(1,20)
    )

    elementos.append(
        Paragraph(
            "Resultado:",
            styles["Heading2"]
        )
    )

    img_resultado = latex_a_imagen(
        latex_resultado
    )

    elementos.append(
        Image(
            img_resultado,
            width=250,
            height=50
        )
    )

    elementos.append(
        Spacer(1,20)
    )

    grafico = BytesIO()

    fig.savefig(
        grafico,
        format='png',
        bbox_inches='tight'
    )

    grafico.seek(0)

    elementos.append(
        Paragraph(
            "Gráfico",
            styles["Heading2"]
        )
    )

    elementos.append(
        Image(
            grafico,
            width=450,
            height=250
        )
    )

    elementos.append(
        Spacer(1,20)
    )

    doc.build(elementos)

    pdf_buffer.seek(0)

    return pdf_buffer

# Sidebar
st.sidebar.title("Calculadora Matemática")

opcion = st.sidebar.radio(
    "Menú",
    ["Inicio", 
     "Funciones", 
     "Derivadas", 
     "Integrales Definidas"]
)

if opcion == "Inicio":

    st.title("FUNCIONES, DERIVADAS E INTEGRALES DEFINIDAS")

    st.write("Ingresa una función, calcula su derivada y la integral definida en un intervalo dado.")

    funcion_str = st.text_input(
        "Función f(x)",
        value="x*3 + 2*x*2 - 5*x + 1"
    )

    col1, col2 = st.columns(2)

    with col2:
        st.subheader("∫ Integral Definida")

        a = st.number_input("Límite inferior (a)", value=0)
        b = st.number_input("Límite superior (b)", value=2)

    calcular = st.button("CALCULAR", use_container_width=True)

    if calcular:
        try:
            f = validar_funcion(funcion_str)

            derivada = sp.diff(f, x)

            integral = sp.integrate(f, (x, a, b))

            with col1:
                st.subheader("Derivada")

                st.latex(
                    "f'(x)=" + sp.latex(derivada)
                )

                st.subheader("Función")

                st.latex(
                    "f(x)=" + sp.latex(f)
                )

            with col2:
                st.subheader("Integral Definida")

                st.latex(
                    r"\int_{" + str(a) + "}^{" + str(b) + "}"
                    + sp.latex(f)
                    + r"\,dx="
                    + sp.latex(integral)
                )

        except Exception as e:
            st.error(f"Error: {e}")

#-------------funciones------------

elif opcion == "Funciones":

    st.header("Funciones")

    funcion = st.text_input("Introduce una función", "x**2 + 3*x + 2")

    operacion = st.selectbox(
        "Selecciona la operación",
        [ "Derivar", "Integrar", "Factorizar", "Límite"]
    )

    if st.button("Resolver"):

        try:
            expr = validar_funcion(funcion)

            st.subheader("Función ingresada")
            st.latex(sp.latex(expr))

            # -------- DERIVAR --------
            if operacion == "Derivar":
                st.write("Derivada paso a paso (básico)")
                st.latex(rf"\frac{{d}}{{dx}}({sp.latex(expr)})")

                resultado = sp.diff(expr, x)
                st.latex(sp.latex(resultado))

            # -------- INTEGRAR --------
            elif operacion == "Integrar":
                st.write("Integral")
                st.latex(rf"\int {sp.latex(expr)} dx")

                resultado = sp.integrate(expr, x)
                st.latex(sp.latex(resultado) + " + C")

            # -------- FACTORIZAR --------
            elif operacion == "Factorizar":
                resultado = sp.factor(expr)
                st.latex(sp.latex(resultado))

            # -------- LIMITE --------
            elif operacion == "Límite":
                punto = st.number_input("Valor de x", value=0.0)

                resultado = sp.limit(expr, x, punto)

                st.latex(rf"\lim_{{x \to {punto}}} {sp.latex(expr)}")
                st.latex(sp.latex(resultado))

             # -------- GRAFICAR FUNCIÓN --------
            st.subheader("Gráfico de la función")

            f_num = sp.lambdify(x, expr, "numpy")

            x_vals = np.linspace(-10, 10, 400)
            y_vals = f_num(x_vals)

            fig, ax = plt.subplots(figsize=(8,4))
            ax.plot(x_vals, y_vals, label="f(x)")
            ax.axhline(0, color="black", linewidth=0.8)
            ax.axvline(0, color="black", linewidth=0.8)
            ax.grid(True)
            ax.legend()

            st.pyplot(fig) 
            
            pdf = generar_reporte_pdf(
               titulo=f"Operación: {operacion}",
               resultado=str(resultado),
               latex_funcion=sp.latex(expr),
               latex_resultado=sp.latex(resultado),
               fig=fig
               )

            st.download_button( "Descargar PDF",
               data=pdf,
               file_name="funciones.pdf",
               mime="application/pdf")

        except Exception as e:
            st.error(f"Error: {e}")

#-------------derivadas------------

elif opcion == "Derivadas":

    st.header("Derivadas")

    funcion = st.text_input("Introduce la función", "x**2 + 3*x + 2")

    x = sp.symbols('x')

    if st.button("Resolver derivada"):

        try:
            expr = validar_funcion(funcion)

            # =========================
            # PASO 1
            # =========================
            st.subheader("Paso 1: Función original")
            st.latex(f"f(x) = {sp.latex(expr)}")

            # =========================
            # PASO 2
            # =========================
            st.subheader("Paso 2: Definición de derivada")
            st.latex(r"f'(x) = \frac{d}{dx} f(x)")

            st.write("Aplicamos reglas de derivación.")

            # =========================
            # PASO 3
            # =========================
            st.subheader("Paso 3: Derivar la función")

            st.latex(
                rf"\frac{{d}}{{dx}}({sp.latex(expr)})"
            )

            derivada = sp.diff(expr, x)

            # =========================
            # PASO 4
            # =========================
            st.subheader("Paso 4: Resultado final")

            st.latex(f"f'(x) = {sp.latex(derivada)}")
            
            f_num = sp.lambdify(x, expr, "numpy")
            d_num = sp.lambdify(x, derivada, "numpy")

            x_vals = np.linspace(-10, 10, 400)

            fig, ax = plt.subplots(figsize=(8,4))

            ax.plot(
               x_vals,
               f_num(x_vals),
               label="f(x)")

            ax.plot(
               x_vals,
               d_num(x_vals),
               label="f'(x)")

            ax.grid(True)
            ax.legend()

            st.pyplot(fig)
            
            pdf = generar_reporte_pdf(
               titulo="Derivadas",
               resultado=str(derivada),
               latex_funcion=sp.latex(expr),
               latex_resultado=sp.latex(derivada),
               fig=fig
               )

            st.download_button( "Descargar PDF",
               data=pdf,
               file_name="derivada.pdf",
               mime="application/pdf")

        except Exception as e:
            st.error(f"Error: {e}")

#---------------integrales definidas------------

elif opcion == "Integrales Definidas":

    st.header("Integrales Definidas")

    funcion = st.text_input("Introduce la función", "x**2")

    x = sp.symbols('x')

    col1, col2 = st.columns(2)

    with col1:
    
       a = st.number_input("Límite inferior (a)", value=0)
    with col2:
       b = st.number_input("Límite superior (b)", value=5)

    if st.button("Resolver"):

        try:
            expr = validar_funcion(funcion)

            # =========================
            # PASO 1
            # =========================
            st.subheader("Paso 1: Identificar la función")
            st.latex(f"f(x) = {sp.latex(expr)}")

            # =========================
            # PASO 2
            # =========================
            st.subheader("Paso 2: Escribir la integral definida")
            st.latex(
                rf"\int_{{{a}}}^{{{b}}} {sp.latex(expr)}\,dx"
            )

            st.write(
                "Esto significa que vamos a calcular el área bajo la curva entre los límites dados."
            )

            # =========================
            # PASO 3
            # =========================
            st.subheader("Paso 3: Encontrar la primitiva (integral indefinida)")
            F = sp.integrate(expr, x)

            st.write("Primera antiderivada:")
            st.latex(f"F(x) = {sp.latex(F)}")

            # =========================
            # PASO 4
            # =========================
            st.subheader("Paso 4: Aplicar el Teorema Fundamental del Cálculo")

            st.latex(r"F(b) - F(a)")

            Fb = F.subs(x, b)
            Fa = F.subs(x, a)

            st.write("Evaluamos en los límites:")

            st.latex(f"F({b}) = {sp.latex(Fb)}")
            st.latex(f"F({a}) = {sp.latex(Fa)}")

            # =========================
            # PASO 5
            # =========================
            resultado = Fb - Fa

            st.subheader("Paso 5: Restar los valores")

            st.latex(f"{sp.latex(Fb)} - ({sp.latex(Fa)})")

            st.subheader("Resultado: ")

            st.success(resultado)

            st.latex(sp.latex(resultado))


            # =========================
            # GRAFICAR INTEGRAL
            # =========================

            st.subheader("Gráfico de la Integral")

            f_num = sp.lambdify(x, expr, "numpy")

            x_vals = np.linspace(min(a,b)-2, max(a,b)+2, 500)
            y_vals = f_num(x_vals) 

            fig, ax = plt.subplots(figsize=(8,4))

            ax.plot(x_vals, y_vals, color="blue", label="f(x)")

            # Área bajo la curva
            x_fill = np.linspace(a, b, 300)
            y_fill = f_num(x_fill)

            ax.fill_between(
                x_fill,
                y_fill,
                alpha=0.4,
                color="orange",
                label="Área integrada"
            )

            ax.axhline(0, color="black", linewidth=0.8)
            ax.axvline(0, color="black", linewidth=0.8)

            ax.grid(True)
            ax.legend()

            st.pyplot(fig)      
            
            pdf = generar_reporte_pdf(
               titulo="Integral Definida",
               resultado=str(resultado),
               latex_funcion=sp.latex(expr),
               latex_resultado=sp.latex(resultado),
               fig=fig)

            st.download_button("Descargar PDF",
               data=pdf,
               file_name="derivada.pdf",
               mime="application/pdf")

        except Exception as e:
            st.error(f"Error: {e}")
         