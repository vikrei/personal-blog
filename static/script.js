
const toggleButton = document.querySelector("#toggle-comment-form");
const commentForm = document.querySelector("#comment-form");

if (toggleButton && commentForm) {
    toggleButton.addEventListener("click", () => {
        commentForm.classList.toggle("hidden");
    });
}
