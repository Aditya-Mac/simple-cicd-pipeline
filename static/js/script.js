
const taskList = document.getElementById("task-list");
const message = document.getElementById("message");

let allTasks = [];

async function loadTasks() {
    try {
        const response = await fetch("/api/tasks");

        if (!response.ok) {
            throw new Error("Could not load tasks");
        }

        allTasks = await response.json();

        document.getElementById("total").textContent = allTasks.length;
        document.getElementById("pending").textContent =
            allTasks.filter(t => t.status === "pending").length;
        document.getElementById("progress").textContent =
            allTasks.filter(t => t.status === "in-progress").length;
        document.getElementById("completed").textContent =
            allTasks.filter(t => t.status === "completed").length;

        displayTasks();
        message.textContent = "";
    } catch (error) {
        message.textContent = error.message;
    }
}

function displayTasks() {
    const searchText = document.getElementById("search-task")
        .value.toLowerCase();

    const selectedStatus = document.getElementById("filter-status").value;

    const filteredTasks = allTasks.filter(task => {
        const matchesSearch = task.title.toLowerCase().includes(searchText);
        const matchesStatus =
            selectedStatus === "all" || task.status === selectedStatus;

        return matchesSearch && matchesStatus;
    });

    taskList.replaceChildren();

    if (filteredTasks.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 4;
        cell.textContent = "No tasks found";
        cell.className = "empty-message";

        row.appendChild(cell);
        taskList.appendChild(row);
        return;
    }

    filteredTasks.forEach(task => {
        const row = document.createElement("tr");

        const idCell = document.createElement("td");
        idCell.textContent = task.id;

        const titleCell = document.createElement("td");
        titleCell.textContent = task.title;

        const statusCell = document.createElement("td");
        const statusSelect = document.createElement("select");

        ["pending", "in-progress", "completed"].forEach(status => {
            const option = document.createElement("option");
            option.value = status;
            option.textContent = status;
            statusSelect.appendChild(option);
        });

        statusSelect.value = task.status;
        statusSelect.className = "status";
        statusSelect.addEventListener("change", () =>
            updateTask(task.id, statusSelect.value)
        );

        statusCell.appendChild(statusSelect);

        const actionCell = document.createElement("td");
        const deleteButton = document.createElement("button");

        deleteButton.textContent = "Delete";
        deleteButton.className = "delete";
        deleteButton.addEventListener("click", () =>
            deleteTask(task.id)
        );

        actionCell.appendChild(deleteButton);

        row.append(idCell, titleCell, statusCell, actionCell);
        taskList.appendChild(row);
    });
}

document.getElementById("task-form").addEventListener("submit", async event => {
    event.preventDefault();

    const titleInput = document.getElementById("task-title");

    try {
        const response = await fetch("/api/tasks", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({title: titleInput.value})
        });

        if (!response.ok) {
            throw new Error("Could not create task");
        }

        titleInput.value = "";
        await loadTasks();
    } catch (error) {
        message.textContent = error.message;
    }
});

document.getElementById("search-task")
    .addEventListener("input", displayTasks);

document.getElementById("filter-status")
    .addEventListener("change", displayTasks);

async function updateTask(id, status) {
    try {
        const response = await fetch(`/api/tasks/${id}`, {
            method: "PUT",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({status})
        });

        if (!response.ok) {
            throw new Error("Could not update task");
        }

        await loadTasks();
    } catch (error) {
        message.textContent = error.message;
    }
}

async function deleteTask(id) {
    if (!confirm("Delete this task?")) {
        return;
    }

    try {
        const response = await fetch(`/api/tasks/${id}`, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Could not delete task");
        }

        await loadTasks();
    } catch (error) {
        message.textContent = error.message;
    }
}

loadTasks();

