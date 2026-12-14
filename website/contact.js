const copy = document.querySelector('#copy-address');
const feedback = document.querySelector('[role="status"]');
if (navigator.clipboard?.writeText) {
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(document.querySelector('.address a').textContent);
      feedback.textContent = 'Email address copied.';
    } catch {
      feedback.textContent = 'Select the email address above to copy it manually.';
    }
  });
}
