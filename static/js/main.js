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
