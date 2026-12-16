import datetime
import io
import gspread
import streamlit as st
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

# ==============================================================================
# 1. CONFIGURACIÓN GENERAL Y CONEXIONES
# ==============================================================================
st.set_page_config(
    page_title="Reporte Interinstitucional - Prevención y Atención a la Violencia",
    page_icon="📋",
    layout="centered",
)

NOMBRE_SHEET = "Reporte_Instancias_2026"
ID_CARPETA_DRIVE = "1AfxB5TQSoedYwCbruHO63-Pdnt9q-xBk"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


import json
import os

@st.cache_resource
def obtener_credenciales():
    if os.path.exists("credenciales.json"):
        return Credentials.from_service_account_file(
            "credenciales.json", scopes=SCOPES
        )
    info = json.loads(st.secrets["gcp_json_completo"])
    return Credentials.from_service_account_info(info, scopes=SCOPES)


@st.cache_resource
def conectar_servicios():
    creds = obtener_credenciales()
    gc = gspread.authorize(creds)
    hoja = gc.open(NOMBRE_SHEET).sheet1
    drive_service = build("drive", "v3", credentials=creds)
    return hoja, drive_service


def subir_archivo_drive(drive_service, archivo_subido, nombre_destino):
    """Sube un archivo (PDF/Imagen) a la carpeta de Drive y devuelve su enlace."""
    media = MediaIoBaseUpload(
        io.BytesIO(archivo_subido.getvalue()),
        mimetype=archivo_subido.type,
        resumable=True,
    )
    metadata = {
        "name": nombre_destino,
        "parents": [ID_CARPETA_DRIVE],
    }
    archivo_creado = (
        drive_service.files()
        .create(body=metadata, media_body=media, fields="id, webViewLink")
        .execute()
    )
    return archivo_creado.get("webViewLink", "")


# ==============================================================================
# 2. CATÁLOGOS Y MATRIZ DE ASIGNACIÓN (54 COLUMNAS EXACTAS)
# ==============================================================================
HEADERS = [
    "Fecha_Registro",
    "Institución",
    "Correo",
    "Nombre_Responsable",
    "Cargo_Responsable",
    "Mes_Reportado",
    "Número de Mesas de Acercamiento de la Paz y El Bienestar realizadas con énfasis en violencia contra las mujeres.",
    "Número de mujeres atendidas dentro de las Mesas de Acercamiento de la Paz y El Bienestar realizadas con énfasis en violencia contra las mujeres.",
    "Municipios donde se realizaron las Mesas de Acercamiento de la Paz y El Bienestar realizadas con énfasis en violencia contra las mujeres.",
    "Número de personas adscritas a la institución.",
    "Número de personas adscritas a la institución capacitadas en prevención y atención de la violencia durante el mes a reportar.",
    "Describir el perfil académico y profesional del personal capacitado.",
    "Municipios donde opera el personal capacitado.",
    "Evidencias sobre capacitación del personal. (PDF o Imagen)",
    "Número de supervisiones realizadas a unidades de primer nivel.",
    "Municipios donde se realizaron las supervisiones a unidades de primer nivel.",
    "Número de supervisiones realizadas a unidades de segundo nivel.",
    "Municipios donde se realizaron las supervisiones a unidades de segundo nivel.",
    "Número de asistencias o acompañamientos técnicos en Redes Interinstitucionales de Atención a la Violencia (RIAV).",
    "Municipios en donde se asistió o se realizaron acompañamientos técnicos en Redes Interinstitucionales de Atención a la Violencia (RIAV)",
    "Número de municipios que cuentan con cobertura de Policía Violeta con atención 24/7.",
    "Evidencias de acciones de Fortalecimiento para la Atención",
    "Número de materiales de difusión distribuidos (o elaborados) para la campaña “Amor NO es violencia”.",
    "Número de acciones de difusión realizadas para la campaña “No estás sola, denuncia”.",
    "Número de acciones de difusión realizadas sobre prevención de la violencia.",
    "Número de acciones realizadas por el “Día Naranja”.",
    "Número de acciones realizadas para promover los derechos humanos de las mujeres.",
    "Número de acciones realizadas para promover la cultura del buen trato y la denuncia.",
    "Número de acciones realizadas para promover la identificación de conductas y niveles de violencia de acuerdo al Violentómetro.",
    "Número de acciones realizadas para promover otros temas relacionados a la prevención y atención a la violencia.",
    "Describir las acciones realizadas para promover otros temas relacionados a la prevención y atención a la violencia.",
    "Evidencias de acciones de Difusión y Promoción",
    "Número de reportes recibidos por posibles vulneraciones a los derechos de niñas.",
    "Número de reportes recibidos por posibles vulneraciones a los derechos de niños.",
    "Número de reportes recibidos por posibles vulneraciones a los derechos de mujeres adolescentes.",
    "Número de reportes recibidos por posibles vulneraciones a los derechos de hombres adolescentes.",
    "Número de carpetas de investigación iniciadas por vulneraciones a los derechos de niñas.",
    "Número de carpetas de investigación iniciadas por vulneraciones a los derechos de niños.",
    "Número de carpetas de investigación iniciadas por vulneraciones a los derechos de mujeres adolescentes.",
    "Número de carpetas de investigación iniciadas por vulneraciones a los derechos de hombres adolescentes.",
    "Número total de detecciones realizadas.",
    "Número de mujeres identificadas en situación de violencia (detecciones positivas).",
    "Número de mujeres atendidas por primera vez (o de primer ingreso).",
    "Número de mujeres atendidas en servicios especializados.",
    "Número de mujeres atendidas que se encuentran en seguimiento.",
    "Número de grupos reeducativos conformados (o impartidos).",
    "Número de mujeres beneficiadas por su participación en grupos reeducativos.",
    "Número de hombres beneficiados por su participación en grupos reeducativos.",
    "Número de apoyos directos otorgados a víctimas de violencia familiar.",
    "Número de presuntos responsables de violencia familiar puestos a disposición de las autoridades.",
    "Número de recorridos de seguridad y vigilancia realizados.",
    "Número de mujeres canalizadas a otras instancias de apoyo.",
    "Número de medidas de protección solicitadas",
    "Número de medidas de protección emitidas (o ejecutadas).",
]

MUNICIPIOS = [
    "Todos los municipios", "Acatlán", "Acaxochitlán", "Actopan", "Ajacuba",
    "Alfajayucan", "Almoloya", "Apan", "Atitalaquia", "Atlapexco",
    "Atotonilco de Tula", "Atotonilco el Grande", "Calnali", "Cardonal",
    "Chapantongo", "Chapulhuacán", "Chilcuautla", "Cuautepec de Hinojosa",
    "El Arenal", "Eloxochitlán", "Emiliano Zapata", "Epazoyucan",
    "Francisco I. Madero", "Huasca de Ocampo", "Huautla", "Huazalingo",
    "Huehuetla", "Huejutla de Reyes", "Huichapan", "Ixmiquilpan",
    "Jacala de Ledezma", "Jaltocán", "Juárez", "La Misión", "Lolotla",
    "Metepec", "Metztitlán", "Mineral de la Reforma", "Mineral del Chico",
    "Mineral del Monte", "Mixquiahuala de Juárez", "Molango de Escamilla",
    "Nicolás Flores", "Nopala de Villagrán", "Omitlán de Juárez",
    "Pachuca de Soto", "Pacula", "Pisaflores", "Progreso de Obregón",
    "San Agustín Metzquitilán", "San Agustín Tlaxiaca",
    "San Bartolo Tutotepec", "San Felipe Orizatlán", "San Salvador",
    "Santiago de Anaya", "Santiago Tulantepec de Lugo Guerrero",
    "Singuilucan", "Tasquillo", "Tecozautla", "Tenango de Doria",
    "Tepeapulco", "Tepehuacán de Guerrero", "Tepeji del Río de Ocampo",
    "Tepetitlán", "Tetepango", "Tezontepec de Aldama", "Tianguistengo",
    "Tizayuca", "Tlahuelilpan", "Tlahuiltepa", "Tlanalapa", "Tlanchinol",
    "Tlaxcoapan", "Tolcayuca", "Tula de Allende", "Tulancingo de Bravo",
    "Villa de Tezontepec", "Xochiatipan", "Xochicoatlán", "Yahualica",
    "Zacualtipán de Ángeles", "Zapotlán de Juárez", "Zempoala", "Zimapán",
]

MESES = [
    "Enero 2026", "Febrero 2026", "Marzo 2026", "Abril 2026",
    "Mayo 2026", "Junio 2026", "Julio 2026", "Agosto 2026",
    "Septiembre 2026", "Octubre 2026", "Noviembre 2026", "Diciembre 2026",
    "Enero 2027", "Febrero 2027", "Marzo 2027", "Abril 2027",
    "Mayo 2027", "Junio 2027",
]

MATRIZ_INSTITUCIONES = {
    "Centro de Justicia para Mujeres del Estado de Hidalgo": [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 36, 37, 38, 41, 42, 43, 44, 45, 46, 47, 48, 51, 52],
    "Ciudad de las Mujeres": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 36, 37, 38, 41, 42, 43, 44, 45, 46, 47, 48, 51, 52],
    "Colegio Médico Hidalguense": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 41, 48, 51],
    "Comisión de Busqueda de Personas del Estado de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 41, 48, 51],
    "Comisión de Derechos Humanos del Estado de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 41, 48, 51],
    "Consejo de la Judicatura y del Poder Judicial del Estado de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 41, 48, 51],
    "Desarrollo Integral de la Familia de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 41, 48, 51],
    "Instituto de Seguridad y Servicios Sociales de los Trabajadores del Estado": [2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 40, 41, 42, 43, 44, 48, 51],
    "Instituto Estatal Electoral de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 41, 48, 51],
    "Instituto Hidalguense de la Juventud": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 34, 35, 38, 39, 41, 48, 51],
    "Instituto Hidalguense de las Mujeres": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 41, 42, 43, 44, 45, 46, 47, 48, 51, 52],
    "Instituto Mexicano del Seguro Social en Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 40, 41, 42, 43, 44, 48, 51],
    "Procuraduría General de Justicia del Estado de Hidalgo": [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 41, 48, 49, 51, 53],
    "Secretaría de Bienestar e Inclusión Social de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 41, 48, 51],
    "Secretaría de Educación Pública de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 41, 48, 51],
    "Secretaría de Salud y Servicios de Salud de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 40, 41, 42, 43, 44, 48, 51],
    "Secretaría de Seguridad Pública del Estado de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 41, 48, 49, 50, 51, 53],
    "Secretaría de Trabajo y Previsión Social de Hidalgo": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 41, 48, 51],
    "Servicios de Salud IMSS-Bienestar": [2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 40, 41, 42, 43, 44, 45, 46, 47, 48, 51],
    "Sistema Estatal de Protección Integral de los Derechos de Niñas Niños y Adolescentes (SIPINNA)": [2, 3, 4, 5, 9, 10, 11, 12, 13, 18, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 41, 43, 44, 48, 51, 52],
}

# Tipos de campo por índice de columna
COLS_TEXTO_CORTO = {2, 3, 4}
COLS_MES = {5}
COLS_MUNICIPIOS = {8, 12, 15, 17, 19}
COLS_TEXTO_LARGO = {11, 30}
COLS_EVIDENCIA = {13, 21, 31}

SECCIONES = [
    ("1. Datos Generales", range(2, 6)),
    ("2. Mesas de Acercamiento de la Paz y el Bienestar", range(6, 9)),
    ("3. Capacitación del Personal", range(9, 14)),
    ("4. Fortalecimiento para la Atención", range(14, 22)),
    ("5. Acciones de Difusión y Promoción", range(22, 32)),
    ("6. Atención a la Violencia y Seguimiento", range(32, 54)),
]

# ==============================================================================
# 3. INTERFAZ DEL FORMULARIO DINÁMICO
# ==============================================================================
st.title("📋 Recolección de Datos para el Informe Trimestral de la Comisión de Atención")

with st.expander("📌 Instrucciones y contacto antes de comenzar (haga clic para leer)", expanded=True):
    st.markdown(
        """
        **Estimado/a enlace o responsable de la captura:**

        Este formulario tiene como propósito recolectar la información estadística y las evidencias correspondientes a las acciones institucionales realizadas en materia de atención a la violencia. Los datos aquí vertidos son fundamentales para la integración del **Informe Trimestral de Acciones de la Comisión de Atención del Subsistema de Acción del Sistema Estatal para Prevenir, Atender, Sancionar y Erradicar la Violencia contra las Mujeres del Estado de Hidalgo**.

        Para garantizar la correcta captura y procesamiento de la información, le solicitamos leer detenidamente las siguientes instrucciones antes de comenzar:

        * La información que ingrese debe corresponder únicamente a las acciones realizadas durante el **2026**.
        * Le sugerimos recopilar previamente las evidencias de acuerdo con los bloques solicitados, para que el llenado del formulario sea continuo y no pierda su progreso.
        * Los campos numéricos requieren respuestas enteras (**solo números**).
        * El formulario no le permitirá avanzar si no ha completado los campos obligatorios.
        * Asegúrese de **no duplicar la información** (verifique que las mujeres contabilizadas como *"atendidas por primera vez"* no se sumen erróneamente en *"atendidas en seguimiento"*, a menos que el procedimiento de su institución así lo requiera).
        * Una vez completados todos los campos obligatorios, haga clic en el botón **✅ Enviar Reporte** al final de la página.

        **Contacto y soporte:** Si tiene alguna duda sobre cómo clasificar un dato o sobre el funcionamiento de este formulario, comuníquese con **Lic. Liliana Leticia Vital Escalante** al correo `spcoordinacionvg@gmail.com` o al teléfono **771-719-4046, ext. 108**, antes de enviar su información.
        """
    )

st.markdown("**Seleccione su institución para desplegar únicamente los indicadores y evidencias correspondientes:**")

try:
    hoja, drive_service = conectar_servicios()
except Exception as e:
    st.error(f"Error de conexión con Google Sheets/Drive: {e}")
    st.stop()

opciones_inst = ["-- Seleccione su institución --"] + list(MATRIZ_INSTITUCIONES.keys())
institucion = st.selectbox("Institución que reporta *", opciones_inst)

if institucion != "-- Seleccione su institución --":
    columnas_activas = set(MATRIZ_INSTITUCIONES[institucion])
    respuestas = {}
    archivos_evidencia = {}

    with st.form("form_reporte_institucional", clear_on_submit=True):
        st.info(f"Reportando como: **{institucion}**")

        for titulo_seccion, rango_cols in SECCIONES:
            cols_en_seccion = [c for c in rango_cols if c in columnas_activas]
            if not cols_en_seccion:
                continue

            st.subheader(titulo_seccion)
            for idx in cols_en_seccion:
                etiqueta = HEADERS[idx]

                if idx in COLS_TEXTO_CORTO:
                    respuestas[idx] = st.text_input(f"{etiqueta} *", key=f"col_{idx}")

                elif idx in COLS_MES:
                    respuestas[idx] = st.selectbox(f"{etiqueta} *", MESES, key=f"col_{idx}")

                elif idx in COLS_MUNICIPIOS:
                    seleccion = st.multiselect(
                        etiqueta,
                        MUNICIPIOS,
                        placeholder="Seleccione uno o varios municipios...",
                        key=f"col_{idx}",
                    )
                    respuestas[idx] = ", ".join(seleccion) if seleccion else "Ninguno"

                elif idx in COLS_TEXTO_LARGO:
                    respuestas[idx] = st.text_area(
                        etiqueta,
                        placeholder="Escriba aquí su descripción (si no hubo acciones, indique 'Sin acciones en el periodo')...",
                        key=f"col_{idx}",
                    )

                elif idx in COLS_EVIDENCIA:
                    archivos_evidencia[idx] = st.file_uploader(
                        f"{etiqueta} (Máx. 1 archivo PDF o Imagen; si son varios, únalos en un solo PDF)",
                        type=["pdf", "png", "jpg", "jpeg"],
                        key=f"col_{idx}",
                    )

                else:
                    # Campo numérico entero
                    respuestas[idx] = st.number_input(
                        etiqueta, min_value=0, step=1, value=0, key=f"col_{idx}"
                    )

            st.divider()

        enviado = st.form_submit_button("✅ Enviar Reporte", use_container_width=True)

        if enviado:
            # Validación de datos generales obligatorios (Cols 2, 3, 4)
            correo = respuestas.get(2, "").strip()
            responsable = respuestas.get(3, "").strip()
            cargo = respuestas.get(4, "").strip()

            if not correo or not responsable or not cargo:
                st.error(
                    "⚠️ Por favor complete todos los campos obligatorios de Datos Generales (Correo, Nombre y Cargo del Responsable)."
                )
            else:
                with st.spinner("Guardando reporte y subiendo evidencias a Google Drive..."):
                    try:
                        fecha_registro = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        mes_rep = respuestas.get(5, "SinMes").replace(" ", "_")
                        inst_corta = institucion[:30].strip().replace(" ", "_")

                        # Procesar subida de evidencias si fueron adjuntadas
                        etiquetas_ev = {
                            13: "Evidencia_Capacitacion",
                            21: "Evidencia_Fortalecimiento",
                            31: "Evidencia_Difusion",
                        }
                        for idx_ev, archivo in archivos_evidencia.items():
                            if archivo is not None:
                                ext = archivo.name.split(".")[-1]
                                nombre_pdf = f"{mes_rep}_{inst_corta}_{etiquetas_ev[idx_ev]}.{ext}"
                                link_drive = subir_archivo_drive(
                                    drive_service, archivo, nombre_pdf
                                )
                                respuestas[idx_ev] = link_drive
                            else:
                                respuestas[idx_ev] = "Sin evidencia adjunta"

                        # Construir fila exacta de 54 columnas
                        fila_final = [fecha_registro, institucion]
                        for c_idx in range(2, 54):
                            if c_idx in columnas_activas:
                                valor = respuestas.get(c_idx, "")
                                if isinstance(valor, str) and not valor.strip():
                                    valor = "Sin registro"
                                fila_final.append(valor)
                            else:
                                fila_final.append("No aplica")

                        hoja.append_row(fila_final, value_input_option="USER_ENTERED")
                        st.success(
                            "🎉 ¡Reporte enviado y registrado exitosamente! Los datos ya se encuentran en la base."
                        )
                        st.balloons()
                    except Exception as err:
                        st.error(f"Ocurrió un error al guardar el reporte: {err}")
