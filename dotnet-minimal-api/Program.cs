var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

var todos = new List<Todo>
{
    new(Guid.Parse("019a3a1c-5e00-7000-8000-000000000001"), 
        "Write the tutorial", false),
    new(Guid.Parse("019a3a1c-5e00-7000-8000-000000000002"), 
        "Publish the draft", false),
    new(Guid.Parse("019a3a1c-5e00-7000-8000-000000000003"), 
        "Responde the comments", true)
};

// List all
app.MapMethods("/todos", [HttpMethods.Get], () => Results.Ok(todos));

// Get one
app.MapMethods("/todos/{id}", [HttpMethods.Get], (Guid id) =>
    todos.FirstOrDefault(t => t.Id == id) is { } todo
        ? Results.Ok(todo)
        : Results.NotFound());

// Create
app.MapMethods("/todos", [HttpMethods.Post], (TodoInput input) =>
{
    var todo = new Todo(Guid.CreateVersion7(), input.Title, input.IsDone);
    todos.Add(todo);
    return Results.Created($"/todos/{todo.Id}", todo);
});

// Update
app.MapMethods("/todos/{id}", [HttpMethods.Put], (Guid id, TodoInput input) =>
{
    var index = todos.FindIndex(t => t.Id == id);
    if (index == -1) return Results.NotFound();
    todos[index] = new Todo(id, input.Title, input.IsDone);
    return Results.NoContent();
});

// Delete
app.MapMethods("/todos/{id}", [HttpMethods.Delete], (Guid id) =>
    todos.RemoveAll(t => t.Id == id) > 0
        ? Results.NoContent()
        : Results.NotFound());

// Search
app.MapMethods("/todos", [HttpMethods.Query], (TodoFilter filter) =>
{
    var matches = todos.Where(t =>
        (filter.TitleContains is null ||
            t.Title.Contains(filter.TitleContains, StringComparison.OrdinalIgnoreCase))
        && (filter.IsDone is null || t.IsDone == filter.IsDone));

    return Results.Ok(matches);
});

app.Run();

record Todo(Guid Id, string Title, bool IsDone);
record TodoInput(string Title, bool IsDone);
record TodoFilter(string? TitleContains, bool? IsDone);
