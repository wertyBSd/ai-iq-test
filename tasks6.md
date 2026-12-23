Task 1:
Ты — full-stack разработчик. Сделай мини-проект «Задачи»: бэкенд на C# (ASP.NET Core 8, Minimal API) и фронтенд на TypeScript без фреймворков. Всё должно запускаться локально.



Бэкенд:

\- in-memory хранилище задач;

\- GET /api/tasks?status=\&search=\&page=\&pageSize=\&sort=;

\- POST /api/tasks — создать задачу;

\- PUT /api/tasks/{id} — обновить;

\- PATCH /api/tasks/{id}/complete — отметить выполненной;

\- DELETE /api/tasks/{id};

\- DTO: id, title, description, isCompleted, createdAt;

\- валидация: title обязателен, длина 1–100; иначе 400 с понятным телом ошибки;

\- 404 для несуществующего id;

\- CORS для http://localhost:5173 и http://127.0.0.1:5173;

\- сортировка по createdAt и title, пагинация с корректными page/pageSize.



Фронтенд:

\- index.html, app.ts, styles.css;

\- типы TypeScript, зеркальные DTO бэкенда;

\- fetch-клиент с проверкой res.ok и обработкой ошибок;

\- UI: список, поиск, фильтр по статусу, сортировка, пагинация, форма добавления, кнопки «Выполнено» и «Удалить»;

\- состояния: загрузка, пусто, ошибка;

\- без React, Vue, jQuery и внешних CDN;

\- TS компилируется через tsc без npm-пакетов, кроме самого typescript. Если tsc недоступен, приложи и .ts, и сгенерированный .js.



Структура:

backend/Program.cs

backend/Models.cs

backend/TaskStore.cs

backend/backend.csproj

frontend/index.html

frontend/app.ts

frontend/styles.css

README.md



Что вернуть:

1\) структуру проекта;

2\) полный код каждого файла;

3\) команды запуска бэкенда и фронтенда;

4\) чек-лист ручной проверки: CRUD, фильтры, пагинация, ошибки, CORS;

5\) 5 curl-примеров.



Ограничения: не используй NuGet-пакеты вне framework и npm-пакеты кроме typescript. Не пиши TODO и заглушки вместо логики. Не выдумывай API. Если ответ длинный, выдавай файлы по одному, не сокращая код.



Task 2:

Ты — full-stack разработчик. Ниже фрагменты бэкенда на C# и фронтенда на TypeScript. Они не работают вместе: фронт получает пустые поля, пагинация сдвинута, ошибки не показываются. Найди все несоответствия контракта и логики, исправь оба файла, объясни каждую правку в 1–2 предложениях.



C#:

```csharp

public record TaskDto(int Id, string Title, bool IsCompleted, DateTime CreatedAt);



app.MapGet("/api/tasks", (int page = 1, int pageSize = 10) =>

{

&#x20;   var items = store.GetAll().Skip(page \* pageSize).Take(pageSize);

&#x20;   return Results.Ok(new { items, total = store.Count });

});



TypeScript:



type Task = { id: number; title: string; isCompleted: boolean; createdAt: string };



async function loadTasks(page = 1, pageSize = 10) {

&#x20; const res = await fetch(`/api/tasks?page=${page}\&pageSize=${pageSize}`);

&#x20; const data = await res.json();

&#x20; return data.items as Task\[];

}

