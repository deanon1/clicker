import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.slider import Slider
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.storage.jsonstore import JsonStore
from kivy.core.window import Window
from kivy.metrics import dp
from datetime import datetime, timedelta
import json
import random
import math

kivy.require('2.3.0')

# Адтивные размеры для разных экранов
def get_adaptive_size(base_size, screen_width=None):
    """Возвращает адаптивный размер в зависимости от ширины экрана"""
    if screen_width is None:
        screen_width = Window.width
    
    # Базовая ширина для мобильных устройств
    base_width = 360
    
    # Коэффициент масштабирования
    scale_factor = screen_width / base_width
    
    # Ограничиваем коэффициент для очень больших/маленьких экранов
    scale_factor = max(0.7, min(1.5, scale_factor))
    
    return dp(base_size * scale_factor)

class AchievementWidget(BoxLayout):
    def __init__(self, achievement, **kwargs):
        adaptive_height = get_adaptive_size(120)
        super().__init__(orientation='vertical', size_hint_y=None, height=adaptive_height, **kwargs)
        self.achievement = achievement
        
        with self.canvas.before:
            # Градиентный фон
            Color(0.98, 0.98, 1.0, 1)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
            # Цветная рамка в зависимости от статуса
            if achievement['unlocked']:
                Color(1.0, 0.8, 0.2, 1)  # Золотой для разблокированных
            else:
                Color(0.6, 0.6, 0.7, 1)  # Серый для заблокированных
            border_width = get_adaptive_size(3)
            self.border = Line(rectangle=[self.x+border_width, self.y+border_width, 
                                        self.width-border_width*2, self.height-border_width*2], 
                             width=border_width)
            # Декоративные углы
            Color(0.2, 0.6, 1, 0.3) if achievement['unlocked'] else Color(0.5, 0.5, 0.5, 0.3)
            self.corner_size = get_adaptive_size(8)
        
        self.bind(pos=self.update_graphics, size=self.update_graphics)
        
        # Иконка достижения
        icon_text = "Да" if achievement['unlocked'] else "Нет"
        icon_label = Label(
            text=icon_text,
            font_size=get_adaptive_size(24),
            size_hint_x=None,
            width=get_adaptive_size(40),
            color=(1.0, 0.8, 0.2, 1) if achievement['unlocked'] else (0.6, 0.6, 0.6, 1)
        )
        
        # Контейнер для текста
        text_container = BoxLayout(orientation='vertical')
        
        title = Label(
            text=achievement['title'],
            font_size=get_adaptive_size(16),
            bold=True,
            color=(0.2, 0.6, 1, 1) if achievement['unlocked'] else (0.5, 0.5, 0.5, 1),
            halign='left',
            text_size=(get_adaptive_size(250), None)
        )
        
        desc = Label(
            text=achievement['description'],
            font_size=get_adaptive_size(12),
            color=(0.4, 0.4, 0.4, 1) if achievement['unlocked'] else (0.6, 0.6, 0.6, 1),
            halign='left',
            text_size=(get_adaptive_size(250), None)
        )
        
        status = Label(
            text="Разблокировано" if achievement['unlocked'] else f"{achievement['progress']}/{achievement['target']}",
            font_size=get_adaptive_size(14),
            color=(0, 0.8, 0, 1) if achievement['unlocked'] else (0.8, 0.4, 0, 1),
            bold=True
        )
        
        text_container.add_widget(title)
        text_container.add_widget(desc)
        text_container.add_widget(status)
        
        # Основной контейнер
        main_container = BoxLayout(orientation='horizontal', spacing=get_adaptive_size(10), 
                                 padding=get_adaptive_size(10))
        main_container.add_widget(icon_label)
        main_container.add_widget(text_container)
        
        self.add_widget(main_container)
    
    def update_graphics(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        border_width = get_adaptive_size(3)
        self.border.rectangle = [self.x+border_width, self.y+border_width, 
                                self.width-border_width*2, self.height-border_width*2]

class SkipCounterApp(App):
    def build(self):
        # Современный градиентный фон
        Window.clearcolor = (0.92, 0.94, 0.98, 1)
        
        # Устанавливаем минимальный размер окна для мобильных устройств
        Window.size = (get_adaptive_size(360), get_adaptive_size(640))
        
        self.store = JsonStore('skip_data.json')
        self.init_data()
        self.theme = 'light'  # Тема по умолчанию
        
        # Главный контейнер с градиентом
        self.main_layout = BoxLayout(orientation='vertical', 
                                   padding=get_adaptive_size(20), 
                                   spacing=get_adaptive_size(15))
        with self.main_layout.canvas.before:
            Color(0.95, 0.96, 0.99, 1)
            self.main_bg = Rectangle(pos=self.main_layout.pos, size=self.main_layout.size)
        self.main_layout.bind(pos=self.update_main_graphics, size=self.update_main_graphics)
        
        # Заголовок
        self.header = Label(
            text="Счетчик Пропусков",
            font_size=get_adaptive_size(32),
            bold=True,
            color=(0.15, 0.35, 0.75, 1),
            size_hint_y=None,
            height=get_adaptive_size(70)
        )
        
        # Контейнер для статистики с улучшенным дизайном
        self.stats_container = BoxLayout(orientation='horizontal', 
                                        size_hint_y=None, 
                                        height=get_adaptive_size(180), 
                                        spacing=get_adaptive_size(15))
        
        # Бокс для пропусков с градиентом
        self.skip_box = BoxLayout(orientation='vertical', size_hint_x=0.5)
        with self.skip_box.canvas.before:
            # Градиентный фон
            Color(1.0, 0.95, 0.95, 1)
            self.skip_bg = Rectangle(pos=self.skip_box.pos, size=self.skip_box.size)
            # Красная рамка с тенью
            Color(0.95, 0.25, 0.25, 1)
            border_width = get_adaptive_size(4)
            self.skip_border = Line(rectangle=[self.skip_box.x+border_width, self.skip_box.y+border_width, 
                                           self.skip_box.width-border_width*2, self.skip_box.height-border_width*2], 
                                  width=border_width)
            # Декоративный круг
            Color(0.95, 0.25, 0.25, 0.2)
            circle_size = get_adaptive_size(30)
            self.skip_circle = Ellipse(pos=(self.skip_box.x+get_adaptive_size(10), self.skip_box.y+get_adaptive_size(10)), 
                                     size=(circle_size, circle_size))
        self.skip_box.bind(pos=self.update_skip_graphics, size=self.update_skip_graphics)
        
        self.skip_label = Label(text="Пропусков", 
                              font_size=get_adaptive_size(18), 
                              color=(0.6, 0.3, 0.3, 1), 
                              bold=True)
        self.skip_count = Label(text=str(self.data['skips']), 
                               font_size=get_adaptive_size(48), 
                               bold=True, 
                               color=(0.95, 0.25, 0.25, 1))
        
        self.skip_box.add_widget(self.skip_label)
        self.skip_box.add_widget(self.skip_count)
        
        # Бокс для посещаемости с градиентом
        self.attendance_box = BoxLayout(orientation='vertical', size_hint_x=0.5)
        with self.attendance_box.canvas.before:
            # Градиентный фон
            Color(0.95, 1.0, 0.95, 1)
            self.attendance_bg = Rectangle(pos=self.attendance_box.pos, size=self.attendance_box.size)
            # Зеленая рамка с тенью
            Color(0.25, 0.75, 0.25, 1)
            self.attendance_border = Line(rectangle=[self.attendance_box.x+border_width, self.attendance_box.y+border_width, 
                                                  self.attendance_box.width-border_width*2, self.attendance_box.height-border_width*2], 
                                         width=border_width)
            # Декоративный круг
            Color(0.25, 0.75, 0.25, 0.2)
            self.attendance_circle = Ellipse(pos=(self.attendance_box.x+self.attendance_box.width-get_adaptive_size(40), 
                                               self.attendance_box.y+get_adaptive_size(10)), 
                                           size=(circle_size, circle_size))
        self.attendance_box.bind(pos=self.update_attendance_graphics, size=self.update_attendance_graphics)
        
        self.attendance_label = Label(text="Посещаемость", 
                                    font_size=get_adaptive_size(18), 
                                    color=(0.3, 0.6, 0.3, 1), 
                                    bold=True)
        attendance_rate = self.calculate_attendance_rate()
        self.attendance_count = Label(text=f"{attendance_rate}%", 
                                    font_size=get_adaptive_size(48), 
                                    bold=True, 
                                    color=(0.25, 0.75, 0.25, 1))
        
        self.attendance_box.add_widget(self.attendance_label)
        self.attendance_box.add_widget(self.attendance_count)
        
        self.stats_container.add_widget(self.skip_box)
        self.stats_container.add_widget(self.attendance_box)
        
        # Контейнер для кнопок с эмодзи
        self.buttons_container = BoxLayout(orientation='horizontal', 
                                        size_hint_y=None, 
                                        height=get_adaptive_size(70), 
                                        spacing=get_adaptive_size(10))
        
        self.add_skip_btn = Button(
            text="Добавить пропуск",
            font_size=get_adaptive_size(18),
            bold=True,
            background_color=(0.95, 0.25, 0.25, 1),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=get_adaptive_size(70)
        )
        self.add_skip_btn.bind(on_press=self.add_skip)
        
        self.remove_skip_btn = Button(
            text="Удалить пропуск",
            font_size=get_adaptive_size(18),
            bold=True,
            background_color=(0.7, 0.7, 0.7, 1),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=get_adaptive_size(70)
        )
        self.remove_skip_btn.bind(on_press=self.remove_skip)
        
        self.buttons_container.add_widget(self.add_skip_btn)
        self.buttons_container.add_widget(self.remove_skip_btn)
        
        # Дополнительные кнопки с эмодзи
        self.extra_buttons_container = BoxLayout(orientation='horizontal', 
                                               size_hint_y=None, 
                                               height=get_adaptive_size(60), 
                                               spacing=get_adaptive_size(10))
        
        self.achievements_btn = Button(
            text="Достижения",
            font_size=get_adaptive_size(18),
            bold=True,
            background_color=(0.2, 0.6, 1, 1),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=get_adaptive_size(60)
        )
        self.achievements_btn.bind(on_press=self.show_achievements)
        
        self.stats_btn = Button(
            text="Статистика",
            font_size=get_adaptive_size(18),
            bold=True,
            background_color=(0.6, 0.2, 0.8, 1),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=get_adaptive_size(60)
        )
        self.stats_btn.bind(on_press=self.show_statistics)
        
        self.extra_buttons_container.add_widget(self.achievements_btn)
        self.extra_buttons_container.add_widget(self.stats_btn)
        
        # Контейнер для кнопок управления
        self.control_buttons_container = BoxLayout(orientation='horizontal', 
                                                 size_hint_y=None, 
                                                 height=get_adaptive_size(50), 
                                                 spacing=get_adaptive_size(10))
        
        self.theme_btn = Button(
            text="Тема",
            font_size=get_adaptive_size(14),
            background_color=(0.4, 0.4, 0.6, 1),
            color=(1, 1, 1, 1)
        )
        self.theme_btn.bind(on_press=self.toggle_theme)
        
        self.reset_btn = Button(
            text="Сброс",
            font_size=get_adaptive_size(14),
            background_color=(0.6, 0.6, 0.6, 1),
            color=(1, 1, 1, 1)
        )
        self.reset_btn.bind(on_press=self.reset_data)
        
        self.control_buttons_container.add_widget(self.theme_btn)
        self.control_buttons_container.add_widget(self.reset_btn)
        
        # Добавляем touch-эффекты для всех кнопок
        self.add_touch_effects(self.add_skip_btn)
        self.add_touch_effects(self.remove_skip_btn)
        self.add_touch_effects(self.achievements_btn)
        self.add_touch_effects(self.stats_btn)
        self.add_touch_effects(self.theme_btn)
        self.add_touch_effects(self.reset_btn)
        
        # Добавляем touch-эффекты для статистических боксов
        self.add_touch_effects(self.skip_box)
        self.add_touch_effects(self.attendance_box)
        
        self.main_layout.add_widget(self.header)
        self.main_layout.add_widget(self.stats_container)
        self.main_layout.add_widget(self.buttons_container)
        self.main_layout.add_widget(self.extra_buttons_container)
        self.main_layout.add_widget(self.control_buttons_container)
        
        return self.main_layout
    
    def init_data(self):
        if not self.store.exists('data'):
            self.data = {
                'skips': 0,
                'total_classes': 100,
                'achievements': {
                    'first_skip': {'title': 'Первый пропуск', 'description': 'Пропустить первое занятие', 'unlocked': False, 'target': 1, 'progress': 0},
                    'skip_master': {'title': 'Мастер пропусков', 'description': 'Пропустить 10 занятий', 'unlocked': False, 'target': 10, 'progress': 0},
                    'skip_legend': {'title': 'Легенда пропусков', 'description': 'Пропустить 25 занятий', 'unlocked': False, 'target': 25, 'progress': 0},
                    'perfect_attendance': {'title': 'Идеальная посещаемость', 'description': '0 пропусков после 50 занятий', 'unlocked': False, 'target': 50, 'progress': 0},
                    'good_student': {'title': 'Хороший студент', 'description': 'Посещаемость выше 80%', 'unlocked': False, 'target': 80, 'progress': 0},
                    'attendance_hero': {'title': 'Герой посещаемости', 'description': 'Посещаемость 95% и выше', 'unlocked': False, 'target': 95, 'progress': 0},
                    'skip_novice': {'title': 'Новичок пропусков', 'description': 'Пропустить 5 занятий', 'unlocked': False, 'target': 5, 'progress': 0},
                    'consistency_master': {'title': 'Мастер последовательности', 'description': 'Посетить 20 занятий подряд', 'unlocked': False, 'target': 20, 'progress': 0}
                },
                'last_reset': datetime.now().isoformat(),
                'theme': 'light',
                'statistics': {
                    'weekly_skips': [],
                    'monthly_data': {},
                    'subjects': {}
                }
            }
            self.store.put('data', **self.data)
        else:
            self.data = self.store.get('data')
            self.theme = self.data.get('theme', 'light')
    
    def calculate_attendance_rate(self):
        if self.data['total_classes'] == 0:
            return 100
        attended = self.data['total_classes'] - self.data['skips']
        rate = (attended / self.data['total_classes']) * 100
        return max(0, min(100, int(rate)))
    
    def update_main_graphics(self, *args):
        self.main_bg.pos = self.main_layout.pos
        self.main_bg.size = self.main_layout.size
    
    def update_skip_graphics(self, *args):
        self.skip_bg.pos = self.skip_box.pos
        self.skip_bg.size = self.skip_box.size
        border_width = get_adaptive_size(4)
        self.skip_border.rectangle = [self.skip_box.x+border_width, self.skip_box.y+border_width, 
                                     self.skip_box.width-border_width*2, self.skip_box.height-border_width*2]
        circle_size = get_adaptive_size(30)
        self.skip_circle.pos = (self.skip_box.x+get_adaptive_size(10), self.skip_box.y+get_adaptive_size(10))
        self.skip_circle.size = (circle_size, circle_size)
    
    def update_attendance_graphics(self, *args):
        self.attendance_bg.pos = self.attendance_box.pos
        self.attendance_bg.size = self.attendance_box.size
        border_width = get_adaptive_size(4)
        self.attendance_border.rectangle = [self.attendance_box.x+border_width, self.attendance_box.y+border_width, 
                                           self.attendance_box.width-border_width*2, self.attendance_box.height-border_width*2]
        circle_size = get_adaptive_size(30)
        self.attendance_circle.pos = (self.attendance_box.x+self.attendance_box.width-get_adaptive_size(40), 
                                     self.attendance_box.y+get_adaptive_size(10))
        self.attendance_circle.size = (circle_size, circle_size)
    
    def add_skip(self, instance):
        self.data['skips'] += 1
        self.data['total_classes'] += 1
        self.skip_count.text = str(self.data['skips'])
        
        # Обновляем статистику
        self.update_statistics('skip')
        
        attendance_rate = self.calculate_attendance_rate()
        self.attendance_count.text = f"{attendance_rate}%"
        
        self.check_achievements()
        self.save_data()
        
        # Улучшенная анимация
        self.animate_button(instance, (0.95, 0.25, 0.25, 1))
        self.pulse_animation(self.skip_box)
    
    def remove_skip(self, instance):
        if self.data['skips'] > 0:
            self.data['skips'] -= 1
            self.skip_count.text = str(self.data['skips'])
            
            # Обновляем статистику
            self.update_statistics('remove')
            
            attendance_rate = self.calculate_attendance_rate()
            self.attendance_count.text = f"{attendance_rate}%"
            
            self.check_achievements()
            self.save_data()
            
            # Улучшенная анимация
            self.animate_button(instance, (0.7, 0.7, 0.7, 1))
            self.pulse_animation(self.skip_box)
    
    def update_statistics(self, action):
        # Проверяем существование статистики
        if 'statistics' not in self.data:
            self.data['statistics'] = {
                'weekly_skips': [],
                'monthly_data': {},
                'subjects': {}
            }
        
        # Обновляем недельную статистику
        today = datetime.now().strftime('%Y-%m-%d')
        if 'weekly_skips' not in self.data['statistics']:
            self.data['statistics']['weekly_skips'] = []
        
        if action == 'skip':
            self.data['statistics']['weekly_skips'].append(today)
        elif action == 'remove' and self.data['statistics']['weekly_skips']:
            self.data['statistics']['weekly_skips'].pop()
        
        # Обновляем месячные данные
        month = datetime.now().strftime('%Y-%m')
        if month not in self.data['statistics']['monthly_data']:
            self.data['statistics']['monthly_data'][month] = {'skips': 0, 'total': 0}
        
        self.data['statistics']['monthly_data'][month]['total'] += 1
        if action == 'skip':
            self.data['statistics']['monthly_data'][month]['skips'] += 1
        elif action == 'remove' and self.data['statistics']['monthly_data'][month]['skips'] > 0:
            self.data['statistics']['monthly_data'][month]['skips'] -= 1
    
    def pulse_animation(self, widget):
        # Анимация пульсации через изменение размера (только для статистических боксов)
        if widget in [self.skip_box, self.attendance_box]:
            original_size = widget.size
            anim = Animation(size=(original_size[0]*1.05, original_size[1]*1.05), duration=0.1) + \
                    Animation(size=original_size, duration=0.1)
            anim.start(widget)
    
    def animate_button(self, button, color):
        # Улучшенная анимация кнопки с touch-эффектом (только изменение цвета)
        anim = Animation(background_color=color, duration=0.1) + \
               Animation(background_color=button.background_color, duration=0.1)
        anim.start(button)
    
    def add_touch_effects(self, widget):
        """Добавляет touch-эффекты для виджета"""
        def on_touch_down(instance, touch):
            if widget.collide_point(*touch.pos):
                # Анимация нажатия только для статистических боксов
                if widget in [self.skip_box, self.attendance_box]:
                    self.pulse_animation(widget)
                return False  # Важно: возвращаем False, чтобы сработал on_press
            return False
        
        def on_touch_up(instance, touch):
            # Анимация отпускания
            if hasattr(widget, 'background_color'):
                self.animate_button(widget, widget.background_color)
            return False
        
        widget.bind(on_touch_down=on_touch_down, on_touch_up=on_touch_up)
    
    def check_achievements(self):
        achievements = self.data['achievements']
        
        # Проверяем существование всех достижений
        required_achievements = {
            'first_skip': {'target': 1, 'title': 'Первый пропуск', 'description': 'Пропустить первое занятие'},
            'skip_novice': {'target': 5, 'title': 'Новичок пропусков', 'description': 'Пропустить 5 занятий'},
            'skip_master': {'target': 10, 'title': 'Мастер пропусков', 'description': 'Пропустить 10 занятий'},
            'skip_legend': {'target': 25, 'title': 'Легенда пропусков', 'description': 'Пропустить 25 занятий'},
            'perfect_attendance': {'target': 50, 'title': 'Идеальная посещаемость', 'description': '0 пропусков после 50 занятий'},
            'good_student': {'target': 80, 'title': 'Хороший студент', 'description': 'Посещаемость выше 80%'},
            'attendance_hero': {'target': 95, 'title': 'Герой посещаемости', 'description': 'Посещаемость 95% и выше'},
            'consistency_master': {'target': 20, 'title': 'Мастер последовательности', 'description': 'Посетить 20 занятий подряд'}
        }
        
        # Добавляем отсутствующие достижения
        for key, config in required_achievements.items():
            if key not in achievements:
                achievements[key] = {
                    'title': config['title'], 
                    'description': config['description'], 
                    'unlocked': False, 
                    'target': config['target'], 
                    'progress': 0
                }
        
        # Теперь безопасно проверяем достижения
        achievements['first_skip']['progress'] = min(1, self.data['skips'])
        if self.data['skips'] >= 1:
            achievements['first_skip']['unlocked'] = True
        
        achievements['skip_novice']['progress'] = min(5, self.data['skips'])
        if self.data['skips'] >= 5:
            achievements['skip_novice']['unlocked'] = True
        
        achievements['skip_master']['progress'] = min(10, self.data['skips'])
        if self.data['skips'] >= 10:
            achievements['skip_master']['unlocked'] = True
        
        achievements['skip_legend']['progress'] = min(25, self.data['skips'])
        if self.data['skips'] >= 25:
            achievements['skip_legend']['unlocked'] = True
        
        achievements['perfect_attendance']['progress'] = min(50, self.data['total_classes'])
        if self.data['total_classes'] >= 50 and self.data['skips'] == 0:
            achievements['perfect_attendance']['unlocked'] = True
        
        attendance_rate = self.calculate_attendance_rate()
        achievements['good_student']['progress'] = min(80, attendance_rate)
        if attendance_rate >= 80:
            achievements['good_student']['unlocked'] = True
        
        achievements['attendance_hero']['progress'] = min(95, attendance_rate)
        if attendance_rate >= 95:
            achievements['attendance_hero']['unlocked'] = True
        
        # Проверка на последовательность (упрощенная версия)
        achievements['consistency_master']['progress'] = min(20, self.data['total_classes'] - self.data['skips'])
        if (self.data['total_classes'] - self.data['skips']) >= 20:
            achievements['consistency_master']['unlocked'] = True
    
    def show_statistics(self, instance):
        popup_layout = BoxLayout(orientation='vertical', padding=get_adaptive_size(20), spacing=get_adaptive_size(15))
        
        title = Label(
            text="Статистика",
            font_size=get_adaptive_size(28),
            bold=True,
            color=(0.15, 0.35, 0.75, 1),
            size_hint_y=None,
            height=get_adaptive_size(60)
        )
        
        # Статистика посещаемости
        attendance_rate = self.calculate_attendance_rate()
        stats_text = f"""Общая статистика:

Всего занятий: {self.data['total_classes']}
Пропусков: {self.data['skips']}
Посещено: {self.data['total_classes'] - self.data['skips']}
Посещаемость: {attendance_rate}%

Разблокировано достижений: {sum(1 for a in self.data['achievements'].values() if a['unlocked'])}/{len(self.data['achievements'])}

Последний сброс: {datetime.fromisoformat(self.data['last_reset']).strftime('%d.%m.%Y')}"""
        
        stats_label = Label(
            text=stats_text,
            font_size=get_adaptive_size(16),
            color=(0.3, 0.3, 0.3, 1),
            halign='left',
            text_size=(get_adaptive_size(350), None),
            size_hint_y=None,
            height=get_adaptive_size(300)
        )
        
        close_btn = Button(
            text="Закрыть",
            font_size=get_adaptive_size(18),
            bold=True,
            size_hint_y=None,
            height=get_adaptive_size(60),
            background_color=(0.2, 0.6, 1, 1),
            color=(1, 1, 1, 1)
        )
        
        popup_layout.add_widget(title)
        popup_layout.add_widget(stats_label)
        popup_layout.add_widget(close_btn)
        
        popup = Popup(
            title="",
            content=popup_layout,
            size_hint=(0.9, 0.8),
            background_color=(0.95, 0.95, 0.98, 1)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
        
        self.animate_button(instance, (0.6, 0.2, 0.8, 1))
    
    def toggle_theme(self, instance):
        if self.theme == 'light':
            self.theme = 'dark'
            Window.clearcolor = (0.15, 0.15, 0.2, 1)
            self.theme_btn.text = "Светлая тема"
            # Изменяем цвета элементов для темной темы
            self.header.color = (0.8, 0.8, 1.0, 1)
        else:
            self.theme = 'light'
            Window.clearcolor = (0.92, 0.94, 0.98, 1)
            self.theme_btn.text = "Темная тема"
            # Возвращаем цвета для светлой темы
            self.header.color = (0.15, 0.35, 0.75, 1)
        
        self.data['theme'] = self.theme
        self.save_data()
        self.animate_button(instance, (0.4, 0.4, 0.6, 1))
    def show_achievements(self, instance):
        self.check_achievements()
        
        popup_layout = BoxLayout(orientation='vertical', padding=get_adaptive_size(20), spacing=get_adaptive_size(10))
        
        title = Label(
            text="Достижения",
            font_size=get_adaptive_size(24),
            bold=True,
            color=(0.15, 0.35, 0.75, 1),
            size_hint_y=None,
            height=get_adaptive_size(50)
        )
        
        scroll = ScrollView()
        achievements_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=get_adaptive_size(10))
        achievements_layout.bind(minimum_height=achievements_layout.setter('height'))
        
        for achievement_key, achievement in self.data['achievements'].items():
            achievement_widget = AchievementWidget(achievement)
            achievements_layout.add_widget(achievement_widget)
        
        scroll.add_widget(achievements_layout)
        
        close_btn = Button(
            text="Закрыть",
            font_size=get_adaptive_size(18),
            bold=True,
            size_hint_y=None,
            height=get_adaptive_size(60),
            background_color=(0.2, 0.6, 1, 1),
            color=(1, 1, 1, 1)
        )
        
        popup_layout.add_widget(title)
        popup_layout.add_widget(scroll)
        popup_layout.add_widget(close_btn)
        
        popup = Popup(
            title="",
            content=popup_layout,
            size_hint=(0.9, 0.8),
            background_color=(0.95, 0.95, 0.98, 1)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
        
        self.animate_button(instance, (0.2, 0.6, 1, 1))
    
    def reset_data(self, instance):
        confirm_layout = BoxLayout(orientation='vertical', padding=get_adaptive_size(20), spacing=get_adaptive_size(15))
        
        confirm_label = Label(
            text="Вы уверены, что хотите сбросить все данные?\n\nЭто действие нельзя отменить!",
            font_size=get_adaptive_size(16),
            color=(0.3, 0.3, 0.3, 1),
            halign='center'
        )
        
        buttons_layout = BoxLayout(orientation='horizontal', spacing=get_adaptive_size(10), size_hint_y=None, height=get_adaptive_size(60))
        
        yes_btn = Button(
            text="Да, сбросить",
            font_size=get_adaptive_size(16),
            bold=True,
            background_color=(0.95, 0.25, 0.25, 1),
            color=(1, 1, 1, 1)
        )
        
        no_btn = Button(
            text="Отмена",
            font_size=get_adaptive_size(16),
            bold=True,
            background_color=(0.25, 0.75, 0.25, 1),
            color=(1, 1, 1, 1)
        )
        
        buttons_layout.add_widget(yes_btn)
        buttons_layout.add_widget(no_btn)
        
        confirm_layout.add_widget(confirm_label)
        confirm_layout.add_widget(buttons_layout)
        
        popup = Popup(
            title="Подтверждение сброса",
            title_size=get_adaptive_size(20),
            title_align='center',
            content=confirm_layout,
            size_hint=(0.85, 0.35),
            background_color=(0.95, 0.95, 0.98, 1)
        )
        
        def reset_confirmed(btn):
            self.data['skips'] = 0
            self.data['total_classes'] = 100
            for achievement in self.data['achievements'].values():
                achievement['unlocked'] = False
                achievement['progress'] = 0
            self.data['last_reset'] = datetime.now().isoformat()
            self.data['statistics'] = {
                'weekly_skips': [],
                'monthly_data': {},
                'subjects': {}
            }
            
            self.skip_count.text = "0"
            self.attendance_count.text = "100%"
            
            self.save_data()
            popup.dismiss()
            
            # Анимация успешного сброса
            self.pulse_animation(self.skip_box)
            self.pulse_animation(self.attendance_box)
        
        def cancel_reset(btn):
            popup.dismiss()
        
        yes_btn.bind(on_press=reset_confirmed)
        no_btn.bind(on_press=cancel_reset)
        
        popup.open()
        self.animate_button(instance, (0.6, 0.6, 0.6, 1))
    
    def save_data(self):
        self.store.put('data', **self.data)

if __name__ == '__main__':
    SkipCounterApp().run()
