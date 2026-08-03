from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

import random
import game_logic
import settings


class TransMachine(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            self.background_color = Color(*settings.BLACK)
            self.background_rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(
            pos=self.update_background_rect,
            size=self.update_background_rect,
        )

        self.hit_images = {
            1: settings.hit1_path,
            2: settings.hit2_path,
            3: settings.hit3_path,
            4: settings.hit4_path,
            5: settings.hit5_path,
            6: settings.hit6_path,
            7: settings.hit7_path,
            8: settings.hit8_path,
            9: settings.hit9_path,
            10: settings.hit10_path,
        }

        self.user_value = None
        self.selected_number = None
        self.used_fourth_numbers = set()
        self.flash_event = None
        self.accepting_input = False
        self.countdown_value = 3
        self.hit_count = 0
        self.finished = False
        self.final_flash_event = None
        self.title_ready = False
        self.hidden_attempt_count = 0

        self.message = Label(
            text="Providence",
            font_size="44sp",
            color=settings.WHITE,
            halign="center",
            valign="middle",
        )
        self.message.bind(size=self._fit_text)
        self.add_widget(self.message)

        self.number_input = TextInput(
            multiline=False,
            input_type="number",
            input_filter=None,
            unfocus_on_touch=False,
            font_size="1sp",
            opacity=0,
            size_hint=(None, None),
            size=(1, 1),
        )
        self.number_input.bind(text=self.input_number)
        self.add_widget(self.number_input)

        self.result_image = Image(
            source=settings.shine_path,
            fit_mode="fill",
            opacity=0,
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0},
        )
        self.add_widget(self.result_image)

        Window.clearcolor = settings.BLACK
        Window.bind(on_key_down=self.on_key_down)

        self.flash_delay = 1.2
        self.minimum_flash_delay = 0.08
        self.flash_acceleration = 0.85

        Clock.schedule_once(self.reset_to_title, 0.2)

    def cancel_pending_transitions(self):
        callbacks = (
            self.show_title,
            self.enable_title_touch,
            self.show_invalid,
            self.show_look,
            self.start_countdown,
            self.next_count,
            self.start_sequence,
            self.show_available_numbers,
            self.show_question,
            self.show_shine,
            self.begin_input,
            self.show_hit_image,
            self.show_final_message,
            self.show_green,
            self.show_omen,
            self.show_first_try_hit_image,
        )
        for callback in callbacks:
            Clock.unschedule(callback)

        self.stop_flashing()
        if self.final_flash_event is not None:
            self.final_flash_event.cancel()
            self.final_flash_event = None

    def reset_to_title(self, *_):
        self.cancel_pending_transitions()

        self.user_value = None
        self.selected_number = None
        self.used_fourth_numbers.clear()
        self.hit_count = 0
        self.finished = False
        self.countdown_value = 3
        self.accepting_input = False
        self.title_ready = False
        self.hidden_attempt_count = 0

        self.number_input.focus = False
        self.number_input.text = ""
        self.number_input.opacity = 0
        self.result_image.opacity = 0

        self.set_background(settings.BLACK)
        self.message.opacity = 1
        self.message.color = settings.WHITE
        self.message.font_size = "44sp"
        self.message.text = "Providence"

        self.unbind(on_touch_down=self.start_from_title)
        Clock.schedule_once(self.enable_title_touch, 0.7)

    def show_title(self, *_):
        self.reset_to_title()

    def enable_title_touch(self, *_):
        self.message.text = "Providence"
        self.title_ready = True
        self.unbind(on_touch_down=self.start_from_title)
        self.bind(on_touch_down=self.start_from_title)

    def input_number(self, instance, value):
        if not self.accepting_input or value == "":
            return

        if len(value) == 1 and value.isascii() and value.isdigit():
            self.accepting_input = False
            self.stop_flashing()
            instance.focus = False
            self.user_value = int(value)

            if not game_logic.is_valid_user_choice(
                self.hit_count,
                self.user_value,
                self.used_fourth_numbers,
            ):
                self.show_look()
                return

            if self.hit_count >= 4:
                self.hidden_attempt_count += 1

            self.start_countdown()
            return

        self.accepting_input = False
        self.stop_flashing()
        instance.focus = False
        self.show_invalid()

    def show_invalid(self):
        self.set_background(settings.WHITE)
        self.message.color = settings.BLACK
        self.message.text = "Imagine Number."
        self.result_image.opacity = 0
        Clock.schedule_once(self.show_question, 1)

    def show_look(self):
        self.accepting_input = False
        self.number_input.focus = False
        self.number_input.text = ""
        self.result_image.opacity = 0
        self.message.opacity = 1
        self.message.color = settings.WHITE
        self.message.font_size = "44sp"
        self.set_background(settings.PURPLE)
        self.message.text = "Look"

        Clock.schedule_once(
            self.start_sequence,
            settings.LOOK_MESSAGE_SECONDS,
        )

    def start_countdown(self):
        self.set_background(settings.BLACK)
        self.message.color = settings.WHITE
        self.result_image.opacity = 0
        self.countdown_value = 3
        self.message.text = str(self.countdown_value)
        Clock.schedule_once(self.next_count, 1)

    def next_count(self, _dt):
        self.countdown_value -= 1

        if self.countdown_value > 0:
            self.message.text = str(self.countdown_value)
            Clock.schedule_once(self.next_count, 1)
        else:
            self.judge_result()

    def update_background_rect(self, instance, value):
        self.background_rect.pos = self.pos
        self.background_rect.size = self.size

    def on_key_down(self, window, key, scancode, codepoint, modifiers):
        if not self.accepting_input:
            return False

        if key in (13, 271):
            return True

        if codepoint and codepoint in "0123456789":
            return False

        if codepoint and codepoint.isprintable():
            return False

        return True

    def _fit_text(self, instance, size):
        instance.text_size = size

    def set_background(self, color):
        self.background_color.rgba = color

    def start_from_title(self, instance, touch):
        if not self.title_ready or self.message.text != "Providence":
            return False

        self.title_ready = False
        self.unbind(on_touch_down=self.start_from_title)
        self.start_sequence()
        return True

    def start_sequence(self, *_):
        if self.finished:
            return

        if self.hit_count <= 3:
            self.show_available_numbers()
        else:
            self.show_question()

    def show_available_numbers(self):
        available_numbers = game_logic.get_available_numbers(
            self.hit_count,
            self.used_fourth_numbers,
        )

        self.stop_flashing()
        self.accepting_input = False
        self.result_image.opacity = 0
        self.message.opacity = 1
        self.message.color = settings.WHITE
        self.message.font_size = "42sp"
        self.set_background(settings.BLACK)
        self.message.text = "  ".join(str(number) for number in available_numbers)

        Clock.schedule_once(
            self.show_question,
            settings.NUMBER_LIST_SECONDS,
        )

    def show_question(self, *_):
        if self.finished:
            return

        self.stop_flashing()
        self.accepting_input = False
        self.number_input.text = ""
        self.number_input.opacity = 0
        self.result_image.opacity = 0
        self.message.opacity = 1
        self.set_background(settings.BLACK)
        self.message.color = settings.WHITE
        self.message.font_size = "36sp"
        self.message.text = "What do you Desire?"

        if self.selected_number is None:
            self.selected_number = game_logic.generate_number(
                self.hit_count,
                self.used_fourth_numbers,
            )

        Clock.schedule_once(self.begin_input, 1)

    def show_shine(self, _dt):
        self.result_image.source = settings.shine_path
        self.result_image.reload()
        self.result_image.opacity = 1

        if self.hit_count == settings.MAX_HITS:
            Clock.schedule_once(
                self.show_final_message,
                settings.SHINE_IMAGE_SECONDS,
            )
        else:
            Clock.schedule_once(
                self.start_sequence,
                settings.SHINE_IMAGE_SECONDS,
            )

    def begin_input(self, *_):
        if self.finished:
            return

        self.accepting_input = True
        self.number_input.opacity = 0
        self.number_input.focus = True
        self.start_flashing()

    def start_flashing(self):
        self.stop_flashing()
        self.flash_red = True
        self.flash_delay = 1.2
        self.flash_background()

    def flash_background(self, _dt=None):
        if not self.accepting_input:
            return

        if self.flash_red:
            self.set_background(settings.RED)
        else:
            self.set_background(settings.BLUE)

        self.flash_red = not self.flash_red
        self.flash_event = Clock.schedule_once(
            self.flash_background,
            self.flash_delay,
        )

        self.flash_delay *= self.flash_acceleration
        if self.flash_delay < self.minimum_flash_delay:
            self.flash_delay = self.minimum_flash_delay

    def stop_flashing(self):
        if self.flash_event is not None:
            self.flash_event.cancel()
            self.flash_event = None

    def show_hit_image(self):
        self.stop_flashing()
        self.set_background(settings.BLACK)
        self.message.text = ""
        self.message.opacity = 0

        self.result_image.source = self.hit_images.get(
            self.hit_count,
            settings.shine_path,
        )
        self.result_image.reload()
        self.result_image.opacity = 1

        Clock.schedule_once(
            self.show_shine,
            settings.HIT_IMAGE_SECONDS,
        )

    def show_first_try_hit_image(self):
        image_path = settings.get_first_try_hit_path(self.hit_count)

        if image_path is None:
            self.show_hit_image()
            return

        self.stop_flashing()
        self.set_background(settings.BLACK)
        self.message.text = ""
        self.message.opacity = 0
        self.result_image.source = image_path
        self.result_image.reload()
        self.result_image.opacity = 1

        Clock.schedule_once(
            self.show_shine,
            settings.HIT_IMAGE_SECONDS,
        )

    def show_omen(self, *_):
        self.finished = True
        self.accepting_input = False
        self.title_ready = False
        self.stop_flashing()
        self.number_input.focus = False
        self.number_input.text = ""
        self.number_input.opacity = 0
        self.set_background(settings.BLACK)
        self.message.text = ""
        self.message.opacity = 0
        self.result_image.source = settings.omen_path
        self.result_image.reload()
        self.result_image.opacity = 1

    def show_final_message(self, _dt):
        self.finished = True
        self.accepting_input = False
        self.stop_flashing()
        self.number_input.focus = False
        self.result_image.opacity = 0
        self.set_background(settings.BLACK)
        self.message.opacity = 1
        self.message.color = settings.WHITE
        self.message.font_size = "40sp"
        self.message.text = "The Hope of Prayer"
        self.start_final_flash()

    def start_final_flash(self):
        if self.final_flash_event is not None:
            self.final_flash_event.cancel()

        self.change_final_background()

    def change_final_background(self, _dt=None):
        r = random.uniform(0.2, 1.0)
        g = random.uniform(0.2, 1.0)
        b = random.uniform(0.2, 1.0)
        self.set_background((r, g, b, 1))

        next_delay = random.uniform(0.03, 0.5)
        self.final_flash_event = Clock.schedule_once(
            self.change_final_background,
            next_delay,
        )

    def show_green(self, _dt):
        self.set_background(settings.GREEN)
        self.message.opacity = 1
        self.message.color = settings.WHITE
        self.message.text = "More"
        self.result_image.opacity = 0
        Clock.schedule_once(self.start_sequence, 1)

    def judge_result(self):
        result = game_logic.judge(
            self.user_value,
            self.selected_number,
        )

        hidden_stage = self.hit_count >= 4

        if (
            hidden_stage
            and result != "hit"
            and self.hidden_attempt_count >= settings.MAX_HIDDEN_ATTEMPTS
        ):
            self.show_omen()
            return

        if result == "upper":
            self.set_background(settings.RED)
            self.message.opacity = 1
            self.message.color = settings.WHITE
            self.message.text = "Up"
            self.result_image.opacity = 0
            Clock.schedule_once(self.show_green, 2)

        elif result == "low":
            self.set_background(settings.BLUE)
            self.message.opacity = 1
            self.message.color = settings.WHITE
            self.message.text = "Low"
            self.result_image.opacity = 0
            Clock.schedule_once(self.show_green, 2)

        else:
            first_try_hit = hidden_stage and self.hidden_attempt_count == 1

            if self.hit_count >= 3:
                self.used_fourth_numbers.add(self.selected_number)

            self.hit_count += 1
            self.selected_number = None
            self.hidden_attempt_count = 0

            if first_try_hit:
                self.show_first_try_hit_image()
            else:
                self.show_hit_image()

