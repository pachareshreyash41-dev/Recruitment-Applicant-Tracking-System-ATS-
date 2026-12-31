"use strict";

document.addEventListener("DOMContentLoaded", () => {
    initializePipelineBoard();
});

function initializePipelineBoard() {
    const board = document.querySelector("[data-pipeline-board]");
    if (!board) return;

    let draggedCard = null;

    const columns = board.querySelectorAll("[data-pipeline-column]");
    const csrfToken = getPipelineCSRFToken();

    board.querySelectorAll("[data-application-card]").forEach((card) => {
        card.setAttribute("draggable", "true");

        card.addEventListener("dragstart", (event) => {
            draggedCard = card;
            card.classList.add("dragging");

            event.dataTransfer.effectAllowed = "move";
            event.dataTransfer.setData(
                "text/plain",
                card.dataset.applicationId || ""
            );
        });

        card.addEventListener("dragend", () => {
            card.classList.remove("dragging");
            columns.forEach((column) => column.classList.remove("drag-over"));
            draggedCard = null;
        });
    });

    columns.forEach((column) => {
        const container = column.querySelector("[data-pipeline-cards]");
        if (!container) return;

        column.addEventListener("dragover", (event) => {
            event.preventDefault();
            column.classList.add("drag-over");
            event.dataTransfer.dropEffect = "move";
        });

        column.addEventListener("dragleave", (event) => {
            if (!column.contains(event.relatedTarget)) {
                column.classList.remove("drag-over");
            }
        });

        column.addEventListener("drop", async (event) => {
            event.preventDefault();
            column.classList.remove("drag-over");

            if (!draggedCard) return;

            const applicationId = draggedCard.dataset.applicationId;
            const newStatus = column.dataset.status;

            if (!applicationId || !newStatus) {
                console.error("Application ID or target status is missing.");
                return;
            }

            const oldParent = draggedCard.parentElement;
            const oldNextSibling = draggedCard.nextElementSibling;

            container.appendChild(draggedCard);
            updateColumnCounts(board);

            const endpoint = board.dataset.statusUpdateUrl;

            if (!endpoint) {
                console.warn(
                    "Pipeline moved locally only. No status update URL configured."
                );
                return;
            }

            try {
                const response = await fetch(endpoint, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": csrfToken,
                        "X-Requested-With": "XMLHttpRequest"
                    },
                    body: JSON.stringify({
                        application_id: applicationId,
                        status: newStatus
                    })
                });

                if (!response.ok) {
                    throw new Error(
                        `Status update failed: HTTP ${response.status}`
                    );
                }

                const result = await response.json();

                if (result.success !== true) {
                    throw new Error(result.message || "Update was rejected.");
                }

                draggedCard.dataset.status = newStatus;
                showPipelineMessage("Application status updated.", "success");
            } catch (error) {
                console.error(error);

                if (oldParent) {
                    if (oldNextSibling) {
                        oldParent.insertBefore(draggedCard, oldNextSibling);
                    } else {
                        oldParent.appendChild(draggedCard);
                    }
                }

                updateColumnCounts(board);
                showPipelineMessage(
                    "Could not update application status. Please try again.",
                    "danger"
                );
            }
        });
    });

    updateColumnCounts(board);
}

function updateColumnCounts(board) {
    board.querySelectorAll("[data-pipeline-column]").forEach((column) => {
        const cards = column.querySelectorAll("[data-application-card]");
        const count = column.querySelector("[data-pipeline-count]");

        if (count) {
            count.textContent = String(cards.length);
        }
    });
}

function getPipelineCSRFToken() {
    const cookie = document.cookie
        .split("; ")
        .find((item) => item.startsWith("csrftoken="));

    return cookie ? decodeURIComponent(cookie.split("=")[1]) : "";
}

function showPipelineMessage(message, type) {
    const container = document.querySelector("[data-pipeline-messages]");
    if (!container) return;

    const alert = document.createElement("div");
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.setAttribute("role", "alert");
    alert.textContent = message;

    container.replaceChildren(alert);

    window.setTimeout(() => {
        alert.remove();
    }, 4000);
}