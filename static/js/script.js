document.addEventListener("DOMContentLoaded", function () {
    const backToTop = document.querySelector('.back-to-top-bar');

    if (backToTop) {
        backToTop.addEventListener('click', function (e) {
            e.preventDefault();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
});
