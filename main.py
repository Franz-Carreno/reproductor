from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.audio import SoundLoader
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
import os

class ReproductorCompensadoApp(App):
    def build(self):
        Window.clearcolor = get_color_from_hex('#0a0a0a')
        
        self.layout = BoxLayout(orientation='vertical', padding=40, spacing=20)
        
        self.lbl_info = Label(
            text="Enoc - PRINCESSE", 
            color=get_color_from_hex('#1DB954'),
            font_size='20sp',
            bold=True,
            size_hint=(1, 0.2)
        )
        
        self.lbl_frase = Label(
            text="Listo para empezar", 
            color=(1, 1, 1, 1),
            font_size='28sp',
            bold=True,
            halign='center',
            valign='middle',
            text_size=(Window.width * 0.9, None)
        )
        
        self.btn_play = Button(
            text="▶ INICIAR",
            background_color=get_color_from_hex('#1DB954'),
            background_normal='',
            color=(1, 1, 1, 1),
            size_hint=(1, 0.2),
            font_size='18sp',
            bold=True
        )
        self.btn_play.bind(on_press=self.reproducir)

        self.layout.add_widget(self.lbl_info)
        self.layout.add_widget(self.lbl_frase)
        self.layout.add_widget(self.btn_play)

        # --- Datos ---
        self.subtitulos_finales = []
        self.frases_rapidas = [
            "Por ti le doy la razón a Madre Gothel",
            "Tampoco quisiera que toquen tu cabello",
            "Es que, mami, me desespero",
            "Yo a ti te prometo un San Valentín todo' los día', no solamente en febrero"
        ]
        self.sound = None
        self.cargar_vtt_con_compensacion("cancion.vtt")
        
        return self.layout

    # LA LÓGICA DE CONVERSIÓN SE MANTIENE IGUAL
    def convertir_vtt_a_ms(self, tiempo_str):
        try:
            tiempo_base, ms_parte = tiempo_str.split('.') if '.' in tiempo_str else (tiempo_str, "0")
            unidades = tiempo_base.split(':')
            m, s = unidades[-2], unidades[-1]
            return (int(m) * 60000) + (int(s) * 1000) + int(ms_parte)
        except: return 0

    # LA LÓGICA DE COMPENSACIÓN SE MANTIENE IGUAL
    def cargar_vtt_con_compensacion(self, ruta):
        if not os.path.exists(ruta): return
        with open(ruta, 'r', encoding='utf-8') as f:
            contenido = f.read().splitlines()
            temp_subs = []
            i = 0
            while i < len(contenido):
                if "-->" in contenido[i]:
                    tiempos = contenido[i].split("-->")
                    ms_inicio = self.convertir_vtt_a_ms(tiempos[0].strip())
                    ms_fin = self.convertir_vtt_a_ms(tiempos[1].strip())
                    frases = []
                    i += 1
                    while i < len(contenido) and contenido[i].strip() != "" and "-->" not in contenido[i]:
                        frases.append(contenido[i].strip())
                        i += 1
                    if frases:
                        ms_por_frase = (ms_fin - ms_inicio) // len(frases)
                        for idx, texto in enumerate(frases):
                            temp_subs.append({'tiempo': ms_inicio + (idx * ms_por_frase), 'texto': texto})
                else: i += 1

            acumulado_robado = 0
            for i in range(len(temp_subs)):
                sub = temp_subs[i]
                tiempo_inicio_ajustado = sub['tiempo'] - acumulado_robado
                self.subtitulos_finales.append({'tiempo': tiempo_inicio_ajustado, 'texto': sub['texto']})

                if sub['texto'] in self.frases_rapidas:
                    if i + 1 < len(temp_subs):
                        duracion_teorica = temp_subs[i+1]['tiempo'] - sub['tiempo']
                        robo = duracion_teorica * 0.40
                        acumulado_robado += robo 
                else:
                    acumulado_robado = 0

    def actualizar_karaoke(self, dt):
        if self.sound and self.sound.state == 'play':
            # Kivy usa segundos con decimales, multiplicamos por 1000 para tu lógica en ms
            tiempo_actual = self.sound.get_pos() * 1000
            nueva_frase = ""
            
            for sub in self.subtitulos_finales:
                if tiempo_actual >= sub['tiempo']:
                    nueva_frase = sub['texto']
                else:
                    break
            
            if nueva_frase and self.lbl_frase.text != nueva_frase:
                self.lbl_frase.text = nueva_frase
                if "Prefiero intentarlo mil veces contigo" in nueva_frase:
                    self.lbl_frase.color = (1, 0, 0, 1) # Rojo
                else:
                    self.lbl_frase.color = (1, 1, 1, 1) # Blanco

    def reproducir(self, instance):
        archivo_mp3 = "cancion.mp3"
        if os.path.exists(archivo_mp3):
            self.lbl_frase.text = "Te la dedico a ti mi Princess"
            self.lbl_frase.color = get_color_from_hex('#1DB954')
            
            self.sound = SoundLoader.load(archivo_mp3)
            if self.sound:
                self.sound.play()
                self.btn_play.disabled = True
                # Programar el inicio del karaoke en 2 segundos
                Clock.schedule_once(lambda dt: Clock.schedule_interval(self.actualizar_karaoke, 0.02), 2)
        else:
            self.lbl_frase.text = f"Error: No se encontró {archivo_mp3}"

if __name__ == "__main__":
    ReproductorCompensadoApp().run()