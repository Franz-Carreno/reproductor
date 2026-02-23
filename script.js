const lblFrase = document.getElementById('lbl_frase');
const btnPlay = document.getElementById('btn_play');
const audio = document.getElementById('audio-player');

const frasesRapidas = [
    "Por ti le doy la razón a Madre Gothel",
    "Tampoco quisiera que toquen tu cabello",
    "Es que, mami, me desespero",
    "Yo a ti te prometo un San Valentín todo' los día', no solamente en febrero"
];

let subtitulosFinales = [];

// Equivalente a convertir_vtt_a_ms
function convertirVttAMs(tiempoStr) {
    try {
        const partes = tiempoStr.trim().split('.');
        const msParte = partes.length > 1 ? partes[1].padEnd(3, '0').substring(0, 3) : "0";
        const unidades = partes[0].split(':');
        const m = parseInt(unidades[unidades.length - 2]);
        const s = parseInt(unidades[unidades.length - 1]);
        return (m * 60000) + (s * 1000) + parseInt(msParte);
    } catch (e) { return 0; }
}

// Equivalente a cargar_vtt_con_compensacion
async function cargarVtt() {
    try {
        const response = await fetch('cancion.vtt');
        const contenido = await response.text();
        const lineas = contenido.split(/\r?\n/);
        let tempSubs = [];

        for (let i = 0; i < lineas.length; i++) {
            if (lineas[i].includes("-->")) {
                const tiempos = lineas[i].split("-->");
                const msInicio = convertirVttAMs(tiempos[0]);
                const msFin = convertirVttAMs(tiempos[1]);
                
                let frases = [];
                i++;
                while (i < lineas.length && lineas[i].trim() !== "" && !lineas[i].includes("-->")) {
                    frases.push(lineas[i].trim());
                    i++;
                }

                if (frases.length > 0) {
                    const msPorFrase = Math.floor((msFin - msInicio) / frases.length);
                    frases.forEach((texto, idx) => {
                        tempSubs.push({ tiempo: msInicio + (idx * msPorFrase), texto: texto });
                    });
                }
                i--; 
            }
        }

        let acumuladoRobado = 0;
        for (let i = 0; i < tempSubs.length; i++) {
            const sub = tempSubs[i];
            const tiempoInicioAjustado = sub.tiempo - acumuladoRobado;
            subtitulosFinales.push({ tiempo: tiempoInicioAjustado, texto: sub.texto });

            if (frasesRapidas.includes(sub.texto)) {
                if (i + 1 < tempSubs.length) {
                    const duracionTeorica = tempSubs[i + 1].tiempo - sub.tiempo;
                    acumuladoRobado += duracionTeorica * 0.40;
                }
            } else {
                acumuladoRobado = 0;
            }
        }
    } catch (e) {
        lblFrase.innerText = "Error cargando subtítulos";
    }
}

// Lógica de actualización (equivalente a actualizar_karaoke)
function actualizarKaraoke() {
    const tiempoActual = audio.currentTime * 1000;
    let nuevaFrase = "";

    for (let sub of subtitulosFinales) {
        if (tiempoActual >= sub.tiempo) {
            nuevaFrase = sub.texto;
        } else {
            break;
        }
    }

    if (nuevaFrase && lblFrase.innerText !== nuevaFrase) {
        lblFrase.innerText = nuevaFrase;
        // Lógica de color especial
        if (nuevaFrase.includes("Prefiero intentarlo mil veces contigo")) {
            lblFrase.style.color = "red";
        } else {
            lblFrase.style.color = "white";
        }
    }
}

btnPlay.addEventListener('click', () => {
    audio.play().then(() => {
        btnPlay.disabled = true;
        lblFrase.innerText = "Te la dedico a ti mi Princess";
        lblFrase.style.color = "#1DB954";

        // Esperar 2 segundos antes de iniciar el intervalo de actualización
        setTimeout(() => {
            setInterval(actualizarKaraoke, 20); // 0.02s como en tu Clock.schedule_interval
        }, 2000);
    }).catch(err => {
        lblFrase.innerText = "Error: No se pudo reproducir el audio";
    });
});

// Cargar datos al iniciar
cargarVtt();