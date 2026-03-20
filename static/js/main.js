function openImageModal(src, alt) {
    var modal = document.getElementById("imageModal");
    var modalImage = document.getElementById("modalImage");

    if (!modal || !modalImage) {
        return;
    }

    modalImage.src = src;
    modalImage.alt = alt || "错题大图预览";
    modal.classList.add("is-open");
    document.body.style.overflow = "hidden";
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
    document.body.style.overflow = "";
}

document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
        closeImageModal();
    }
});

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
    setupUploadQuickCreate();
    setupMistakeFilters();
});
