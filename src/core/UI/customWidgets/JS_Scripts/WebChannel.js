let backend = null;

new QWebChannel(qt.webChannelTransport, function(channel) {
    backend = channel.objects.bridge;

    document.addEventListener("change", (event) => {
        const el = event.target;
        const id = el.id
        console.log(el.outerHTML)

        if (el.matches('input[type="checkbox"]')) {
            backend.onMarked(id, el.checked);
        }
    });

    document.addEventListener("click", (event) => {
        const link = event.target.closest("a");
        if (!link) return;

        event.preventDefault();
        backend.onRedirect(link.getAttribute('href'))
    })
});