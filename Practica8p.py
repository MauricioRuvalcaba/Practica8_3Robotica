# -*- coding: utf-8 -*-
"""
Created on Fri Nov  7 19:56:26 2025

@author: maury
"""

# Importar las librerías necesarias
import cv2             # OpenCV para mostrar la gráfica como una imagen en tiempo real
import matplotlib.pyplot as plt # Matplotlib para generar la gráfica (el gráfico de barras)
import numpy as np     # NumPy para convertir la gráfica de Matplotlib a un array de OpenCV
import serial          # PySerial para la comunicación con el puerto serial (Arduino)
import json            # Para decodificar los mensajes en formato JSON

# Inicializa una lista vacía que almacenará los últimos valores del sensor
lista = []

# --- Configuración del Puerto Serial ---
# Abre la conexión serial, usando 'COM3' y una velocidad de 115200 baudios.
puerto = serial.Serial("COM3", 115200)

# Habilita el modo interactivo de Matplotlib, esencial para la actualización en tiempo real.
plt.ion()

# --- Bucle Principal de Lectura y Visualización ---
while True:
    try:
        # 1. Lectura y Decodificación de Datos
        # Lee una línea completa del puerto serial, la decodifica de bytes a string y elimina espacios.
        linea = puerto.readline().decode().strip()
        
        # Si la línea está vacía (por ejemplo, al inicio), salta la iteración.
        if not linea:
            continue
            
        # Convierte la cadena JSON en un objeto (diccionario) de Python.
        objeto = json.loads(linea)
        
        # Muestra el objeto recibido en la consola para depuración.
        print(objeto)
        
        # 2. Extracción y Almacenamiento del Valor
        # Extrae el valor del sensor usando la clave "Values".
        valor = objeto["Values"]
        
        # Agrega el nuevo valor a la lista de datos.
        lista.append(valor)
        
        # Mantiene la lista con un máximo de 5 elementos (ventana deslizante).
        if len(lista) > 5:
            lista.pop(0) # Elimina el valor más antiguo (el primero).
            
        # 3. Generación del Gráfico de Barras (Matplotlib)
        # Crea una nueva figura (figura) y un conjunto de ejes (ax).
        figura, ax = plt.subplots()
        
        # --- Gráfico de Barras ---
        # Crea el gráfico de barras.
        # - range(len(lista)) proporciona las posiciones X (0, 1, 2, ...) para cada barra.
        # - lista proporciona las alturas (valores Y) de cada barra.
        grafico = ax.bar(range(len(lista)), lista)
        
        # Establece el límite vertical (eje Y) fijo de 0 a 400.
        ax.set_ylim(0, 400)
        
        # El código comentado serviría para poner el número exacto del valor encima de cada barra.
        '''for graficos,lista in zip(graficos,lista):
            ax.text(graficos.get_x() + graficos.get_width() / 2, 
            lista + 1,
            str(lista), 
            ha='center', 
            va='bottom', 
            fontsize=10, 
            color='black')'''

        # Establece las etiquetas y el título del gráfico.
        ax.set_xlabel('Muestras Recientes (Índice)')
        ax.set_ylabel('Valores del Sensor')
        ax.set_title('Gráfico de Barras en Tiempo Real con OpenCV')
        
        # 4. Conversión y Visualización (OpenCV)
        # Dibuja la figura para que esté lista para la conversión.
        figura.canvas.draw()
        
        # Convierte el buffer de la gráfica a un array NumPy (formato RGBA).
        img = np.array(figura.canvas.buffer_rgba())
        
        # Convierte el espacio de color de RGBA a BGR (formato nativo de OpenCV).
        img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
        
        # Muestra la imagen (la gráfica de barras) en una ventana de OpenCV.
        cv2.imshow("Grafico de barras", img)
        
        # Procesa eventos de la ventana de OpenCV.
        cv2.waitKey(1)
        
        # Cierra la figura de Matplotlib para liberar la memoria después de cada iteración.
        plt.close(figura)

        # 5. Condición de Salida
        # Si se presiona la tecla 'q' dentro de la ventana de OpenCV, sale del bucle.
        if cv2.waitKey(25) & 0xFF == ord('q'):
            break    
            
    # --- Manejo de Errores ---
    # Captura errores si el formato JSON no es correcto.
    except json.JSONDecodeError:
            print("Error al decodificar JSON. Revise el formato enviado por Arduino.")
            
    # Captura cualquier otro error (ej. el puerto serial se desconecta).
    except Exception as e:
            print("Error inesperado:", e)
            break
            
# --- Cierre y Limpieza ---
# Cierra la conexión serial.
puerto.close()

# Cierra todas las ventanas de OpenCV.
cv2.destroyAllWindows()