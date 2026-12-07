(function () {

    const preloader = document.getElementById("supplierhub-preloader");

    if (!preloader) {
        return;
    }

    let hasClosed = false;

    function closePreloader() {

        if (hasClosed) return;

        hasClosed = true;

        // Keep the preloader visible for another 2 seconds.
        setTimeout(function () {

            preloader.style.opacity = "0";
            preloader.style.visibility = "hidden";
            preloader.style.pointerEvents = "none";

            setTimeout(function () {
                preloader.remove();
            }, 700);

        }, 2000);
    }

    // Wait until the entire page has loaded.
    if (document.readyState === "complete") {
        closePreloader();
    } else {
        window.addEventListener("load", closePreloader, { once: true });
    }

})();