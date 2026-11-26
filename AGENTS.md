# Голоса Тверской Карелии (voices-of-krl)

Киоск-приложение для музейной экспозиции: интерактивная карта Тверской Карелии
с аудиозаписями карельской речи. Полноэкранный режим, тачскрин, без курсора.

## Стек

- Python 3.10+
- PySide6 6.11 (Qt6): QGraphicsView, QMediaPlayer, жесты pinch/tap-and-hold
- numpy + soundfile — визуализация аудио (FFT-бары в плеере)

## Запуск

```bash
bash run.sh          # быстрый старт
bash run.sh --setup  # полная проверка Qt/X11 + pip install
# или: python3 -m src.main
```

Версия приложения — в файле `VERSION` (сейчас читается в `src.__version__`).

`run.sh` по умолчанию сразу запускает приложение, если `venv` уже есть.  
`bash run.sh --setup` — проверка системных Qt/X11-библиотек, создание venv, установка зависимостей.  
При изменении `requirements.txt` зависимости обновляются автоматически.

### Из Cursor / VS Code

- **F5** или Run and Debug → **Voices of KRL** — отладка с breakpoints
- **Ctrl+Shift+B** — быстрый запуск через venv (`python -m src.main`)
- Run and Debug → **Voices of KRL (run.sh)** — полный запуск с проверкой системных зависимостей
- Terminal → Run Task → **Run Voices of KRL (run.sh)**

Конфиги: `.vscode/launch.json`, `.vscode/tasks.json`, интерпретатор — `venv/bin/python`.

## Структура

```
src/
  main.py                    # точка входа, showFullScreen()
  ui/
    main_window.py           # оркестратор: стек экранов, idle-таймер, D-Bus sleep inhibit
    intro/                   # заставка с фото-фоном
    map/                     # карта SVG, маркеры, жесты
      map_view.py
      managers/marker_manager.py
      controllers/audio_controller.py
      marker/simple_marker.py
    player/                  # аудиоплеер с треками и FFT-визуализацией
    info/                    # оверлей с инструкциями по жестам
  utilites/                  # опечатка в имени папки — не переименовывать без причины
    audio/audio_analyzer.py

assets/
  data/points.json           # населённые пункты: координаты, аудио, фото
  data/audio/*.mp3           # аудиофайлы (не в git / бинарники)
  data/images/               # фото для intro-экрана
  map/tver_region.svg        # карта региона
  info/                      # SVG-иконки инструкций
```

## Архитектура UI

`MainWindow` использует `QStackedWidget`:
1. **Intro** (index 0) — касание → переход на карту
2. **MapView** (index 1) — SVG-карта + маркеры

Поверх карты:
- `AudioPlayerWidget` — плавающий плеер (левый верхний угол)
- `InfoOverlay` — карточка с инструкциями по жестам

## Ключевые потоки данных

1. `points.json` → `MainWindow.load_points_json()` → `MapView.load_markers()`
2. Клик/двойной тап по маркеру → `MarkerManager.markerActivated` → `AudioController.play_for_marker()` → `AudioPlayerWidget.load_audio_list()`
3. Аудио: `assets/data/audio/{file}` из поля `audio[].file` в JSON
4. Idle-таймер: 5 мин бездействия → стоп аудио, сброс маркеров, возврат на intro (приостанавливается во время воспроизведения)

## Формат points.json

```json
{
  "name_ru": "Андрюково",
  "name_krl": "Ondrikova",
  "lat": 57.44, "lon": 35.47,
  "x": 2320, "y": 1310,
  "audio": [{"title": "Matr'o-buabo", "file": "6884_1.mp3"}],
  "images": ["1493.jpg"]
}
```

Координаты `x`/`y` — позиция маркера на SVG-карте (не lat/lon).

## Конвенции

- `project_root` передаётся в виджеты, пути к assets строятся через `os.path.join(project_root, "assets", ...)`
- Импорты: `from src.ui...` (запуск как `python3 -m src.main`)
- Стили: inline `setStyleSheet()`, цвет маркеров `#a44546`
- Киоск: `Qt.BlankCursor`, D-Bus `org.freedesktop.ScreenSaver.Inhibit`
- Маркер активируется **двойным тапом** (`mouseDoubleClickEvent`), long hold — отдельный сигнал

## Известные TODO в коде

- `simple_marker.py`: заменить `name_ru` на `name_krl` в отображении
- `info_overlay.py`: разбить `build_ui()`
- README: добавить записи Антоновки

## Чего нет в репозитории

- `assets/data/audio/` и `assets/data/images/` — бинарные данные, нужны локально для запуска
- Тестов нет
