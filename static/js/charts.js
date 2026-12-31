"use strict";

/**
 * Shared Chart.js configuration.
 */
const ATSCharts = (() => {
    const charts = new Map();

    function getCanvas(id) {
        const canvas = document.getElementById(id);

        if (!canvas) {
            console.warn(`Chart canvas not found: ${id}`);
            return null;
        }

        if (typeof Chart === "undefined") {
            console.error("Chart.js is not loaded.");
            return null;
        }

        return canvas;
    }

    function createChart(id, config) {
        const canvas = getCanvas(id);
        if (!canvas) return null;

        if (charts.has(id)) {
            charts.get(id).destroy();
        }

        const chart = new Chart(canvas, config);
        charts.set(id, chart);

        return chart;
    }

    function parseData(element, fallback = {}) {
        if (!element) return fallback;

        try {
            return JSON.parse(element.textContent);
        } catch (error) {
            console.error("Invalid chart JSON data:", error);
            return fallback;
        }
    }

    function createBarChart(id, labels, values, label = "Applications") {
        return createChart(id, {
            type: "bar",
            data: {
                labels,
                datasets: [{
                    label,
                    data: values,
                    borderWidth: 1,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0 }
                    }
                }
            }
        });
    }

    function createLineChart(id, labels, values, label = "Applications") {
        return createChart(id, {
            type: "line",
            data: {
                labels,
                datasets: [{
                    label,
                    data: values,
                    tension: 0.35,
                    fill: false,
                    borderWidth: 2,
                    pointRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: true }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0 }
                    }
                }
            }
        });
    }

    function createDoughnutChart(id, labels, values) {
        return createChart(id, {
            type: "doughnut",
            data: {
                labels,
                datasets: [{
                    data: values,
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        });
    }

    function initializeFromDataAttributes() {
        document.querySelectorAll("[data-ats-chart]").forEach((element) => {
            const type = element.dataset.atsChart;
            const id = element.id;

            if (!id) return;

            const data = parseData(element, {});
            const labels = Array.isArray(data.labels) ? data.labels : [];
            const values = Array.isArray(data.values) ? data.values : [];

            if (type === "bar") {
                createBarChart(id, labels, values, data.label);
            } else if (type === "line") {
                createLineChart(id, labels, values, data.label);
            } else if (type === "doughnut") {
                createDoughnutChart(id, labels, values);
            }
        });
    }

    return {
        createBarChart,
        createLineChart,
        createDoughnutChart,
        initializeFromDataAttributes
    };
})();

document.addEventListener("DOMContentLoaded", () => {
    ATSCharts.initializeFromDataAttributes();
});