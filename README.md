# Poor Code — bilingual AI coding agent / двуязычный AI-агент для разработки

[Русский](#русский) · [English](#english)

## Скриншоты / Screenshots

![Poor Code — screenshot 1](images/one.jpg)

![Poor Code — screenshot 2](images/two.jpg)

---

## Русский

Poor Code — локальный AI-агент для разработки. Он работает в терминале и через локальный веб-интерфейс, умеет читать и изменять файлы проекта, запускать команды, работать с Git, вызывать инструменты и использовать модели разных провайдеров.

### Возможности

- терминальный режим;
- локальный веб-интерфейс;
- потоковая генерация ответов;
- tool-calls для чтения и изменения файлов;
- OpenRouter как основной провайдер;
- поддержка Groq, Together AI, Cerebras, Mistral, OpenAI и AnyModel;
- сохранение истории чатов;
- чекпоинты перед изменением файлов;
- загрузка файлов и изображений в веб-интерфейсе;
- русский и английский язык интерфейса;
- автоматическое сжатие длинной истории;
- retry при временных сетевых ошибках;
- автономный режим `--auto`.

> **Важно:** Poor Code не хранит API-ключи и не принимает оплату. Деньги за токены списывает выбранный провайдер.

### Требования

- Windows, Linux или macOS;
- Python 3.10+;
- интернет для обращения к API;
- API-ключ хотя бы одного провайдера;
- Git — рекомендуется, но необязателен;
- Node.js — нужен только для проверки JavaScript-проектов.

### Установка с нуля

Откройте PowerShell или терминал и выполните:

```powershell
cd "C:\путь\к\Poor-Code\PooorCOde"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Если PowerShell блокирует активацию окружения:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Для Linux/macOS:

```bash
cd /path/to/Poor-Code/PooorCOde
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Настройка OpenRouter

1. Создайте аккаунт на [OpenRouter](https://openrouter.ai/).
2. Откройте раздел ключей API.
3. Создайте новый ключ.
4. Не вставляйте ключ в `app.py`, `config.json`, README или историю чата.
5. Передайте ключ через переменную окружения.

PowerShell только для текущего окна:

```powershell
$env:OPENROUTER_API_KEY = "sk-or-v1-ВАШ_КЛЮЧ"
```

PowerShell на постоянной основе для пользователя:

```powershell
[Environment]::SetEnvironmentVariable(
  "OPENROUTER_API_KEY",
  "sk-or-v1-ВАШ_КЛЮЧ",
  "User"
)
```

После постоянной настройки откройте новое окно терминала.

Командная строка Windows:

```cmd
set OPENROUTER_API_KEY=sk-or-v1-ВАШ_КЛЮЧ
```

Linux/macOS:

```bash
export OPENROUTER_API_KEY="sk-or-v1-ВАШ_КЛЮЧ"
```

Файл `.env.example` содержит список поддерживаемых переменных, но приложение специально не загружает `.env` автоматически. Это сделано для более прозрачной и безопасной настройки.

### Поддерживаемые провайдеры

| Префикс модели | Переменная | API URL | Пример |
|---|---|---|---|
| `or:` | `OPENROUTER_API_KEY` | `https://openrouter.ai/api/v1` | `or:deepseek/deepseek-chat-v3-0324` |
| `groq:` | `GROQ_API_KEY` | `https://api.groq.com/openai/v1` | `groq:llama-3.3-70b-versatile` |
| `together:` | `TOGETHER_API_KEY` | `TOGETHER_API_KEY` | `together:meta-llama/Llama-3.3-70B-Instruct-Turbo` |
| `cerebras:` | `CEREBRAS_API_KEY` | `https://api.cerebras.ai/v1` | `cerebras:llama-3.3-70b` |
| `mistral:` | `MISTRAL_API_KEY` | `https://api.mistral.ai/v1` | `mistral:mistral-small-latest` |
| `openai:` | `OPENAI_API_KEY` | `https://api.openai.com/v1` | `openai:gpt-4o-mini` |
| без префикса | `ANYMODEL_API_KEY` | `https://anymodel.org/v1` | зависит от каталога AnyModel |

Приложение удаляет префикс перед отправкой запроса. Например, `or:openai/gpt-4o-mini` отправляется в OpenRouter как `openai/gpt-4o-mini`.

### Первый запуск

Сначала выполните проверку синтаксиса:

```powershell
python -m py_compile app.py
```

Запустите приложение:

```powershell
python app.py
```

После запуска:

- выберите первый раздел `OpenRouter / OpenRouter`;
- выберите модель;
- отправьте сообщение;
- для веб-интерфейса откройте `http://127.0.0.1:5000`.

Если хотите запустить только терминал:

```powershell
python app.py --no-web
```

### Проверка реального API-запроса

Эта команда отправляет короткую задачу модели:

```powershell
python app.py --auto `
  --no-web `
  --model "or:openai/gpt-4o-mini" `
  --task "Ответь ровно: Poor Code работает"
```

Английский вариант:

```powershell
python app.py --auto --no-web `
  --model "or:openai/gpt-4o-mini" `
  --task "Reply exactly: Poor Code works"
```

Если появляется ошибка `Missing OPENROUTER_API_KEY`, ключ не установлен в текущем окне терминала.

Если появляется ошибка `401`, ключ неверный или отключён.

Если появляется ошибка `402`, у аккаунта провайдера недостаточно баланса или модель платная.

Если появляется ошибка `404`, провайдер не знает указанный ID модели. Выполните `/models` или выберите модель из каталога.

Если появляется ошибка `429`, превышен лимит запросов. Подождите или используйте другую модель.

### Веб-интерфейс

Запуск:

```powershell
python app.py
```

Откройте:

```text
http://127.0.0.1:5000
```

В веб-интерфейсе доступны:

- список чатов;
- создание и удаление чатов;
- закрепление чатов;
- поиск чатов;
- выбор модели;
- фильтрация моделей по тегам;
- загрузка файлов;
- вставка изображения через Ctrl+V;
- потоковый вывод ответа;
- остановка генерации;
- смена языка в настройках;
- смена темы;
- системный промпт для конкретной модели.

### Язык

В настройках веб-интерфейса выберите:

- `Русский`;
- `English`.

Язык сохраняется в `Context/Global_Context.json`. Этот файл является локальным состоянием пользователя и не должен публиковаться, если в нём есть личные данные или история настройки.

Язык ответа модели определяется системным промптом и настройкой языка. Для получения английских ответов выберите `English`, затем начните новый чат.

### Команды терминала

| Команда | Назначение |
|---|---|
| `/help` | список команд |
| `/models` | получить каталог моделей провайдера |
| `/model` | выбрать другую модель |
| `/new` | начать новый чат |
| `/chats` | показать сохранённые чаты |
| `/cstart N` | открыть чат номер N |
| `/save` | сохранить чат |
| `/delete N` | удалить чат N |
| `/rename N Название` | переименовать чат |
| `/title Название` | задать заголовок текущего чата |
| `/settings` | открыть настройки |
| `/lang English` | изменить язык системного промпта |
| `/style кратко` | изменить стиль ответа |
| `/tools on` | включить инструменты |
| `/tools off` | выключить инструменты |
| `/temp 0.7` | изменить temperature для чата |
| `/maxtokens 4000` | ограничить размер ответа |
| `/continue` | попросить продолжить ответ |
| `/retry` | повторить последний запрос |
| `/undo` | убрать последний ход |
| `/compact` | сжать историю |
| `/export md` | экспортировать чат в Markdown |
| `/export json` | экспортировать чат в JSON |
| `/import file.txt` | добавить текстовый файл в чат |
| `/init` | создать описание проекта в `POORCODE.md` |
| `/diff` | показать изменения Git |
| `/review` | проверить текущий diff через модель |
| `/rewind` | восстановить последний чекпоинт |
| `/checkpoints` | список чекпоинтов |
| `/restore ID` | восстановить выбранный чекпоинт |
| `/tree path` | показать дерево файлов |
| `/find *.py` | найти файлы по маске |
| `/doctor` | проверить окружение |
| `/cost` | показать счётчик токенов чата |
| `/cancel` | отменить текущий поток |
| `/exit` | выйти |

### Автономный режим

Автономный режим принимает задачу из параметра `--task` и позволяет модели выполнять несколько шагов с инструментами:

```powershell
python app.py --auto --no-web `
  --model "or:deepseek/deepseek-chat-v3-0324" `
  --task "Прочитай проект, найди критические ошибки и исправь их"
```

Перед использованием автономного режима обязательно сделайте Git-коммит или резервную копию. Агент может изменять файлы через инструменты.

### GitHub-публикация

Перед публикацией проверьте секреты:

```powershell
git grep -n -I -E "sk-|OPENROUTER_API_KEY|ANYMODEL_API_KEY|password|token"
```

Не публикуйте:

- реальные API-ключи;
- `.env`;
- историю чатов;
- `Context/` с личными данными;
- логи;
- загруженные файлы;
- скриншоты с секретами;
- `.poorcode_checkpoints/`;
- `.poorcode_skills/`, если там есть приватные данные.

Создание репозитория:

```powershell
git init
git add app.py README.md requirements.txt .env.example .gitignore
git status
git commit -m "Initial release"
git branch -M main
git remote add origin https://github.com/USERNAME/poor-code.git
git push -u origin main
```

Если секрет уже попал в Git, простого удаления строки недостаточно: отзовите ключ в панели провайдера и создайте новый.

### Типичные ошибки

**`ModuleNotFoundError`** — зависимости не установлены:

```powershell
python -m pip install -r requirements.txt
```

**`Missing ..._API_KEY`** — отсутствует ключ нужного провайдера. Проверьте префикс модели и переменную окружения.

**`401 Unauthorized`** — неверный, просроченный или отозванный ключ.

**`402 Payment Required`** — нет баланса или выбранная модель платная.

**`404 Not Found`** — неправильный ID модели или endpoint.

**`429 Too Many Requests`** — лимит провайдера.

**Порт 5000 занят** — используйте другой порт:

```powershell
python app.py --port 5050
```

**PowerShell не видит ключ** — переменная была установлена в другом окне. Установите её в текущем окне или откройте новый терминал после постоянной настройки.

### Безопасность

Poor Code предоставляет мощные инструменты: запуск shell-команд, запись файлов и Git-операции. Не запускайте неизвестные задачи в автономном режиме без резервной копии. Не открывайте веб-сервер наружу без дополнительной аутентификации: по умолчанию он слушает только `127.0.0.1`.

---

## English

Poor Code is a local AI coding agent for the terminal and web browser. It can inspect and edit project files, run commands, work with Git, call tools, stream model responses, and use multiple OpenAI-compatible providers.

### Features

- terminal mode;
- local web interface;
- streaming responses;
- tool calls for reading and editing files;
- OpenRouter as the primary provider;
- Groq, Together AI, Cerebras, Mistral, OpenAI, and AnyModel support;
- saved chat history;
- checkpoints before file changes;
- file and image uploads in the web UI;
- Russian and English interface language;
- automatic long-history compaction;
- retries for temporary network failures;
- autonomous `--auto` mode.

> **Important:** Poor Code does not store API keys or process payments. Token charges are handled by the selected provider.

### Requirements

- Windows, Linux, or macOS;
- Python 3.10+;
- internet access for API requests;
- an API key from at least one provider;
- Git is recommended but optional;
- Node.js is only required for checking JavaScript projects.

### Install from scratch

PowerShell or terminal:

```powershell
cd "C:\path\to\Poor-Code\PooorCOde"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
cd /path/to/Poor-Code/PooorCOde
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Configure OpenRouter

1. Create an account at [OpenRouter](https://openrouter.ai/).
2. Open the API keys section.
3. Create a key.
4. Never paste the key into `app.py`, `config.json`, README, or chat history.
5. Set it through an environment variable.

PowerShell for the current window:

```powershell
$env:OPENROUTER_API_KEY = "sk-or-v1-YOUR_KEY"
```

Persist it for the current user:

```powershell
[Environment]::SetEnvironmentVariable(
  "OPENROUTER_API_KEY",
  "sk-or-v1-YOUR_KEY",
  "User"
)
```

Open a new terminal after persistent configuration.

Windows CMD:

```cmd
set OPENROUTER_API_KEY=sk-or-v1-YOUR_KEY
```

Linux/macOS:

```bash
export OPENROUTER_API_KEY="sk-or-v1-YOUR_KEY"
```

The `.env.example` file lists supported variables, but the application intentionally does not load `.env` automatically. This keeps configuration explicit and reduces accidental secret exposure.

### Providers

| Model prefix | Environment variable | API URL | Example |
|---|---|---|---|
| `or:` | `OPENROUTER_API_KEY` | `https://openrouter.ai/api/v1` | `or:deepseek/deepseek-chat-v3-0324` |
| `groq:` | `GROQ_API_KEY` | `https://api.groq.com/openai/v1` | `groq:llama-3.3-70b-versatile` |
| `together:` | `TOGETHER_API_KEY` | Together API | `together:meta-llama/Llama-3.3-70B-Instruct-Turbo` |
| `cerebras:` | `CEREBRAS_API_KEY` | `https://api.cerebras.ai/v1` | `cerebras:llama-3.3-70b` |
| `mistral:` | `MISTRAL_API_KEY` | `https://api.mistral.ai/v1` | `mistral:mistral-small-latest` |
| `openai:` | `OPENAI_API_KEY` | `https://api.openai.com/v1` | `openai:gpt-4o-mini` |
| no prefix | `ANYMODEL_API_KEY` | `https://anymodel.org/v1` | depends on AnyModel catalog |

The prefix is removed before sending the request. For example, `or:openai/gpt-4o-mini` is sent to OpenRouter as `openai/gpt-4o-mini`.

### First run

Check syntax:

```powershell
python -m py_compile app.py
```

Start the application:

```powershell
python app.py
```

Then select the first provider group, choose a model, and send a message. The web interface is available at `http://127.0.0.1:5000`.

Terminal-only mode:

```powershell
python app.py --no-web
```

### Test a real API request

```powershell
python app.py --auto --no-web `
  --model "or:openai/gpt-4o-mini" `
  --task "Reply exactly: Poor Code works"
```

Common errors:

- `Missing OPENROUTER_API_KEY`: the key is not set in this terminal window;
- `401`: invalid or revoked key;
- `402`: insufficient provider balance or a paid model;
- `404`: unknown model ID or endpoint;
- `429`: provider rate limit.

### Web interface

Run `python app.py` and open `http://127.0.0.1:5000`.

The web UI includes chat history, chat management, model search and tag filters, file uploads, image paste, streaming output, cancellation, theme selection, language selection, and per-model system prompts.

### Terminal commands

The terminal commands are the same as in the Russian section. Use `/help` to see the list inside the application.

### Autonomous mode

```powershell
python app.py --auto --no-web `
  --model "or:deepseek/deepseek-chat-v3-0324" `
  --task "Inspect the project, find critical bugs, and fix them"
```

Create a Git commit or backup before using autonomous mode because the agent can modify files.

### GitHub release checklist

```powershell
git grep -n -I -E "sk-|OPENROUTER_API_KEY|ANYMODEL_API_KEY|password|token"
git init
git add app.py README.md requirements.txt .env.example .gitignore
git status
git commit -m "Initial release"
```

Never publish real API keys, `.env`, private chat history, logs, uploaded files, screenshots containing secrets, or private skill data. If a key was ever committed, revoke it at the provider and create a replacement.

### Security

Poor Code can run shell commands, write files, and perform Git operations. Do not run unknown autonomous tasks without a backup. Do not expose the web server to the public internet without adding authentication. By default it listens only on `127.0.0.1`.

---

## License / Лицензия

MIT License

Copyright (c) 2026 1ffs

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
