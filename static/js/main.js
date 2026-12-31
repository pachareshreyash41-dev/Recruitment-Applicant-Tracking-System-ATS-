"use strict";

document.addEventListener("DOMContentLoaded", () => {
    initializeTooltips();
    initializeAlerts();
    initializeConfirmations();
    initializeFileUploads();
    initializePasswordToggles();
    initializeSidebar();
});

/**
 * Initialize Bootstrap tooltips.
 */
function initializeTooltips() {
    if (typeof bootstrap === "undefined") return;

    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((element) => {
        new bootstrap.Tooltip(element);
    });
}

/**
 * Automatically dismiss flash messages.
 */
function initializeAlerts() {
    if (typeof bootstrap === "undefined") return;

    document.querySelectorAll(".alert[data-auto-dismiss]").forEach((alert) => {
        const delay = Number(alert.dataset.autoDismiss) || 5000;

        window.setTimeout(() => {
            const instance = bootstrap.Alert.getOrCreateInstance(alert);
            instance.close();
        }, delay);
    });
}

/**
 * Confirm destructive actions.
 */
function initializeConfirmations() {
    document.querySelectorAll("[data-confirm]").forEach((element) => {
        element.addEventListener("click", (event) => {
            const message =
                element.dataset.confirm || "Are you sure you want to continue?";

            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });
}

/**
 * Display selected file names and support drag-and-drop upload areas.
 */
function initializeFileUploads() {
    document.querySelectorAll('input[type="file"]').forEach((input) => {
        input.addEventListener("change", () => {
            const targetId = input.dataset.filenameTarget;
            const target = targetId
                ? document.getElementById(targetId)
                : input.closest(".file-upload-area")?.querySelector(
                    "[data-file-name]"
                );

            if (!target) return;

            target.textContent = input.files.length
                ? Array.from(input.files).map((file) => file.name).join(", ")
                : "No file selected";
        });
    });

    document.querySelectorAll(".file-upload-area").forEach((area) => {
        const input = area.querySelector('input[type="file"]');
        if (!input) return;

        ["dragenter", "dragover"].forEach((eventName) => {
            area.addEventListener(eventName, (event) => {
                event.preventDefault();
                area.classList.add("dragover");
            });
        });

        ["dragleave", "drop"].forEach((eventName) => {
            area.addEventListener(eventName, (event) => {
                event.preventDefault();
                area.classList.remove("dragover");
            });
        });

        area.addEventListener("drop", (event) => {
            if (!event.dataTransfer?.files?.length) return;

            try {
                input.files = event.dataTransfer.files;
                input.dispatchEvent(new Event("change", { bubbles: true }));
            } catch (error) {
                console.error("Unable to attach dropped files:", error);
            }
        });
    });
}

/**
 * Toggle password input visibility.
 * Expected markup:
 * <input type="password" id="password">
 * <button type="button" data-toggle-password="password">Show</button>
 */
function initializePasswordToggles() {
    document.querySelectorAll("[data-toggle-password]").forEach((button) => {
        button.addEventListener("click", () => {
            const input = document.getElementById(
                button.dataset.togglePassword
            );

            if (!input) return;

            const showPassword = input.type === "password";
            input.type = showPassword ? "text" : "password";
            button.setAttribute(
                "aria-label",
                showPassword ? "Hide password" : "Show password"
            );
            button.textContent = showPassword ? "Hide" : "Show";
        });
    });
}

/**
 * Mobile sidebar toggle.
 * The page should contain elements with:
 * #sidebarToggle and #appSidebar.
 */
function initializeSidebar() {
    const toggle = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("appSidebar");

    if (!toggle || !sidebar) return;

    toggle.addEventListener("click", () => {
        const isOpen = sidebar.classList.toggle("sidebar-open");
        toggle.setAttribute("aria-expanded", String(isOpen));
    });
}

/**
 * Read a CSRF token from Django's CSRF cookie.
 */
function getCSRFToken() {
    const cookie = document.cookie
        .split("; ")
        .find((item) => item.startsWith("csrftoken="));

    return cookie ? decodeURIComponent(cookie.split("=")[1]) : "";
}