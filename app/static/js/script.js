/* ============================================================
   Mini Course Inquiry Tracker - Frontend behaviour
   ============================================================ */
(function () {
    "use strict";

    document.addEventListener("DOMContentLoaded", function () {
        setupSidebar();
        setupDeleteConfirmation();
        setupAutoDismissAlerts();
        setupPhoneInput();
    });

    /* Toggle the sidebar on mobile devices. */
    function setupSidebar() {
        var sidebar = document.getElementById("sidebar");
        var overlay = document.getElementById("sidebarOverlay");
        var toggle = document.getElementById("menuToggle");

        if (!sidebar || !toggle) {
            return;
        }

        function openSidebar() {
            sidebar.classList.add("open");
            if (overlay) {
                overlay.classList.add("show");
            }
            document.body.style.overflow = "hidden";
        }

        function closeSidebar() {
            sidebar.classList.remove("open");
            if (overlay) {
                overlay.classList.remove("show");
            }
            document.body.style.overflow = "";
        }

        toggle.addEventListener("click", function () {
            if (sidebar.classList.contains("open")) {
                closeSidebar();
            } else {
                openSidebar();
            }
        });

        if (overlay) {
            overlay.addEventListener("click", closeSidebar);
        }

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                closeSidebar();
            }
        });

        window.addEventListener("resize", function () {
            if (window.innerWidth > 991) {
                closeSidebar();
            }
        });
    }

    /* Ask for confirmation before submitting a delete form. */
    function setupDeleteConfirmation() {
        var forms = document.querySelectorAll("form[data-confirm]");

        forms.forEach(function (form) {
            form.addEventListener("submit", function (event) {
                var message = form.getAttribute("data-confirm") || "Are you sure?";
                if (!window.confirm(message)) {
                    event.preventDefault();
                }
            });
        });
    }

    /* Auto-dismiss success/error alerts after a few seconds. */
    function setupAutoDismissAlerts() {
        var alerts = document.querySelectorAll(".app-alert");

        alerts.forEach(function (alert) {
            window.setTimeout(function () {
                if (typeof bootstrap !== "undefined" && bootstrap.Alert) {
                    var instance = bootstrap.Alert.getOrCreateInstance(alert);
                    instance.close();
                } else {
                    alert.style.display = "none";
                }
            }, 5000);
        });
    }

    /* Keep the phone field numeric and limited to 10 digits. */
    function setupPhoneInput() {
        var phoneInputs = document.querySelectorAll(".phone-input");

        phoneInputs.forEach(function (input) {
            input.addEventListener("input", function () {
                input.value = input.value.replace(/\D/g, "").slice(0, 10);
            });
        });
    }
})();
