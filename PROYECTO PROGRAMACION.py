#By: Diego Alejandro Mafla

import streamlit as st
import streamlit.components.v1 as components
import random, base64, os, time
import matplotlib.pyplot as plt

st.set_page_config(page_title="¿Quién quiere ser millonario?", layout="wide")

# -----------------------------
# ARCHIVOS, AUDIO Y ESTILOS
# -----------------------------
def cargar_asset_b64(nombre_base, tipos_mime):
    if not os.path.exists("assets"):
        return None, None
    objetivo = os.path.splitext(os.path.basename(nombre_base))[0].lower()
    for archivo in os.listdir("assets"):
        low = archivo.lower()
        if low.startswith(objetivo):
            for ext, mime in tipos_mime.items():
                if low.endswith(ext):
                    with open(os.path.join("assets", archivo), "rb") as f:
                        return base64.b64encode(f.read()).decode(), mime
    return None, None

def reproducir_sonido(nombre_audio, duracion_ms=None, loop=False, uid=None):
    tipos = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg", ".m4a": "audio/mp4"}
    b64, mime = cargar_asset_b64(nombre_audio, tipos)
    if not b64 and nombre_audio == "timer":
        b64, mime = cargar_asset_b64("reloj", tipos)
    uid = uid or random.randint(1, 1_000_000)

    if b64:
        stop_js = f"setTimeout(()=>{{el.pause();el.currentTime=0;}},{duracion_ms});" if duracion_ms else ""
        vol_js = "el.volume=0.55;" if loop else ""
        components.html(f"""<!-- {uid} -->
            <audio id="a_{uid}" autoplay {"loop" if loop else ""}>
                <source src="data:{mime};base64,{b64}" type="{mime}">
            </audio>
            <script>const el=document.getElementById("a_{uid}");if(el){{{vol_js}el.play().catch(()=>{{}});{stop_js}}}</script>
        """, height=0)
    elif loop:
        components.html(f"""<!-- tictac_{uid} --><script>
            const Ctx=window.AudioContext||window.webkitAudioContext;
            if(Ctx){{const ctx=new Ctx();let alto=true;const tick=()=>{{
                if(ctx.state==='suspended')ctx.resume();
                const o=ctx.createOscillator(),g=ctx.createGain();
                o.frequency.setValueAtTime(alto?920:680,ctx.currentTime);alto=!alto;
                g.gain.setValueAtTime(0.08,ctx.currentTime);g.gain.exponentialRampToValueAtTime(0.001,ctx.currentTime+0.06);
                o.connect(g);g.connect(ctx.destination);o.start();o.stop(ctx.currentTime+0.06);
            }};tick();setInterval(tick,1000);}}
        </script>""", height=0)

logo_b64, mime_logo = cargar_asset_b64("logo", {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"})

st.markdown("""<style>
    .stApp { background: radial-gradient(circle at center, #0e1b4b 0%, #03081a 100%); color: white; }
    .logo-inicio, .logo-juego { display: block; height: auto; -webkit-mask-image: radial-gradient(ellipse 92% 90% at center, black 72%, transparent 100%); mask-image: radial-gradient(ellipse 92% 90% at center, black 72%, transparent 100%); }
    .logo-inicio { margin: 5px auto 28px auto; width: 500px; max-width: 88%; border-radius: 26px; box-shadow: 0 0 45px rgba(56,189,248,0.45); }
    .logo-juego { margin: 0 auto 18px auto; width: 270px; max-width: 75%; border-radius: 20px; box-shadow: 0 0 30px rgba(56,189,248,0.45); }
    h1, h2, h3, h4 { color: #F3C623 !important; text-align: center; font-family: 'Arial Black', sans-serif; text-shadow: 2px 2px 6px #000; }
    .caja-pregunta { background: linear-gradient(180deg, #0b1b3d 0%, #050d21 100%); border: 2px solid #a8c0ff; border-radius: 35px; padding: 22px 26px; text-align: center; margin-bottom: 22px; box-shadow: 0 0 18px rgba(168,192,255,0.45); }
    .caja-timer { background: linear-gradient(180deg, #0b1b3d 0%, #040a1a 100%); border: 2px solid #38bdf8; border-radius: 22px; padding: 8px 14px; text-align: center; margin-bottom: 12px; box-shadow: 0 0 14px rgba(56,189,248,0.35); }
    .timer-etiqueta { font-size: 11px; letter-spacing: 1px; color: #94a3b8; font-weight: bold; text-transform: uppercase; }
    .timer-numero { font-family: 'Arial Black', sans-serif; font-size: 26px; line-height: 1.1; color: #F3C623; }
    .timer-alerta { border-color: #f59e0b; box-shadow: 0 0 16px rgba(245,158,11,0.5); } .timer-alerta .timer-numero { color: #fbbf24; }
    .timer-critico { border-color: #ef4444; box-shadow: 0 0 20px rgba(239,68,68,0.8); animation: pulsoTimer 0.7s infinite; } .timer-critico .timer-numero { color: #f87171; }
    .timer-pausado { border-color: #64748b; box-shadow: none; opacity: 0.75; } .timer-pausado .timer-numero { color: #cbd5e1; }
    .stButton button { width: 100%; background: linear-gradient(180deg, #091534 0%, #020612 100%) !important; color: white !important; border: 2px solid #a8c0ff !important; border-radius: 30px !important; font-size: 16px !important; font-weight: bold !important; padding: 13px 18px !important; transition: 0.25s ease; }
    .stButton button:hover:not(:disabled) { background: linear-gradient(180deg, #F3C623 0%, #d49b00 100%) !important; color: #000 !important; box-shadow: 0 0 18px #F3C623; border-color: #fff !important; transform: scale(1.01); }
    .stButton button:disabled { opacity: 0.4; border-color: #555 !important; }
    .grid-animado { display: grid; grid-template-columns: 1fr 1fr; gap: 14px 16px; width: 100%; }
    .opcion-animada { width: 100%; border-radius: 30px; font-size: 16px; font-weight: bold; padding: 13px 18px; text-align: center; box-sizing: border-box; }
    .opcion-correcta { background: linear-gradient(180deg, #16a34a 0%, #14532d 100%); color: #fff; border: 2px solid #86efac; animation: pulsoCorrecto 0.75s infinite ease-in-out; }
    .opcion-incorrecta { background: linear-gradient(180deg, #dc2626 0%, #7f1d1d 100%); color: #fff; border: 2px solid #fca5a5; box-shadow: 0 0 22px rgba(239,68,68,0.8); animation: sacudidaIncorrecta 0.55s ease-in-out; }
    .opcion-neutra { background: linear-gradient(180deg, #091534 0%, #020612 100%); color: rgba(255,255,255,0.45); border: 2px solid rgba(168,192,255,0.3); }
    @keyframes pulsoTimer { 0%,100% { transform: scale(1); } 50% { transform: scale(1.04); } }
    @keyframes pulsoCorrecto { 0%,100% { transform: scale(1); box-shadow: 0 0 10px #22c55e; } 50% { transform: scale(1.03); box-shadow: 0 0 28px #4ade80, 0 0 12px #F3C623; } }
    @keyframes sacudidaIncorrecta { 0%,100% { transform: translateX(0); } 20%,60% { transform: translateX(-6px); } 40%,80% { transform: translateX(6px); } }
    @keyframes llenarBarra { from { width: 0%; } to { width: 100%; } }
    .contenedor-progreso { width: 100%; height: 8px; background: rgba(255,255,255,0.15); border-radius: 10px; overflow: hidden; margin-top: 12px; }
    .barra-progreso { height: 100%; background: linear-gradient(90deg, #38bdf8, #F3C623); border-radius: 10px; animation: llenarBarra 3.5s linear forwards; }
    .escalera-item { padding: 4px 12px; border-radius: 12px; font-size: 14px; font-weight: bold; margin-bottom: 3px; display: flex; justify-content: space-between; }
    .nivel-actual { background-color: #F3C623; color: #000 !important; box-shadow: 0 0 10px #F3C623; }
    .nivel-superado { color: #4ade80 !important; } .nivel-pendiente { color: #cbd5e1 !important; }
    div[data-testid="stNotification"] p { color: #111 !important; font-weight: bold; }
</style>""", unsafe_allow_html=True)

# -----------------------------
# BANCO DE PREGUNTAS (71)
# -----------------------------
BANCO_DATOS = [
    # Fáciles (1)
    ("¿Cuál es el planeta más grande del sistema solar?", ["Marte", "Júpiter", "Saturno", "Venus"], 1, 1),
    ("¿Cuántos continentes hay en el mundo?", ["5", "6", "7", "8"], 0, 1),
    ("¿Quién pintó la Mona Lisa?", ["Van Gogh", "Picasso", "Da Vinci", "Miguel Ángel"], 2, 1),
    ("¿Cuál es el océano más grande del mundo?", ["Atlántico", "Índico", "Pacífico", "Ártico"], 2, 1),
    ("¿Qué animal es conocido como el 'rey de la selva'?", ["Tigre", "León", "Elefante", "Oso"], 1, 1),
    ("¿De qué color es la sangre de los mamíferos?", ["Azul", "Verde", "Roja", "Amarilla"], 2, 1),
    ("¿En qué país se originó el fútbol?", ["Brasil", "Inglaterra", "Argentina", "España"], 1, 1),
    ("¿Cuántas patas tiene una araña?", ["6", "8", "10", "12"], 1, 1),
    ("¿Qué estrella está más cerca de la Tierra?", ["Sirio", "Alfa Centauri", "El Sol", "Polaris"], 2, 1),
    ("¿Cuál es el ave que no puede volar pero corre muy rápido?", ["Pingüino", "Avestruz", "Pavo", "Gallina"], 1, 1),
    ("¿Cuál es el día de la independencia de Estados Unidos?", ["4 de julio", "25 de diciembre", "1 de enero", "14 de febrero"], 0, 1),
    ("¿Cuál es la capital de Ecuador?", ["Guayaquil", "Quito", "Cuenca", "Loja"], 1, 1),
    ("¿Qué animal es el símbolo de las Islas Galápagos?", ["Tortuga gigante", "Pingüino", "Lobo marino", "Iguana"], 0, 1),
    ("¿Cuál es el volcán más alto de Ecuador?", ["Cotopaxi", "Chimborazo", "Tungurahua", "Pichincha"], 1, 1),
    ("¿Qué moneda se usa en Ecuador?", ["Peso", "Sol", "Dólar estadounidense", "Sucre"], 2, 1),
    ("¿Cuál es el plato típico ecuatoriano a base de plátano verde y chicharrón?", ["Ceviche", "Bolón", "Hornado", "Encebollado"], 1, 1),
    # Medias (2)
    ("¿Cuál es el símbolo químico del oro?", ["Ag", "Au", "Fe", "Cu"], 1, 2),
    ("¿En qué año cayó el Muro de Berlín?", ["1987", "1989", "1991", "1993"], 1, 2),
    ("¿Cuál es la capital de Australia?", ["Sídney", "Melbourne", "Canberra", "Perth"], 2, 2),
    ("¿Qué gas absorben principalmente las plantas para la fotosíntesis?", ["Oxígeno", "Nitrógeno", "Dióxido de carbono", "Hidrógeno"], 2, 2),
    ("¿Cuál es la montaña más alta del mundo?", ["K2", "Everest", "Kilimanjaro", "Aconcagua"], 1, 2),
    ("¿Qué instrumento mide los terremotos?", ["Barómetro", "Termómetro", "Sismógrafo", "Anemómetro"], 2, 2),
    ("¿Quién escribió 'Romeo y Julieta'?", ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"], 1, 2),
    ("¿Cuál es el hueso más pequeño del cuerpo humano?", ["Estribo", "Fémur", "Rótula", "Húmero"], 0, 2),
    ("¿En qué país se inventó el papel?", ["Egipto", "China", "India", "Grecia"], 1, 2),
    ("¿Cuál es el mamífero más grande del mundo?", ["Elefante africano", "Ballena azul", "Jirafa", "Oso polar"], 1, 2),
    ("¿Qué planeta es conocido como el 'planeta rojo'?", ["Venus", "Júpiter", "Marte", "Mercurio"], 2, 2),
    ("¿Cuál es la capital de Canadá?", ["Toronto", "Vancouver", "Montreal", "Ottawa"], 3, 2),
    ("¿Qué pintor se cortó una oreja?", ["Picasso", "Dalí", "Van Gogh", "Monet"], 2, 2),
    ("¿Quién descubrió la penicilina?", ["Marie Curie", "Alexander Fleming", "Louis Pasteur", "Isaac Newton"], 1, 2),
    ("¿Cuál es la capital de la provincia de Guayas?", ["Quito", "Cuenca", "Guayaquil", "Manta"], 2, 2),
    ("¿Qué estrecho separa la isla de Santa Cruz de la isla Isabela en Galápagos?", ["Estrecho de Magallanes", "Canal de Itabaca", "Estrecho de Bolívar", "Canal de Panamá"], 1, 2),
    ("¿Cuál es el río más importante de la costa ecuatoriana?", ["Río Guayas", "Río Napo", "Río Pastaza", "Río Zamora"], 0, 2),
    ("¿Qué ecuatoriano fue presidente de la Real Audiencia de Quito y precursor de la independencia?", ["Simón Bolívar", "Eugenio Espejo", "José de San Martín", "Antonio José de Sucre"], 1, 2),
    # Difíciles (3)
    ("¿Cuál es el hueso más largo del cuerpo humano?", ["Fémur", "Tibia", "Húmero", "Peroné"], 0, 3),
    ("¿Quién escribió 'Cien años de soledad'?", ["Borges", "Vargas Llosa", "García Márquez", "Cortázar"], 2, 3),
    ("¿Cuál es el elemento más abundante en la corteza terrestre?", ["Hierro", "Silicio", "Oxígeno", "Aluminio"], 2, 3),
    ("¿En qué año llegó el hombre a la Luna?", ["1965", "1969", "1972", "1975"], 1, 3),
    ("¿Cuál es la unidad básica de la vida?", ["Átomo", "Molécula", "Célula", "Tejido"], 2, 3),
    ("¿Qué científico formuló la teoría de la relatividad?", ["Newton", "Galileo", "Einstein", "Hawking"], 2, 3),
    ("¿Cuál es el océano más profundo del mundo?", ["Atlántico", "Índico", "Pacífico", "Ártico"], 2, 3),
    ("¿Qué país tiene forma de bota?", ["Grecia", "Italia", "España", "Portugal"], 1, 3),
    ("¿Cuál es el principal componente del gas natural?", ["Propano", "Butano", "Metano", "Etano"], 2, 3),
    ("¿Quién pintó el techo de la Capilla Sixtina?", ["Rafael", "Miguel Ángel", "Leonardo", "Donatello"], 1, 3),
    ("¿Cuál es la capital de Mongolia?", ["Ulán Bator", "Astaná", "Taskent", "Biskek"], 0, 3),
    ("¿En qué año terminó la Segunda Guerra Mundial?", ["1943", "1944", "1945", "1946"], 2, 3),
    ("¿Cuál es el animal terrestre más rápido?", ["León", "Guepardo", "Antílope", "Caballo"], 1, 3),
    ("¿Qué vitamina se obtiene principalmente del sol?", ["Vitamina A", "Vitamina B12", "Vitamina C", "Vitamina D"], 3, 3),
    ("¿Cuál es el país más grande del mundo por superficie?", ["Canadá", "China", "Rusia", "EE. UU."], 2, 3),
    ("¿Quién fue el primer presidente de los Estados Unidos?", ["Abraham Lincoln", "George Washington", "Thomas Jefferson", "John Adams"], 1, 3),
    ("¿En qué año se independizó Ecuador de la Gran Colombia?", ["1822", "1830", "1835", "1840"], 1, 3),
    ("¿Qué provincia ecuatoriana tiene como capital a Riobamba?", ["Tungurahua", "Chimborazo", "Cotopaxi", "Bolívar"], 1, 3),
    ("¿Cuál es el nombre del archipiélago ecuatoriano famoso por su biodiversidad?", ["Islas Galápagos", "Islas Malvinas", "Islas Canarias", "Islas del Rosario"], 0, 3),
    ("¿Qué presidente ecuatoriano promulgó la constitución de 2008?", ["Lucio Gutiérrez", "Rafael Correa", "Lenín Moreno", "Jamil Mahuad"], 1, 3),
    ("¿Cuál es el punto más alto de Ecuador?", ["Cotopaxi", "Chimborazo", "Cayambe", "Antisana"], 1, 3),
    # Muy difíciles (4)
    ("¿Cuál es el número atómico del Carbono?", ["4", "6", "8", "12"], 1, 4),
    ("¿Quién escribió 'La Odisea'?", ["Sófocles", "Homero", "Virgilio", "Platón"], 1, 4),
    ("¿Cuál es el país con más husos horarios?", ["Rusia", "EE. UU.", "Francia", "China"], 2, 4),
    ("¿Qué partícula subatómica tiene carga negativa?", ["Protón", "Neutrón", "Electrón", "Fotón"], 2, 4),
    ("¿Cuál es la capital de Nueva Zelanda?", ["Auckland", "Wellington", "Christchurch", "Hamilton"], 1, 4),
    ("¿En qué año se fundó la ONU?", ["1942", "1945", "1948", "1950"], 1, 4),
    ("¿Cuál es el desierto más grande del mundo?", ["Sahara", "Gobi", "Antártico", "Kalahari"], 2, 4),
    ("¿Quién desarrolló la teoría heliocéntrica?", ["Ptolomeo", "Copérnico", "Kepler", "Galileo"], 1, 4),
    ("¿Cuál es el metal líquido a temperatura ambiente?", ["Plomo", "Mercurio", "Estaño", "Aluminio"], 1, 4),
    ("¿Qué país tiene la bandera con más colores (sin contar escudos)?", ["Sudáfrica", "México", "Brasil", "India"], 0, 4),
    ("¿Cuál es el río más caudaloso del mundo?", ["Nilo", "Amazonas", "Yangtsé", "Misisipi"], 1, 4),
    ("¿Quién pintó 'El jardín de las delicias'?", ["El Bosco", "Brueghel", "Durero", "Rafael"], 0, 4),
    ("¿Cuál es el planeta más denso del sistema solar?", ["Júpiter", "Saturno", "Tierra", "Neptuno"], 2, 4),
    ("¿En qué año se proclamó la Declaración de los Derechos Humanos?", ["1945", "1948", "1950", "1955"], 1, 4),
    ("¿Cuál es el nombre científico del cóndor andino, símbolo de Ecuador?", ["Vultur gryphus", "Harpia harpyja", "Falco peregrinus", "Ara macao"], 0, 4),
    ("¿Qué tratado definió los límites entre Ecuador y Perú en 1942?", ["Tratado de Guayaquil", "Protocolo de Río de Janeiro", "Tratado de Lima", "Acuerdo de Brasilia"], 1, 4),
]

BANCO = [{"pregunta": p, "opciones": o, "correcta": c, "dificultad": d} for p, o, c, d in BANCO_DATOS]
PREMIOS = [100, 200, 300, 500, 1000, 2000, 4000, 8000, 16000, 32000]
TIEMPO_LIMITE = 30
LETRAS = ["A", "B", "C", "D"]

# -----------------------------
# LÓGICA DEL JUEGO Y ESTADO
# -----------------------------
def mezclar_opciones(p):
    pares = [(op, i == p["correcta"]) for i, op in enumerate(p["opciones"])]
    random.shuffle(pares)
    return {**p, "opciones": [op for op, _ in pares], "correcta": next(i for i, (_, ok) in enumerate(pares) if ok)}

def seleccionar_preguntas(banco, n=10):
    seleccion = []
    for nivel, cant in [(1, 3), (2, 3), (3, 2), (4, 2)]:
        grupo = [p for p in banco if p["dificultad"] == nivel]
        random.shuffle(grupo)
        seleccion.extend(grupo[:cant])
    return [mezclar_opciones(p) for p in seleccion[:n]]

def usar_5050(p):
    return random.sample([i for i in range(4) if i != p["correcta"]], 2)

def usar_publico(p):
    votos = [random.randint(5, 20) for _ in range(4)]
    if random.random() < 0.75:
        votos[p["correcta"]] += random.randint(25, 45)
    return [round(v / sum(votos) * 100, 1) for v in votos]

def usar_amigo(p):
    return p["correcta"] if random.random() < 0.75 else random.choice([i for i in range(4) if i != p["correcta"]])

def graficar_publico_matplotlib(porcentajes):
    fig, ax = plt.subplots(figsize=(4, 2.5))
    fig.patch.set_facecolor("#07112b")
    ax.set_facecolor("#07112b")
    barras = ax.bar(LETRAS, porcentajes, color="#F3C623", edgecolor="white")
    ax.set_ylim(0, 100)
    ax.tick_params(colors="white", labelsize=9)
    for b, pct in zip(barras, porcentajes):
        ax.text(b.get_x() + b.get_width() / 2, pct + 3, f"{pct}%", ha="center", color="white", fontsize=8, fontweight="bold")
    plt.tight_layout()
    return fig

def reiniciar_partida(jugar=False):
    st.session_state.update({
        "preguntas": seleccionar_preguntas(BANCO, 10) if jugar else [],
        "indice": 0, "premio": 0, "eliminadas": [], "mensaje": "",
        "comodines": {"5050": True, "amigo": True, "publico": True},
        "votos_publico": None, "evaluando": False, "respuesta_elegida": None,
        "inicio_pregunta": time.time(), "tiempo_congelado": TIEMPO_LIMITE,
        "motivo_derrota": "incorrecta",
        "estado": "jugando" if jugar else "inicio",
        "sonido": ("intro", None) if jugar else None,
    })

def perder_juego(motivo):
    st.session_state.update({"estado": "perdido", "motivo_derrota": motivo, "sonido": ("incorrecto", 3500)})

def boton_centrado(texto):
    _, col, _ = st.columns([1.2, 1.6, 1.2])
    return col.button(texto, use_container_width=True)

@st.fragment(run_every=1)
def mostrar_temporizador():
    if st.session_state.estado != "jugando" or st.session_state.evaluando:
        return
    restante = max(0, TIEMPO_LIMITE - int(time.time() - st.session_state.inicio_pregunta))
    if restante <= 0:
        perder_juego("tiempo")
        st.rerun(scope="app")
    clase = "timer-critico" if restante <= 10 else ("timer-alerta" if restante <= 20 else "")
    st.markdown(f'<div class="caja-timer {clase}"><div class="timer-etiqueta">⏱️ Tiempo restante</div><div class="timer-numero">{restante:02d}s</div></div>', unsafe_allow_html=True)

if "estado" not in st.session_state:
    reiniciar_partida(jugar=False)

if st.session_state.sonido:
    reproducir_sonido(*st.session_state.sonido)
    st.session_state.sonido = None

# -----------------------------
# INTERFAZ DE PANTALLAS
# -----------------------------
estado = st.session_state.estado

if estado == "inicio":
    st.title("¿Quién quiere ser millonario?, by: Diego Mafla")
    if logo_b64:
        st.markdown(f'<img src="data:{mime_logo};base64,{logo_b64}" class="logo-inicio">', unsafe_allow_html=True)
    if boton_centrado("▶️ COMENZAR PARTIDA"):
        reiniciar_partida(jugar=True)
        st.rerun()

elif estado == "ganado":
    st.balloons()
    st.title("🏆 ¡FELICIDADES, ERES MILLONARIO! 🏆")
    st.success(f"🎉 Respondiste las 10 preguntas correctamente. Premio total: **${st.session_state.premio:,}**")
    if boton_centrado("🔁 Jugar de nuevo"):
        reiniciar_partida(jugar=False)
        st.rerun()

elif estado == "perdido":
    st.title("💔 Fin del juego")
    p_fallada = st.session_state.preguntas[st.session_state.indice]
    correcta_txt = p_fallada["opciones"][p_fallada["correcta"]]
    msg_error = f"⌛ ¡Se acabó el tiempo! No respondiste en los {TIEMPO_LIMITE} segundos." if st.session_state.motivo_derrota == "tiempo" else "❌ Respuesta incorrecta."
    st.error(f"{msg_error} La respuesta correcta era: **{correcta_txt}**")
    st.info(f"💰 Te retiras con un premio acumulado de: **${st.session_state.premio:,}**")
    if boton_centrado("🔁 Intentar de nuevo"):
        reiniciar_partida(jugar=False)
        st.rerun()

elif estado == "jugando":
    if not st.session_state.evaluando and (time.time() - st.session_state.inicio_pregunta >= TIEMPO_LIMITE):
        perder_juego("tiempo")
        st.rerun()

    idx = st.session_state.indice
    pregunta = st.session_state.preguntas[idx]
    col_juego, col_lateral = st.columns([3.3, 1.3], gap="large")

    if not st.session_state.evaluando:
        reproducir_sonido("timer", loop=True, uid=f"timer_{idx}")

    with col_juego:
        if logo_b64:
            st.markdown(f'<img src="data:{mime_logo};base64,{logo_b64}" class="logo-juego">', unsafe_allow_html=True)
        st.markdown(f'<div class="caja-pregunta"><span style="color:#38bdf8;font-size:13px;font-weight:bold;letter-spacing:1px;">PREGUNTA {idx + 1} DE 10 • POR ${PREMIOS[idx]:,}</span><h3 style="margin:8px 0 0 0;font-size:21px;">{pregunta["pregunta"]}</h3></div>', unsafe_allow_html=True)

        zona_opciones = st.empty()
        if st.session_state.evaluando:
            elegida, correcta = st.session_state.respuesta_elegida, pregunta["correcta"]
            tarjetas = ""
            for i, op in enumerate(pregunta["opciones"]):
                if i == correcta:
                    tarjetas += f'<div class="opcion-animada opcion-correcta">✅ {LETRAS[i]}: {op}</div>'
                elif i == elegida:
                    tarjetas += f'<div class="opcion-animada opcion-incorrecta">❌ {LETRAS[i]}: {op}</div>'
                else:
                    tarjetas += f'<div class="opcion-animada opcion-neutra">{LETRAS[i]}: {"---" if i in st.session_state.eliminadas else op}</div>'
            aviso = "🎉 ¡Respuesta correcta! Avanzando..." if elegida == correcta else "💥 Respuesta incorrecta..."
            zona_opciones.markdown(f'<div class="grid-animado">{tarjetas}</div><div style="text-align:center;margin-top:14px;font-weight:bold;color:#F3C623;">{aviso}<div class="contenedor-progreso"><div class="barra-progreso"></div></div></div>', unsafe_allow_html=True)
        else:
            with zona_opciones.container():
                cols = st.columns(2) + st.columns(2)
                for i, op in enumerate(pregunta["opciones"]):
                    eliminada = i in st.session_state.eliminadas
                    etiqueta = f"{LETRAS[i]}: {'---' if eliminada else op}"
                    if cols[i].button(etiqueta, disabled=eliminada, key=f"op_{i}_{idx}", use_container_width=True):
                        restante = max(0, TIEMPO_LIMITE - int(time.time() - st.session_state.inicio_pregunta))
                        st.session_state.update({
                            "tiempo_congelado": restante, "respuesta_elegida": i, "evaluando": True,
                            "sonido": ("correcto" if i == pregunta["correcta"] else "incorrecto", 3500)
                        })
                        st.rerun()

    with col_lateral:
        if st.session_state.evaluando:
            st.markdown(f'<div class="caja-timer timer-pausado"><div class="timer-etiqueta">⏸️ Tiempo detenido</div><div class="timer-numero">{st.session_state.tiempo_congelado:02d}s</div></div>', unsafe_allow_html=True)
        else:
            mostrar_temporizador()

        st.markdown("<h4>🛟 Comodines</h4>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        bloq = st.session_state.evaluando

        if c1.button("50:50", disabled=(not st.session_state.comodines["5050"] or bloq), use_container_width=True):
            st.session_state.eliminadas = usar_5050(pregunta)
            st.session_state.comodines["5050"] = False
            st.session_state.sonido = ("comodin", 3000)
            st.rerun()
        if c2.button("📞", help="Llamar a un amigo", disabled=(not st.session_state.comodines["amigo"] or bloq), use_container_width=True):
            st.session_state.mensaje = f"📞 Tu amigo dice: 'Estoy casi seguro de que es la **{LETRAS[usar_amigo(pregunta)]}**'."
            st.session_state.comodines["amigo"] = False
            st.session_state.sonido = ("comodin", 3000)
            st.rerun()
        if c3.button("👥", help="Ayuda del público", disabled=(not st.session_state.comodines["publico"] or bloq), use_container_width=True):
            st.session_state.votos_publico = usar_publico(pregunta)
            st.session_state.mensaje = "👥 Resultados de la votación del público:"
            st.session_state.comodines["publico"] = False
            st.session_state.sonido = ("comodin", 3000)
            st.rerun()

        if st.session_state.mensaje:
            st.info(st.session_state.mensaje)
        if st.session_state.votos_publico is not None:
            st.pyplot(graficar_publico_matplotlib(st.session_state.votos_publico), use_container_width=True)

        st.markdown("---")
        st.markdown("<h4>💰 Premios</h4>", unsafe_allow_html=True)
        for i in range(len(PREMIOS) - 1, -1, -1):
            clase = "nivel-actual" if i == idx else ("nivel-superado" if i < idx else "nivel-pendiente")
            st.markdown(f'<div class="escalera-item {clase}"><span>{i + 1}.</span><span>${PREMIOS[i]:,}</span></div>', unsafe_allow_html=True)

    if st.session_state.evaluando:
        time.sleep(3.5)
        elegida = st.session_state.respuesta_elegida
        st.session_state.update({"evaluando": False, "respuesta_elegida": None})

        if elegida == pregunta["correcta"]:
            st.session_state.update({
                "premio": PREMIOS[idx], "indice": idx + 1, "eliminadas": [],
                "mensaje": "", "votos_publico": None,
                "inicio_pregunta": time.time(), "tiempo_congelado": TIEMPO_LIMITE
            })
            if st.session_state.indice >= len(st.session_state.preguntas):
                st.session_state.update({"estado": "ganado", "sonido": ("ganador", None)})
        else:
            st.session_state.update({"motivo_derrota": "incorrecta", "estado": "perdido"})
        st.rerun() 