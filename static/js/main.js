function updateBodyScrollState() {
    var hasOpenModal = document.querySelector(".image-modal.is-open, .confirm-modal.is-open");
    document.body.style.overflow = hasOpenModal ? "hidden" : "";
}

function openImageModal(src, alt) {
    var modal = document.getElementById("imageModal");
    var modalImage = document.getElementById("modalImage");

    if (!modal || !modalImage) {
        return;
    }

    modalImage.src = src;
    modalImage.alt = alt || "错题大图预览";
    modal.classList.add("is-open");
    updateBodyScrollState();
}

function closeImageModal(event) {
    var modal = document.getElementById("imageModal");
    var modalImage = document.getElementById("modalImage");

    if (!modal || !modalImage) {
        return;
    }

    if (event && event.target !== modal) {
        return;
    }

    modal.classList.remove("is-open");
    modalImage.removeAttribute("src");
    updateBodyScrollState();
}

var confirmModalState = {
    element: null,
    title: null,
    description: null,
    confirmButton: null,
    cancelButton: null,
    activeTrigger: null,
    previousFocus: null
};

function getConfirmModalConfig(trigger) {
    var dataset = trigger.dataset || {};
    return {
        title: dataset.confirmTitle || "确认继续吗？",
        description: dataset.confirmDescription || "此操作将在确认后执行。",
        confirmText: dataset.confirmConfirmText || "确认",
        cancelText: dataset.confirmCancelText || "取消",
        variant: dataset.confirmVariant === "danger" ? "danger" : "primary"
    };
}

function openConfirmModal(trigger) {
    var modal = confirmModalState.element;
    var title = confirmModalState.title;
    var description = confirmModalState.description;
    var confirmButton = confirmModalState.confirmButton;
    var cancelButton = confirmModalState.cancelButton;
    var config;

    if (!modal || !title || !description || !confirmButton || !cancelButton || !trigger) {
        return;
    }

    config = getConfirmModalConfig(trigger);
    confirmModalState.activeTrigger = trigger;
    confirmModalState.previousFocus = document.activeElement;

    title.textContent = config.title;
    description.textContent = config.description;
    confirmButton.textContent = config.confirmText;
    cancelButton.textContent = config.cancelText;
    confirmButton.classList.toggle("confirm-modal__button--danger", config.variant === "danger");
    confirmButton.classList.toggle("confirm-modal__button--primary", config.variant !== "danger");

    modal.classList.add("is-open");
    modal.setAttribute("aria-hidden", "false");
    updateBodyScrollState();
    window.setTimeout(function () {
        confirmButton.focus();
    }, 0);
}

function closeConfirmModal() {
    var modal = confirmModalState.element;

    if (!modal) {
        return;
    }

    modal.classList.remove("is-open");
    modal.setAttribute("aria-hidden", "true");
    updateBodyScrollState();

    if (
        confirmModalState.previousFocus &&
        typeof confirmModalState.previousFocus.focus === "function" &&
        document.contains(confirmModalState.previousFocus)
    ) {
        confirmModalState.previousFocus.focus();
    }

    confirmModalState.activeTrigger = null;
    confirmModalState.previousFocus = null;
}

function shouldBypassConfirm(trigger) {
    return !!(trigger && trigger.getAttribute("data-confirm-bypass") === "true");
}

function executeConfirmedAction(trigger) {
    if (!trigger) {
        return;
    }

    trigger.setAttribute("data-confirm-bypass", "true");

    if (trigger.tagName === "FORM") {
        if (typeof trigger.requestSubmit === "function") {
            trigger.requestSubmit();
        } else {
            trigger.submit();
        }
        return;
    }

    trigger.click();
}

function interceptConfirmClick(event) {
    var trigger = event.target.closest("[data-confirm]");

    if (!trigger || trigger.tagName === "FORM") {
        return;
    }

    if (shouldBypassConfirm(trigger)) {
        trigger.removeAttribute("data-confirm-bypass");
        return;
    }

    event.preventDefault();
    event.stopPropagation();
    openConfirmModal(trigger);
}

function interceptConfirmSubmit(event) {
    var form = event.target;

    if (!form || form.tagName !== "FORM" || !form.hasAttribute("data-confirm")) {
        return;
    }

    if (shouldBypassConfirm(form)) {
        form.removeAttribute("data-confirm-bypass");
        return;
    }

    event.preventDefault();
    openConfirmModal(form);
}

function setupConfirmModal() {
    confirmModalState.element = document.getElementById("confirmModal");
    confirmModalState.title = document.getElementById("confirmModalTitle");
    confirmModalState.description = document.getElementById("confirmModalDescription");
    confirmModalState.confirmButton = document.getElementById("confirmModalConfirm");
    confirmModalState.cancelButton = document.getElementById("confirmModalCancel");

    if (!confirmModalState.element) {
        return;
    }

    confirmModalState.element.addEventListener("click", function (event) {
        if (event.target.hasAttribute("data-confirm-close")) {
            closeConfirmModal();
        }
    });

    if (confirmModalState.cancelButton) {
        confirmModalState.cancelButton.addEventListener("click", closeConfirmModal);
    }

    if (confirmModalState.confirmButton) {
        confirmModalState.confirmButton.addEventListener("click", function () {
            var trigger = confirmModalState.activeTrigger;
            closeConfirmModal();
            executeConfirmedAction(trigger);
        });
    }

    document.addEventListener("click", interceptConfirmClick, true);
    document.addEventListener("submit", interceptConfirmSubmit, true);
}

function setQuickCreateMessage(messageElement, message, isError) {
    if (!messageElement) {
        return;
    }

    if (!message) {
        messageElement.textContent = "";
        messageElement.classList.add("hidden");
        messageElement.classList.remove("text-emerald-600", "text-rose-600");
        return;
    }

    messageElement.textContent = message;
    messageElement.classList.remove("hidden", "text-emerald-600", "text-rose-600");
    messageElement.classList.add(isError ? "text-rose-600" : "text-emerald-600");
}

function normalizeQuickCreateError(detail, fallbackMessage, entityLabel) {
    if (!detail) {
        return fallbackMessage;
    }

    if (detail === "Invalid JSON payload.") {
        return "请求格式不正确，请稍后再试。";
    }

    if (detail === entityLabel + " name is required.") {
        return "名称不能为空。";
    }

    if (detail === entityLabel + " already exists.") {
        return entityLabel === "Subject" ? "科目已存在。" : "标签已存在。";
    }

    return fallbackMessage;
}

function buildTagOption(tag) {
    var label = document.createElement("label");
    var input = document.createElement("input");
    var text = document.createElement("span");

    label.className = "flex items-center gap-3 text-sm text-slate-700";

    input.type = "checkbox";
    input.name = "tag_ids";
    input.value = String(tag.id);
    input.checked = true;
    input.className = "h-4 w-4 rounded border-slate-300 text-slate-900 focus:ring-slate-400";

    text.textContent = tag.name;

    label.appendChild(input);
    label.appendChild(text);
    return label;
}

function setupQuickCreate(config) {
    var toggle = document.querySelector('[data-quick-toggle="' + config.type + '"]');
    var panel = document.querySelector('[data-quick-create-panel="' + config.type + '"]');
    var input = document.querySelector('[data-quick-input="' + config.type + '"]');
    var submit = document.querySelector('[data-quick-submit="' + config.type + '"]');
    var cancel = document.querySelector('[data-quick-cancel="' + config.type + '"]');
    var message = document.querySelector('[data-quick-message="' + config.type + '"]');

    if (!toggle || !panel || !input || !submit || !cancel) {
        return;
    }

    function openPanel() {
        panel.classList.remove("hidden");
        toggle.textContent = "×";
        toggle.setAttribute("aria-expanded", "true");
        toggle.setAttribute("title", config.closeTitle);
        setQuickCreateMessage(message, "", true);
        window.setTimeout(function () {
            input.focus();
        }, 0);
    }

    function closePanel() {
        panel.classList.add("hidden");
        toggle.textContent = "+";
        toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("title", config.openTitle);
        input.value = "";
        input.disabled = false;
        submit.disabled = false;
        cancel.disabled = false;
        setQuickCreateMessage(message, "", true);
    }

    async function createItem() {
        var name = input.value.trim();
        if (!name) {
            setQuickCreateMessage(message, config.emptyMessage, true);
            input.focus();
            return;
        }

        input.disabled = true;
        submit.disabled = true;
        cancel.disabled = true;
        setQuickCreateMessage(message, config.loadingMessage, false);

        try {
            var response = await fetch(config.endpoint, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                body: JSON.stringify({ name: name })
            });

            var payload = await response.json().catch(function () {
                return {};
            });

            if (!response.ok) {
                setQuickCreateMessage(
                    message,
                    normalizeQuickCreateError(payload.detail, config.errorMessage, config.entityLabel),
                    true
                );
                return;
            }

            config.onSuccess(payload);
            setQuickCreateMessage(message, config.successMessage(payload), false);
            window.setTimeout(closePanel, 600);
        } catch (error) {
            setQuickCreateMessage(message, config.errorMessage, true);
        } finally {
            input.disabled = false;
            submit.disabled = false;
            cancel.disabled = false;
        }
    }

    toggle.addEventListener("click", function () {
        if (panel.classList.contains("hidden")) {
            openPanel();
            return;
        }
        closePanel();
    });

    cancel.addEventListener("click", closePanel);
    submit.addEventListener("click", createItem);
    input.addEventListener("keydown", function (event) {
        if (event.key === "Enter") {
            event.preventDefault();
            createItem();
        }
    });
}

function setupUploadQuickCreate() {
    var subjectSelect = document.getElementById("subject_id");
    var tagOptions = document.getElementById("tag-options");

    if (!subjectSelect || !tagOptions) {
        return;
    }

    setupQuickCreate({
        type: "subject",
        endpoint: "/subjects",
        entityLabel: "Subject",
        openTitle: "快速新增科目",
        closeTitle: "关闭新增科目",
        emptyMessage: "请输入科目名称。",
        loadingMessage: "正在创建科目...",
        errorMessage: "创建科目失败，请稍后再试。",
        successMessage: function (subject) {
            return "已添加科目：" + subject.name;
        },
        onSuccess: function (subject) {
            var option = document.createElement("option");
            option.value = String(subject.id);
            option.textContent = subject.name;
            option.selected = true;
            subjectSelect.appendChild(option);
            subjectSelect.value = String(subject.id);
        }
    });

    setupQuickCreate({
        type: "tag",
        endpoint: "/tags",
        entityLabel: "Tag",
        openTitle: "快速新增标签",
        closeTitle: "关闭新增标签",
        emptyMessage: "请输入标签名称。",
        loadingMessage: "正在创建标签...",
        errorMessage: "创建标签失败，请稍后再试。",
        successMessage: function (tag) {
            return "已添加标签：" + tag.name;
        },
        onSuccess: function (tag) {
            var emptyMessage = tagOptions.querySelector("[data-empty-tags-message]");
            if (emptyMessage) {
                emptyMessage.remove();
            }
            tagOptions.prepend(buildTagOption(tag));
        }
    });
}

function setupUploadImageSummary() {
    var input = document.getElementById("images");
    var summary = document.getElementById("selected-images-summary");
    var count = document.getElementById("selected-images-count");
    var list = document.getElementById("selected-images-list");

    if (!input || !summary || !count || !list) {
        return;
    }

    function renderSelectedImages() {
        var files = Array.prototype.slice.call(input.files || []);
        list.innerHTML = "";

        if (!files.length) {
            summary.classList.add("hidden");
            count.textContent = "";
            return;
        }

        count.textContent = "已选择 " + files.length + " 张图片";
        files.forEach(function (file) {
            var item = document.createElement("li");
            item.textContent = file.name;
            list.appendChild(item);
        });
        summary.classList.remove("hidden");
    }

    input.addEventListener("change", renderSelectedImages);
}

function applyDetailImageLayout(layout) {
    var grid = document.querySelector("[data-image-layout]");
    var triggers = document.querySelectorAll("[data-image-layout-trigger]");

    if (!grid || !triggers.length) {
        return;
    }

    var nextLayout = layout === "stack" ? "stack" : "grid";
    grid.setAttribute("data-image-layout", nextLayout);

    triggers.forEach(function (trigger) {
        var isActive = trigger.getAttribute("data-image-layout-trigger") === nextLayout;
        trigger.classList.toggle("is-active", isActive);
        trigger.setAttribute("aria-pressed", isActive ? "true" : "false");
    });

    try {
        window.localStorage.setItem("mistake-image-layout", nextLayout);
    } catch (error) {
        // Ignore storage failures and keep the current in-memory state.
    }
}

function setDetailImageLayout(layout) {
    applyDetailImageLayout(layout);
}

function setupDetailImageLayout() {
    var grid = document.querySelector("[data-image-layout]");
    if (!grid) {
        return;
    }

    var initialLayout = "grid";
    try {
        initialLayout = window.localStorage.getItem("mistake-image-layout") || "grid";
    } catch (error) {
        initialLayout = "grid";
    }
    applyDetailImageLayout(initialLayout);

    var triggers = document.querySelectorAll("[data-image-layout-trigger]");
    triggers.forEach(function (trigger) {
        try {
            trigger.addEventListener("click", function () {
                applyDetailImageLayout(trigger.getAttribute("data-image-layout-trigger"));
            });
        } catch (error) {
            // Ignore binding errors for defensive compatibility.
        }
    });
}

if (typeof window !== "undefined") {
    window.setDetailImageLayout = setDetailImageLayout;
}

function buildFilterUrl(form) {
    var url = new URL(form.action, window.location.origin);
    var formData = new FormData(form);

    formData.forEach(function (value, key) {
        var normalizedValue = String(value).trim();
        if (!normalizedValue) {
            return;
        }
        url.searchParams.set(key, normalizedValue);
    });

    return url.toString();
}

function setupMistakeFilters() {
    var form = document.getElementById("mistake-filters");
    if (!form) {
        return;
    }

    function submitFilters(event) {
        if (event) {
            event.preventDefault();
        }

        var requestUrl = buildFilterUrl(form);
        if (window.htmx) {
            window.htmx.ajax("GET", requestUrl, {
                target: "#mistake-list",
                swap: "outerHTML",
                pushUrl: true
            });
            return;
        }

        window.location.assign(requestUrl);
    }

    form.addEventListener("submit", submitFilters);

    ["filter-subject-id", "filter-tag-id"].forEach(function (fieldId) {
        var field = document.getElementById(fieldId);
        if (!field) {
            return;
        }
        field.addEventListener("change", submitFilters);
    });
}

document.addEventListener("DOMContentLoaded", function () {
    setupConfirmModal();
    setupUploadQuickCreate();
    setupUploadImageSummary();
    setupDetailImageLayout();
    setupMistakeFilters();
});

document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
        if (confirmModalState.element && confirmModalState.element.classList.contains("is-open")) {
            closeConfirmModal();
            return;
        }

        closeImageModal();
    }
});
