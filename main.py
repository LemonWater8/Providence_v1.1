from kivy.config import Config

Config.set("graphics", "resizable", "1")
Config.set("graphics", "width", "400")
Config.set("graphics", "height", "400")

Config.set("graphics", "position", "custom")
Config.set("graphics", "left", "100")
Config.set("graphics", "top", "100")
Config.set("graphics", "fullscreen", "0")
Config.set("graphics", "borderless", "0")

from kivy.app import App
from kivy.clock import Clock
from screens import TransMachine


class ProvidenceApp(App):
    def build(self):
        self.title = "Providence"
        self.machine = TransMachine()
        return self.machine

    def on_start(self):
        Clock.schedule_once(self.machine.reset_to_title, 0)
        Clock.schedule_once(self.machine.reset_to_title, 0.2)
        Clock.schedule_once(self.machine.reset_to_title, 0.5)

    def on_resume(self):
        Clock.schedule_once(self.machine.reset_to_title, 0)


if __name__ == "__main__":
    ProvidenceApp().run()
