
const toggleButton = document.querySelector("#toggle-comment-form");
const commentForm = document.querySelector("#comment-form");

if (toggleButton && commentForm) {
    toggleButton.addEventListener("click", () => {
        const isExpanded = toggleButton.getAttribute("aria-expanded") === "true";
        toggleButton.setAttribute("aria-expanded", String(!isExpanded));
        commentForm.classList.toggle("hidden", isExpanded);
        toggleButton.textContent = isExpanded ? "Add Comment" : "Hide Comment Form";

        if (!isExpanded) {
            document.querySelector("#comment-title")?.focus();
        }
    });
}

const postImageInput = document.querySelector("#post-image");
const postImageAltInput = document.querySelector("#post-image-alt");
const removeImageInput = document.querySelector("#remove-image");
const hasCurrentPostImage = Boolean(
    document.querySelector(".form-image-preview")
);

if (postImageInput && postImageAltInput) {
    const updateImageAltRequirement = () => {
        const hasSelectedImage = postImageInput.files.length > 0;
        const keepsCurrentImage = hasCurrentPostImage && !removeImageInput?.checked;
        postImageAltInput.required = hasSelectedImage || keepsCurrentImage;
    };

    postImageInput.addEventListener("change", updateImageAltRequirement);
    removeImageInput?.addEventListener("change", updateImageAltRequirement);
    updateImageAltRequirement();
}
