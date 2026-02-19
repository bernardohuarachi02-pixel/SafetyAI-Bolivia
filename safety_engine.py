class MotorSeguridadIndustrial:
    def __init__(self):
        # Matriz completa de riesgos
        self.matriz_riesgos = {
            ("Baja", "Ligeramente Dañino"): "Riesgo Trivial",
            ("Baja", "Dañino"): "Riesgo Tolerable",
            ("Baja", "Extremadamente Dañino"): "Riesgo Moderado",
            ("Media", "Ligeramente Dañino"): "Riesgo Tolerable",
            ("Media", "Dañino"): "Riesgo Moderado",
            ("Media", "Extremadamente Dañino"): "Riesgo Importante",
            ("Alta", "Ligeramente Dañino"): "Riesgo Moderado",
            ("Alta", "Dañino"): "Riesgo Importante",
            ("Alta", "Extremadamente Dañino"): "Riesgo Intolerable"
        }

    def evaluar_riesgo_insht(self, probabilidad: str, consecuencia: str) -> dict:
        # 1. Obtener el nivel de riesgo
        key = (probabilidad, consecuencia)
        nivel = self.matriz_riesgos.get(key, "Datos no válidos")
        
        # 2. Definir acción y color según el nivel
        accion = ""
        color = ""

        if nivel == "Riesgo Intolerable":
            accion = "ALERTA CRÍTICA: Detener actividad inmediatamente. Prohibición de trabajo."
            color = "ROJO"
        elif nivel == "Riesgo Importante":
            accion = "URGENTE: No comenzar trabajo sin reducir riesgo."
            color = "NARANJA"
        elif nivel == "Riesgo Moderado":
            accion = "PLANIFICAR: Se deben implantar medidas en un periodo determinado."
            color = "AMARILLO"
        elif nivel == "Riesgo Tolerable":
            accion = "MONITORIZAR: No se necesita mejorar, pero se debe vigilar."
            color = "VERDE"
        elif nivel == "Riesgo Trivial":
            accion = "ACEPTABLE: No se requiere acción específica."
            color = "AZUL"
        else:
            accion = "Error en los datos seleccionados."
            color = "GRIS"

        # 3. Enviar TODO al HTML (Aquí estaba el fallo antes)
        return {
            "nivel_riesgo": nivel,
            "accion_requerida": accion,  # <-- Esto faltaba
            "color_alerta": color        # <-- Esto faltaba
        }
