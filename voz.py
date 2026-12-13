"""Adaptador opcional de reconocimiento y síntesis de voz."""

class VozNoDisponible(RuntimeError):
    pass


class AsistenteVoz:
    def __init__(self, idioma="es-MX"):
        try:
            import speech_recognition as sr
            import pyttsx3
        except ImportError as exc:
            raise VozNoDisponible(
                "Faltan dependencias de voz. Instala requirements.txt y configura el micrófono."
            ) from exc
        self.sr = sr
        self.reconocedor = sr.Recognizer()
        self.idioma = idioma
        try:
            self.motor_voz = pyttsx3.init()
        except Exception as exc:
            raise VozNoDisponible(f"No se pudo iniciar la síntesis de voz: {exc}") from exc

    def hablar(self, texto):
        try:
            self.motor_voz.say(str(texto))
            self.motor_voz.runAndWait()
        except Exception as exc:
            print(f"[Aviso de voz] No se pudo reproducir el mensaje: {exc}")

    def escuchar(self, indicacion="Habla ahora"):
        try:
            with self.sr.Microphone() as fuente:
                print(f"🎙️ {indicacion}...")
                self.reconocedor.adjust_for_ambient_noise(fuente, duration=0.5)
                audio = self.reconocedor.listen(fuente, timeout=8, phrase_time_limit=20)
            texto = self.reconocedor.recognize_google(audio, language=self.idioma)
            print(f"Texto reconocido: {texto}")
            return texto.strip()
        except self.sr.WaitTimeoutError:
            raise VozNoDisponible("No se detectó voz dentro del tiempo de espera.")
        except self.sr.UnknownValueError:
            raise VozNoDisponible("No se pudo entender el audio. Inténtalo nuevamente.")
        except self.sr.RequestError as exc:
            raise VozNoDisponible(f"Falló el servicio de reconocimiento de voz: {exc}")
        except (OSError, AttributeError) as exc:
            raise VozNoDisponible(f"No se pudo acceder al micrófono: {exc}")
