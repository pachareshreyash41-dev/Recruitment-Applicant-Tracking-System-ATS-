"use strict";

document.addEventListener("DOMContentLoaded", () => {
    initializeInterviewCalendar();
});

function initializeInterviewCalendar() {
    const calendar = document.querySelector("[data-interview-calendar]");
    if (!calendar) return;

    const dataElement = document.getElementById("interview-calendar-data");

    let interviews = [];

    if (dataElement) {
        try {
            interviews = JSON.parse(dataElement.textContent);
        } catch (error) {
            console.error("Invalid interview calendar JSON:", error);
        }
    }

    const title = calendar.querySelector("[data-calendar-title]");
    const daysContainer = calendar.querySelector("[data-calendar-days]");
    const previousButton = calendar.querySelector("[data-calendar-previous]");
    const nextButton = calendar.querySelector("[data-calendar-next]");
    const todayButton = calendar.querySelector("[data-calendar-today]");

    if (!daysContainer) return;

    let currentDate = new Date();
    currentDate = new Date(
        currentDate.getFullYear(),
        currentDate.getMonth(),
        1
    );

    const eventsByDate = new Map();

    interviews.forEach((interview) => {
        if (!interview.scheduled_at) return;

        const date = new Date(interview.scheduled_at);

        if (Number.isNaN(date.getTime())) return;

        const key = getDateKey(date);

        if (!eventsByDate.has(key)) {
            eventsByDate.set(key, []);
        }

        eventsByDate.get(key).push(interview);
    });

    function renderCalendar() {
        const year = currentDate.getFullYear();
        const month = currentDate.getMonth();

        if (title) {
            title.textContent = currentDate.toLocaleDateString(undefined, {
                month: "long",
                year: "numeric"
            });
        }

        daysContainer.replaceChildren();

        const firstDay = new Date(year, month, 1).getDay();
        const daysInMonth = new Date(year, month + 1, 0).getDate();

        for (let index = 0; index < firstDay; index++) {
            const emptyCell = document.createElement("div");
            emptyCell.className = "calendar-day calendar-day-empty";
            emptyCell.setAttribute("aria-hidden", "true");
            daysContainer.appendChild(emptyCell);
        }

        for (let day = 1; day <= daysInMonth; day++) {
            const date = new Date(year, month, day);
            const key = getDateKey(date);
            const dayEvents = eventsByDate.get(key) || [];

            const cell = document.createElement("div");
            cell.className = "calendar-day";

            if (isSameDate(date, new Date())) {
                cell.classList.add("calendar-day-today");
            }

            const number = document.createElement("span");
            number.className = "calendar-day-number";
            number.textContent = String(day);
            cell.appendChild(number);

            dayEvents.slice(0, 3).forEach((interview) => {
                const event = document.createElement("div");
                event.className = "calendar-event";

                const time = new Date(interview.scheduled_at);
                const timeText = time.toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit"
                });

                event.textContent = `${timeText} - ${
                    interview.title || interview.candidate || "Interview"
                }`;

                if (interview.url) {
                    const link = document.createElement("a");
                    link.href = interview.url;
                    link.className = "calendar-event-link";
                    link.appendChild(event);
                    cell.appendChild(link);
                } else {
                    cell.appendChild(event);
                }
            });

            if (dayEvents.length > 3) {
                const more = document.createElement("small");
                more.className = "calendar-more";
                more.textContent = `+${dayEvents.length - 3} more`;
                cell.appendChild(more);
            }

            daysContainer.appendChild(cell);
        }
    }

    previousButton?.addEventListener("click", () => {
        currentDate.setMonth(currentDate.getMonth() - 1);
        renderCalendar();
    });

    nextButton?.addEventListener("click", () => {
        currentDate.setMonth(currentDate.getMonth() + 1);
        renderCalendar();
    });

    todayButton?.addEventListener("click", () => {
        const today = new Date();
        currentDate = new Date(today.getFullYear(), today.getMonth(), 1);
        renderCalendar();
    });

    renderCalendar();
}

function getDateKey(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const day = String(date.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
}

function isSameDate(first, second) {
    return (
        first.getFullYear() === second.getFullYear() &&
        first.getMonth() === second.getMonth() &&
        first.getDate() === second.getDate()
    );
}