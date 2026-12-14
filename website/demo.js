document.querySelectorAll('.demo-preview[data-video]').forEach(button => {
  button.addEventListener('click', () => {
    const id = button.dataset.video;
    const frame = document.createElement('iframe');
    frame.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id);
    frame.title = 'Recipient Call Screening Demo';
    frame.loading = 'lazy';
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.allow = 'encrypted-media; picture-in-picture; web-share';
    frame.allowFullscreen = true;
    button.replaceWith(frame);
  }, {once:true});
});
